"""Tester för tjänstens omfattning, med formuleringar ur riktiga annonser."""
import collections
import json
import os
import subprocess
import unittest

import hjalp
import omfattning as O


class Omfattning(unittest.TestCase):
    def test_exempel(self):
        for text, uppgift, vantat in [
            ("Vi söker en samordnare.", "Heltid", ("heltid", "")),
            ("Vi söker en samordnare.", "Deltid", ("deltid", "")),
            ("Du arbetar vid behov.", None, ("ovrigt", "")),
            ("Omfattning: 75–100%", "Heltid", ("bada", "75–100 %")),
            ("Omfattningen är 75 – 100 % (ca 30 timmar)", "Heltid", ("bada", "75–100 %")),
            ("Uppdraget är på 50-100% och startar i höst", None, ("bada", "50–100 %")),
            ("Heltidsanställning med möjlighet till deltid", "Heltid", ("bada", "")),
            ("Tjänsten är ett vikariat på 75% dagtid", "Deltid", ("deltid", "75 %")),
            ("Tjänsten är på 20-40% av en heltid", "Deltid", ("deltid", "20–40 %")),
            ("Uppdragets omfattning: Deltid, 50% Anställningsform", None, ("deltid", "50 %")),
            ("Omfattning: Heltid 10%", None, ("heltid", "")),
        ]:
            with self.subTest(text):
                self.assertEqual(O.hitta_omfattning(text, uppgift), vantat)

    def test_annat_an_tjanstens_omfattning_andrar_inget(self):
        for text in ["Vi ser heltid som en rättighet och deltid som en möjlighet",
                     "När verksamheten kan tillgodose deltid är det givetvis en möjlighet",
                     "Institutionstjänstgöring i en omfattning av max 20 % av heltid",
                     "Uppdraget är riktat mot VA-verksamheten (ca 50%)",
                     "Tjänsten omfattar 50% Enhetschef och 50% samordnare",
                     "Förbundet har 240 deltidsbrandmän"]:
            with self.subTest(text):
                self.assertEqual(O.hitta_omfattning(text, "Heltid"), ("heltid", ""))

    def test_namnen_ar_samma_i_python_och_javascript(self):
        ut = subprocess.run(["node", "-e", "console.log(JSON.stringify(Object.entries(require('./skript/logik.js').OMF_TYPER)))"],
                            cwd=hjalp.ROT, capture_output=True, text=True, check=True).stdout
        self.assertEqual([tuple(x) for x in json.loads(ut)], O.TYPER)

    def test_filtrens_antal_stammer_med_annonserna(self):
        def las(namn):
            with open(os.path.join(hjalp.ROT, "data", namn), encoding="utf-8") as f:
                return json.load(f)
        ads, filt = las("annonser.json")["annonser"], las("statistik.json")["statistik"]["filter"]
        for falt in ("omf", "utb"):
            antal = collections.Counter(a[falt] for a in ads)
            self.assertEqual({k: n for k, n in filt[falt] if n}, dict(antal))
            self.assertEqual(sum(n for _, n in filt[falt]), len(ads))


if __name__ == "__main__":
    unittest.main()
