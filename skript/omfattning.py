"""Tjänstens omfattning: Arbetsförmedlingens uppgift (heltid/deltid), rättad när annonstexten tydligt säger annat."""
import re

# nyckel, namn på kortet och i filtret
TYPER = [
    ("heltid", "Heltid"),
    ("bada", "Hel- eller deltid"),
    ("deltid", "Deltid"),
    ("ovrigt", "Behovsanställning eller ej angivet"),
]

# "Omfattning: 80–100 %", "Tjänsten är på 20-40%", "vikariat på 75%"
PROCENT = re.compile(r"\b(?:omfattning(?:en)?|uppdraget är|tjänsten är|uppdraget omfattar|vikariat|deltidsuppdrag)\b[^.\n%()]{0,45}?"
                     r"(?<!\d)(\d{2,3})(?:\s?%)?(?:\s?(?:[-–]|till)\s?(\d{2,3}))?\s?(?:%|procent)", re.I)
# Undervisning, kombinationstjänster och tak ("högst 20 %") är inte tjänstens omfattning
INTE_TJANSTEN = re.compile(r"högst|\bmax|kombin|enhetschef|semester|lön", re.I)
# Gäller just den här tjänsten. "Deltid är en möjlighet" är en allmän policy och räknas inte.
DELTID_MOJLIG = re.compile(r"heltid\w* med möjlighet till deltid|deltid ner till \d+\s?%", re.I)
HELTID_I_TEXT = re.compile(r"omfattning(?:en)?(?: är)?:? heltid", re.I)


def procent(text):
    """(lägst, högst) ur annonstexten, eller None."""
    for m in PROCENT.finditer(text or ""):
        lag, hog = int(m.group(1)), int(m.group(2) or m.group(1))
        if 10 <= lag <= hog <= 100 and not INTE_TJANSTEN.search(m.group(0)):
            return lag, hog
    return None


def hitta_omfattning(text, uppgift=None):
    """(grupp, procent som text). uppgift: Arbetsförmedlingens "Heltid", "Deltid" eller None."""
    text = text or ""
    p = procent(text)
    if p and p[0] < p[1]:  # ett spann är tydligt och går före uppgiften
        return ("bada" if p[1] == 100 else "deltid"), f"{p[0]}–{p[1]} %"
    if uppgift == "Heltid":  # en enstaka siffra räcker inte för att ändra heltid
        return ("bada", "") if DELTID_MOJLIG.search(text) else ("heltid", "")
    if HELTID_I_TEXT.search(text):
        return "heltid", ""
    if p and p[1] < 100:
        return "deltid", f"{p[0]} %"
    return ("deltid", "") if uppgift == "Deltid" else ("ovrigt", "")
