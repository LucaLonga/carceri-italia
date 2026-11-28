"""Prove del formato compatto della struttura delle schede e del confronto in checks.py."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import checks  # noqa: E402
from common import scrivi_gz  # noqa: E402
from struttura_schede import compatta, espandi, leggi, uguali  # noqa: E402

A = {"gruppo": "", "sezione": "Capienza e presenze", "tipo": "tabella", "campi": ["posti regolamentari", "posti non disponibili"]}
B = {"gruppo": "Personale", "sezione": "Vice direttore", "tipo": "campi", "campi": ["nome"]}
C = {"gruppo": "Spazi detentivi", "sezione": "Stanze di detenzione", "tipo": "tabella", "campi": ["doccia"]}
SCHEDE = {"AA01": [A, B, C], "AA02": [A, B, B, B, C], "AA03": [A, C], "AA04": [A, B, C]}


class Struttura(unittest.TestCase):
    def test_andata_e_ritorno(self):
        c = compatta(SCHEDE, "2026-11-28")
        self.assertEqual(len(c["modello"]), 3)
        self.assertNotIn("AA01", c["differenze"])            # uguale alla tipica
        self.assertEqual(c["differenze"]["AA02"]["in_piu"], [1, 1])  # due vice direttori in più
        self.assertTrue(uguali(espandi(c), SCHEDE))

    def test_confronto_segnala_campi_spariti(self):
        dopo = {k: list(v) for k, v in SCHEDE.items()}
        dopo["AA03"] = [A, {**C, "campi": []}]               # sparisce il campo "doccia" in una scheda
        with tempfile.TemporaryDirectory() as tmp:
            cartella = Path(tmp) / "raw" / "schede-trasparenza" / "struttura"
            cartella.mkdir(parents=True)
            scrivi_gz(cartella / "2026-11-27.json.gz", json.dumps(compatta(SCHEDE, "2026-11-27")))
            scrivi_gz(cartella / "2026-11-28.json.gz", json.dumps(compatta(dopo, "2026-11-28")))
            vecchio, checks.DATA = checks.DATA, Path(tmp)
            try:
                righe = "\n".join(checks.confronta_strutture())
            finally:
                checks.DATA = vecchio
            self.assertIn("Spazi detentivi › Stanze di detenzione", righe)
            self.assertIn("2026-11-27 → 2026-11-28", righe)
            self.assertEqual(leggi(cartella / "2026-11-28.json.gz")["formato"], 2)


if __name__ == "__main__":
    unittest.main()
