# -*- coding: utf-8 -*-
"""Tests básicos del bot. Uso: python -m unittest discover -s tests -v"""

import http.client
import json
import os
import re
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

raiz = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz))

# Antes de importar nada del bot: ni la configuración ni los logs reales se tocan
_tmp = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(_tmp.cleanup)
os.environ["CONFIG_DIR"] = os.path.join(_tmp.name, "config")

from log import logEvent as moduloLog  # noqa: E402

moduloLog.setLogFileName(os.path.join(_tmp.name, "test.log"))

from utilitis import common  # noqa: E402
from version import __version__  # noqa: E402
from webpanel import server, updater  # noqa: E402
from webpanel.audit import Audit  # noqa: E402
from webpanel.stats import Stats  # noqa: E402


class Version(unittest.TestCase):
    def testFormatoYChangelog(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        texto = (raiz / "CHANGELOG.md").read_text(encoding="utf-8")
        primera = re.search(r"^## \[([^\]]+)\]", texto, re.M).group(1)
        self.assertEqual(primera, __version__)


class Validadores(unittest.TestCase):
    def testRechazaOpcionesYEntradasRaras(self):
        casos = [(common.validarDominio, ["-oX", "a b.com", "a;id", "$(id).com", ""]),
                 (common.validarIp, ["999.1.1.1", "10.0.0.0/8", "--help"]),
                 (common.validarUrl, ["file:///etc/passwd", "http://u:p@host/", "http://a b/", "-x"]),
                 (common.validarEmail, ["a@b", "-a@b.com --x", "a@b.com;id"]),
                 (common.validarUsuario, ["-u", "../x", "a b"]),
                 (common.validarTelefono, ["612345678", "+34abc"])]
        for validar, valores in casos:
            for valor in valores:
                with self.subTest(validar=validar.__name__, valor=valor):
                    self.assertRaises(RuntimeError, validar, [valor], "uso")

    def testAceptaValidos(self):
        self.assertEqual(common.validarDominio(["Example.COM"], ""), "example.com")
        self.assertEqual(common.validarUrl(["example.com/a"], ""), "http://example.com/a")
        self.assertEqual(common.validarHostOUrl(["https://example.com:8443/x"], ""), "example.com:8443")

    def testDetectarTipo(self):
        for texto, tipo in {"a@b.com": "email", "8.8.8.8": "ip", "example.com": "dominio",
                            "+34612345678": "phone", "https://example.com/x": "url", "hola": None}.items():
            with self.subTest(texto=texto):
                self.assertEqual(common.detectarTipo(texto), tipo)

    def testLimpiarSalida(self):
        self.assertEqual(common.limpiarSalida("\x1b[31mrojo\x1b[0m\r\nUpdate available! x\nfin"), "rojo\nfin\n")


@unittest.skipIf(os.name == "nt", "las herramientas se ejecutan en Linux")
class Ejecucion(unittest.TestCase):
    def testSalidaYTimeout(self):
        self.assertEqual(common.ejecutar(["echo", "hola"], "dns"), ("hola\n", 0))
        with mock.patch.dict(common.timeouts, {"dns": 0.3}):
            self.assertEqual(common.ejecutar(["sleep", "20"], "dns")[1], 124)


class Panel(unittest.TestCase):
    def setUp(self):
        self.usuarios = [111]
        api = {"getUsers": lambda: (self.usuarios, [111]), "getToken": lambda: "12345:" + "A" * 35,
               "addUser": lambda uid: self.usuarios.append(uid) or True}
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        with mock.patch.dict(os.environ, {"PANEL_USER": "admin"}), mock.patch.object(server, "pbkdfIter", 1000):
            self.srv = server.crearServidor("127.0.0.1", 0, server.hashPassword("secreta"),
                                            Stats(os.path.join(self.dir.name, "stats.json")),
                                            Audit(os.path.join(self.dir.name, "audit.jsonl")), api)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        espera = mock.patch.object(server.time, "sleep")  # el retardo tras un login fallido
        espera.start()
        self.addCleanup(espera.stop)

    def pedir(self, metodo, ruta, datos=None, cookie="", panel=True):
        con = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=5)
        cabeceras = {"Cookie": cookie, **({"X-Panel": "1"} if panel else {})}
        con.request(metodo, ruta, json.dumps(datos or {}) if metodo == "POST" else None, cabeceras)
        r = con.getresponse()
        cuerpo = json.loads(r.read())
        con.close()
        return r.status, cuerpo, (r.getheader("Set-Cookie") or "").split(";")[0]

    def testHealth(self):
        self.assertEqual(self.pedir("GET", "/api/health")[:2], (200, {"ok": True, "version": __version__}))

    def testSinSesionNoSePuedeNada(self):
        self.assertEqual(self.pedir("GET", "/api/state")[0], 401)
        self.assertEqual(self.pedir("POST", "/api/users/add", {"id": 5})[0], 401)
        self.assertEqual(self.pedir("POST", "/api/login", {}, panel=False)[0], 403)
        self.assertEqual(self.usuarios, [111])

    def testLoginYUsuarios(self):
        codigo, _, cookie = self.pedir("POST", "/api/login", {"user": "admin", "password": "secreta"})
        self.assertEqual(codigo, 200)
        self.assertEqual(self.pedir("POST", "/api/users/add", {"id": 222}, cookie)[0], 200)
        self.assertIn(222, self.usuarios)
        self.assertNotIn("A" * 35, json.dumps(self.pedir("GET", "/api/state", cookie=cookie)[1]))

    def testBloqueoTrasFallos(self):
        malo = {"user": "admin", "password": "mala"}
        for _ in range(server.maxFallos):
            self.assertEqual(self.pedir("POST", "/api/login", malo)[0], 401)
        self.assertEqual(self.pedir("POST", "/api/login", malo)[0], 429)
        # ni con la contraseña buena mientras dure el bloqueo
        self.assertEqual(self.pedir("POST", "/api/login", {"user": "admin", "password": "secreta"})[0], 429)


class Actualizador(unittest.TestCase):
    def testComparaVersionesPorNumero(self):
        self.assertGreater(updater._tupla("0.10.0"), updater._tupla("0.9.9"))

    def testInstalacionDesdeImagen(self):
        with mock.patch.dict(os.environ, {"INSTALL_MODE": "image"}):
            self.assertIn("docker compose pull", updater.motivoNoDisponible())


class Bot(unittest.TestCase):
    def testImportaYGestionaUsuarios(self):
        import main
        self.assertIsNone(main.botToken)
        with mock.patch.object(main, "refrescarMenu"):
            self.assertTrue(main.anadirUsuarioPermitido(333))
            self.assertFalse(main.anadirUsuarioPermitido(333))
            self.assertEqual(main.cargarAllowedUserIds(main.allowedUsersFile), [333])
            self.assertTrue(main.eliminarUsuarioPermitido(333))
        self.assertEqual(main.cargarAllowedUserIds(main.allowedUsersFile), [])


if __name__ == "__main__":
    unittest.main()
