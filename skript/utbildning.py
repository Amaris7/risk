"""Vilken utbildning en annons kräver, jämfört med masterprogrammet Riskhantering i samhället.

Reglerna läser bara annonstexten och kan läsa fel. Därför visas annonsens egen formulering på kortet,
och ingen annons tas bort på grund av grupperna.
"""
import re

# nyckel, namn på kortet och i filtret
TYPER = [
    ("prog", "Passar programmet"),
    ("allman", "Allmän akademisk"),
    ("oppet", "Annat ämne men öppet"),
    ("annan", "Kräver annan utbildning"),
    ("inget", "Inget krav hittat"),
]

# Meningen ställer ett utbildningskrav på högre nivå
KRAV = re.compile(r"högskole(?!prov|direktör)\w*|universitets(?:-|/|utbildning|examen|studier|nivå)|universitet(?:/| eller )|från (?:universitet|högskola|yrkeshögskola)|akademisk nivå|(?:bachelor|master|university)\W?s? degree|akademisk\w* [^.;]{0,25}(?:examen|utbildning|bakgrund)|\w*examen\b|"
                  r"eftergymnasial\w*|\butbildning(?:en|ar)? (?:eller (?:\w+ )?erfarenhet inom|inom|i|som|motsvarande|med inriktning)\b|\butbildad\b|"
                  r"\w*inriktad utbildning|\w*ingenjörs?utbildning|(?:civil|brand|högskole)ingenjör\b|officersutbildning|polisutbildning|\w+[a-zåäö]utbildning inom", re.I)
# Meningar som nämner utbildning men inte är krav på den sökande
BRUS = re.compile(r"forskarutbildning|högre utbildning|doktorsexamen|(?<!efter)gymnasie(?:examen|utbildning|kompetens|skola)(?!.*eftergymnasial)|önskvärd|bifoga|examensbevis|"
                  r"bedriv|hanteras|startar|ingår utbildning|utbildning i form av|ärenden|obligatorisk utbildning|"
                  r"\butbildning(?:ar|en)?\b.{0,40}(?:genomför|håll(?!bar)|planera)|(?:hålla|genomföra|leda|planera|utveckla|ansvara|samordna|erbjuda|delta)\w* .{0,40}utbildning|"
                  r"\butbildning(?:ar)? (?:inom|i) .{0,60}(?:för|till) (?:medarbetare|personal|chefer|kommun)|^(?:erfarenhet|goda? kunskap|förmåga)", re.I)
ARBETSGIVAREN = re.compile(r"\bdu får\b|\bfår du\b|bidrar du|arbetar du|du kommer att få|\berbjuder\b|möjlighet att|\bvi har\b|\bvår |\bvåra |\bvi är\b", re.I)
# "… eller annan utbildning som arbetsgivaren bedömer likvärdig"
ALTERNATIV = re.compile(r"[,\s]\s*(?:eller|alternativt|alt|och/eller)\.?\s+(?:(?:en|ett|har|har du|av|med|inom)\s+)*"
                        r"(?:ann(?:an|at)|andra|motsvarande|längre|lång|flerårig|mångårig|minst \w+ års|likvärdig\w*|liknande|närliggande|erfarenhet\w*|relevant|arbetslivs\w*|yrkeserfarenhet|har erhållit|kunskaper)\b|"
                        r"\blikvärdig|motsvarande (?:kompetens|erfarenhet|kunskap)|\bäven annan\b|\bi kombination med\b", re.I)
EXEMPEL = re.compile(r"\bexempelvis\b|\btill exempel\b|\b(?:t )?ex\b|\bsåsom\b|\bbland annat\b|\bbl a\b", re.I)
# Programmets område: risk, kris, beredskap och samhällssäkerhet. IT-säkerhet och säkerhetsskydd räknas inte dit.
PROGRAM = re.compile(r"\brisk(?!kapital)|\bcrisis|\bemergency|\bkris|beredskap|samhällsskydd|samhällssäker|katastrof|civilt försvar|totalförsvar|"
                     r"(?<!it-)(?<!it )(?<!informations)(?<!cyber)\bsäkerhet(?:s)?(?!\w*skydd|\w*teknik|spröv|sklass)(?:\b|områd|arbete|vetenskap|inriktad)|personsäkerhet", re.I)
