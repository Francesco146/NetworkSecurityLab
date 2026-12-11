import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from analizza import valida, leggi


class TestInput(unittest.TestCase):
    def test_sviluppo(self):
        doc = leggi(BASE / "dati" / "sviluppo.json")
        valida(doc, 'attribuzione')
        self.assertGreaterEqual(len(doc["episodi"]), 1)

    def test_confronto(self):
        doc = leggi(BASE / "dati" / "confronto.json")
        valida(doc, 'attribuzione')
        self.assertGreaterEqual(len(doc["episodi"]), 1)


if __name__ == "__main__":
    unittest.main()
