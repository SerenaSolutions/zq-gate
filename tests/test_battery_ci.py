# -*- coding: utf-8 -*-
"""Primeiro teste do zq-gate: expoe o verde falso medido em 01/12.

Tres comportamentos errados, todos medidos antes da correcao:
1. ZQG_MODE desconhecido (xyz) saia 0 com "ALL PASS"
2. verify-receipts sem nenhum recibo saia 0 declarando "receipts intact"
3. o recibo real em poc/receipt_zqgate_hw.json nunca era verificado
"""
import os, shutil, subprocess, sys, tempfile, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def roda(modo, raiz=None):
    base = raiz or RAIZ
    env = dict(os.environ, ZQG_MODE=modo)
    return subprocess.run([sys.executable, os.path.join(base, "src", "battery_ci.py")],
                          capture_output=True, text=True, env=env, timeout=300, cwd=base)


class ModoDesconhecido(unittest.TestCase):
    def test_modo_desconhecido_falha(self):
        r = roda("xyz")
        self.assertNotEqual(r.returncode, 0,
                            "modo desconhecido nao pode terminar com exit 0")
        self.assertIn("xyz", (r.stdout + r.stderr))


class VerificacaoDeRecibos(unittest.TestCase):
    def test_recibo_real_e_verificado(self):
        r = roda("verify-receipts")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("receipt_zqgate_hw.json", r.stdout,
                      "o recibo em poc/ precisa ser verificado, nao ignorado")
        self.assertIn("SELO", r.stdout)

    def test_sem_recibos_falha(self):
        tmp = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(RAIZ, "src"), os.path.join(tmp, "src"))
            r = roda("verify-receipts", raiz=tmp)
            self.assertNotEqual(r.returncode, 0,
                                "sem recibo nenhum nao pode declarar ALL PASS")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