INGENJOR = re.compile(r"\w*ingenjör\w*(?:\s+(?:inom|i|med inriktning mot)\s+[^,;]*)?", re.I)
ANDRA_AMNEN = re.compile(
    r"statsvet|förvaltning\b|statskunskap|samhällsvet|sociolog|samhällsplan|samhällsbyggnad|freds-|miljö|hållbar|klimat|kulturgeograf|naturvet|geolog|juridi|jurist|"
    r"ingenjör|engineering|teknik\b|teknisk|fysik\b|\bbygg|\bbrand|fastighet|elkraft|\bit\b|datavet|systemvet|informationssäk|cybersäk|dataanal|matemati|statistik|"
    r"socionom|kriminolog|beteendevet|socialt arbete|psykolog|pedagog|folkhälso|ekonom|finans|kommunikation|journalist|"
    r"polis|officer|militär|vårdvet|sjukvård|medicin|sjuksköt|farmac|logistik|säkerhetsskydd|verksamhetsskydd|agronom|\bhr\b|personalvet|humanist|humaniora", re.I)
ALLMAN_EXAMEN = re.compile(r"^(?:högskole?|universitets?|akademisk|kandidat|kand|master|masters|magister|yrkeshögskole|yrkes|yh)?-?examen$", re.I)


def _forkorta(s, langd=170):
    s = re.sub(r"\s+", " ", s).strip(" ,;:-–•·*")
    return s if len(s) <= langd else s[:langd].rsplit(" ", 1)[0].rstrip(" ,;:") + " …"


# "högskoleutbildning och erfarenhet av säkerhetsarbete": ämnet hör till erfarenheten, inte utbildningen
ERFARENHET_EFTER = re.compile(r"\b(?:och|samt|med)\s+(?:\w+\s+){0,3}erfarenhet\b.*$", re.I)
# "utbildning, eller motsvarande erfarenhet, med inriktning mot risk": inriktningen gäller utbildningen
INRIKTNING_SIST = re.compile(r",?\s*((?:med inriktning (?:mot|på)|inom exempelvis) .*)$", re.I)
# "akademisk eller annan eftergymnasial utbildning inom säkerhet" är ett krav, inte krav plus alternativ
BADA_NIVAER = re.compile(r"\bakademisk\w* eller annan (eftergymnasial)", re.I)
GYMNASIE = re.compile(r"(?<!efter)gymnasie\w*", re.I)
FORETRADESVIS = re.compile(r"arbetsgivaren bedömer relevant, företrädesvis", re.I)


def klassa(mening):
    """Gruppen för en mening som ställer utbildningskrav."""
    mening = BADA_NIVAER.sub(r"\1", GYMNASIE.sub(" ", mening))
    alt = ALTERNATIV.search(mening) or FORETRADESVIS.search(mening)
    karna = mening
    if alt and alt.start() > 0 and alt.re is ALTERNATIV:
        sist = INRIKTNING_SIST.search(mening, alt.end())
        karna = mening[:alt.start()] + (" " + sist.group(1) if sist else "")
    karna = ERFARENHET_EFTER.sub("", karna)
    if PROGRAM.search(INGENJOR.sub(" ", karna)):
        return "prog"
    egen_examen = any(not ALLMAN_EXAMEN.match(e) for e in re.findall(r"[a-zåäö-]*examen\b", karna, re.I))
    if ANDRA_AMNEN.search(karna) or egen_examen:
        return "oppet" if alt or EXEMPEL.search(karna) else "annan"
    return "allman"


def utbildningskrav(meningar, akademisk=False, sarskilt=""):
    """(grupp, annonsens formulering).
    meningar: kravmeningarna ur annonsen (hamta_annonser.krav_meningar), utan meriterande.
    akademisk: annonsen har kravet "Akademisk examen", och då får gruppen inte bli "inget".
    sarskilt: behörighetskrav som redan plockats ut, t.ex. för doktorandtjänster."""
    if sarskilt:
        return klassa(sarskilt), _forkorta(sarskilt)
    traff = [m for m in meningar if KRAV.search(m) and not BRUS.search(m.strip()) and not ARBETSGIVAREN.search(m)]
    if not traff and akademisk:
        return "allman", ""
    if not traff:
        return "inget", ""
    # Flera meningar: den som ligger närmast programmet avgör. Ett alternativ i en senare mening öppnar kravet.
    grupper = [klassa(m) for m in traff]
    ordning = [k for k, _ in TYPER]
    # En allmän mening ("relevant högskoleutbildning") väger inte tyngre än en som nämner ämnet
    amne = [g for g in grupper if g != "allman"]
    basta = min(amne or grupper, key=ordning.index)
    vald = traff[grupper.index(basta)]
    if basta == "annan" and any(re.match(r"\s*(?:alternativt|motsvarande|även annan)", m, re.I) for m in traff):
        basta = "oppet"
    return basta, "”" + _forkorta(vald) + "”"  # citat ur annonsen


def jamna_forkortningar(text):
    """Punkterna i "t.ex.", "ex." och "bl.a." får inte dela meningen."""
    return re.sub(r"\bbl\.? ?a\.", "bl a", re.sub(r"\b(t\.? ?)?ex\.(?=\s)", lambda m: "t ex" if m.group(1) else "ex", text or ""))
