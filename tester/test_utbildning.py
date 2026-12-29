"""Tester för utbildningskraven, med formuleringar ur riktiga annonser."""
import json
import os
import subprocess
import unittest

import hjalp
import hamta_annonser as H
import utbildning as U


def grupp(text, **kw):
    return U.utbildningskrav(H.krav_meningar(U.jamna_forkortningar(text)), **kw)[0]


class Grupper(unittest.TestCase):
    def kolla(self, vantat, texter):
        for t in texter:
            with self.subTest(t):
                self.assertEqual(grupp(t), vantat)

    def test_passar_programmet(self):
        self.kolla("prog", [
            "Vi söker dig som har en högskoleutbildning inom säkerhet, riskhantering, samhällsskydd, krisberedskap eller motsvarande relevant erfarenhet.",
            "Akademisk eller annan eftergymnasial utbildning inom säkerhetsområdet, exempelvis med inriktning mot säkerhetssamordning.",
            "Eftergymnasial utbildning, eller motsvarande erfarenhet, med inriktning mot risk, brand och säkerhet.",
            "Relevant universitetsutbildning, t.ex. inom ekonomi, juridik eller statsvetenskap med inriktning på krisberedskap.",
            "You have a bachelor or master degree in Risk Management, Engineering, Finance, or a related field.",
            "Vi söker dig med relevant utbildning eller erfarenhet inom exempelvis statsvetenskap, krisberedskap, riskhantering.",
        ])

    def test_allman_akademisk(self):
        self.kolla("allman", [
            "Relevant akademisk utbildning eller annan utbildning som arbetsgivaren bedömer likvärdig.",
            "Akademisk utbildning alternativt längre erfarenhet av säkerhetsarbete som bedöms som likvärdig.",
            "Relevant högskoleutbildning och gedigen erfarenhet av arbete med frågor inom beredskapsområdet.",
            "Gymnasieexamen samt eftergymnasial utbildning som arbetsgivaren bedömer som relevant för arbetet.",
            "Relevant utbildning från högskola eller universitet.",
        ])

    def test_annat_amne_men_oppet(self):
        self.kolla("oppet", [
            # Klimat- och miljöstrateg till miljö- och byggnadsförvaltningen
            "Vi söker dig som har relevant högskoleutbildning inom hållbar utveckling, teknik eller annan utbildning som arbetsgivaren bedömer likvärdig.",
            "Akademisk examen inom exempelvis statsvetenskap, juridik eller offentlig förvaltning.",
            "Socionomexamen eller annan relevant högskoleutbildning.",
            "Agronomexamen med livsmedelsinriktning eller motsvarande utbildning som arbetsgivaren bedömer likvärdig.",
            "Högskoleexamen inom teknik, alternativt minst två års arbetslivserfarenhet inom energibranschen.",
            "Relevant utbildning inom miljö, klimat, hållbarhet eller annan inriktning som vi bedömer likvärdig.",
        ])

    def test_kraver_annan_utbildning(self):
        self.kolla("annan", [
            "Utbildning som brandingenjör med påbyggnadsutbildning RUB.",
            "Utbildning som brandingenjör eller civilingenjör inom riskhantering.",
            "Vi söker dig som har socionomexamen.",
            "Eftergymnasial utbildning inom säkerhetsskydd.",
            "Minst kandidatexamen i offentlig förvaltning.",
        ])

    def test_inget_krav(self):
        self.kolla("inget", [
            "Fullständig gymnasieexamen.",
            "Du planerar och genomför utbildningar och övningar inom krisberedskap.",
            "Meriterande: högskoleutbildning inom riskhantering.",
            "Hos oss får du obligatorisk utbildning i informationssäkerhet.",
            "Lunds universitet grundades 1666.",
            "",
        ])

    def test_akademisk_examen_ger_aldrig_inget_krav(self):
        self.assertEqual(U.utbildningskrav([], akademisk=True), ("allman", ""))

    def test_texten_ar_ett_citat_med_rimlig_langd(self):
        _, t = U.utbildningskrav(["Relevant akademisk utbildning inom " + "krisberedskap och " * 30])
        self.assertTrue(t.startswith("”") and t.endswith("…”"))
        self.assertLessEqual(len(t), 175)


class Samma(unittest.TestCase):
    def test_namnen_ar_samma_i_python_och_javascript(self):
        ut = subprocess.run(["node", "-e", "console.log(JSON.stringify(Object.entries(require('./skript/logik.js').UTB_TYPER)))"],
                            cwd=hjalp.ROT, capture_output=True, text=True, check=True).stdout
        self.assertEqual([tuple(x) for x in json.loads(ut)], U.TYPER)

    def test_publicerad_data(self):
        with open(os.path.join(hjalp.ROT, "data", "annonser.json"), encoding="utf-8") as f:
            ads = json.load(f)["annonser"]
        for a in ads:
            with self.subTest(id=a["id"]):
                self.assertIn(a["utb"], dict(U.TYPER))
                if "Akademisk examen" in a["krav"]:
                    self.assertNotEqual(a["utb"], "inget")
                if a["utb"] == "inget":
                    self.assertEqual(a["utb_text"], "")


if __name__ == "__main__":
    unittest.main()
