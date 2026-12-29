// Funktions- och säkerhetstester för sidans logik (skript/logik.js). Kör: node --test tester/*.test.cjs
const test = require("node:test");
const assert = require("node:assert/strict");
const L = require("../skript/logik.js");

test("esc gör HTML ofarlig, även i attribut", () => {
  assert.equal(L.esc('<img src=x onerror="alert(1)">'), "&lt;img src=x onerror=&quot;alert(1)&quot;&gt;");
  assert.equal(L.esc("a'b & c"), "a&#39;b &amp; c");
  assert.equal(L.esc(null), "");
  assert.equal(L.esc(undefined), "");
  assert.equal(L.esc(42), "42");
});

test("count räknar värden och listor, flest först", () => {
  const r = L.count([{ a: ["x", "y"] }, { a: ["x"] }, { a: [] }, { a: [""] }], o => o.a);
  assert.deepEqual(r, [["x", 2], ["y", 1]]);
});

test("sökning: ord matchas från början av ett ord", () => {
  const m = L.makeMatcher("gis");
  assert.equal(m("erfarenhet av gis och kartor"), true);
  assert.equal(m("god kunskap i GIS"), true);
  assert.equal(m("logistik och registrering"), false);
  assert.equal(L.makeMatcher("krisled")("du leder krisledningsstaben"), true);
});

test("sökning: flera ord betyder att alla måste finnas", () => {
  const m = L.makeMatcher("räddningstjänst körkort");
  assert.equal(m("räddningstjänst, b-körkort krävs"), true);
  assert.equal(m("räddningstjänsten söker"), false);
});

test("sökning: svenska tecken och skiftläge", () => {
  assert.equal(L.makeMatcher("Övning")("planera övningar"), true);
  assert.equal(L.makeMatcher("SÄKERHETSPRÖVNING")("säkerhetsprövning görs"), true);
});

test("sökning: specialtecken tolkas bokstavligt och kraschar inte (ingen regex-injektion)", () => {
  for (const q of ["(", "[", "a+b", ".*", "\\", "$^", "risk- och", "c++", "(?<x>)"]) {
    assert.doesNotThrow(() => L.makeMatcher(q)("text"));
  }
  assert.equal(L.makeMatcher(".*")("vad som helst"), false);
  assert.equal(L.makeMatcher("c++")("kunskap i c++"), true);
  assert.equal(L.makeMatcher("risk- och")("risk- och sårbarhetsanalys"), true);
});

test("sökning: tom sökning matchar allt, null-text tål", () => {
  assert.equal(L.makeMatcher("")("x"), true);
  assert.equal(L.makeMatcher("   ")("x"), true);
  assert.equal(L.makeMatcher("x")(null), false);
});

test("kalTyp klassar händelser", () => {
  assert.deepEqual(L.kalTyp({ titel: "Inlämning PM", uppgift: true }), ["Uppgift/inlämning", "typ-inl"]);
  assert.deepEqual(L.kalTyp({ titel: "Kursstart – Personsäkerhet II", plats: "Distans (Canvas)" }), ["Kursstart", ""]);
  assert.deepEqual(L.kalTyp({ titel: "Webbinarium – myter", plats: "Zoom" }), ["Distans", "plain"]);
  assert.deepEqual(L.kalTyp({ titel: "Campusträff", plats: "Karlstads universitet, sal 3D418" }), ["Campus", "typ-campus"]);
  assert.deepEqual(L.kalTyp({ titel: "Något", plats: "" }), ["Övrigt", "plain"]);
});

test("kalRubrik tar bort kursnamnet ur titeln", () => {
  assert.equal(L.kalRubrik("Hantering av naturkatastrofer 1 – campusträff", "Hantering av naturkatastrofer 1"), "Campusträff");
  assert.equal(L.kalRubrik("Kursstart – Teoribildning inom riskhantering", "Teoribildning inom riskhantering"), "Kursstart");
  assert.equal(L.kalRubrik("Personsäkerhet I – campusträff", "Personsäkerhet I: skadeanalys och riskbedömning"), "Campusträff");
  assert.equal(L.kalRubrik("inlämning PM", "Övrigt"), "Inlämning PM");
});

test("klock formaterar tider", () => {
  assert.equal(L.klock({ heldag: true }), "Heldag");
  assert.equal(L.klock({ start: "2026-10-09T23:59", slut: "2026-10-09T23:59" }), "senast 23:59");
  assert.equal(L.klock({ start: "2026-11-10T13:15", slut: "2026-11-10T16:00" }), "13:15–16:00");
});

test("aktivaFilter räknar valda filter", () => {
  assert.equal(L.aktivaFilter({ status: "alla", match: "alla" }), 0);
  assert.equal(L.aktivaFilter({ lan: "Skåne län", kommun: "Malmö", status: "aktuell", match: "Hög" }), 4);
});

test("sakerAnnonsUrl släpper bara igenom Platsbanken över https", () => {
  const ok = "https://arbetsformedlingen.se/platsbanken/annonser/31687701";
  assert.equal(L.sakerAnnonsUrl(ok), ok);
  for (const bad of ["javascript:alert(1)", "http://arbetsformedlingen.se/platsbanken/annonser/1",
    "https://arbetsformedlingen.se.evil.com/platsbanken/annonser/1", "https://arbetsformedlingen.se/platsbanken/annonser/1\"onmouseover=x", "", null]) {
    assert.equal(L.sakerAnnonsUrl(bad), "", String(bad));
  }
});


test("erfarenhetsfiltret", () => {
  const kraver = { erfarenheter: ["Erfarenhet av SimCorp"] };
  const ny = { erfarenheter: [], junior: true };
  assert.equal(L.erfarenhetOk(kraver, "alla"), true);
  assert.equal(L.erfarenhetOk(kraver, "ja"), true);
  assert.equal(L.erfarenhetOk(kraver, "nej"), false);
  assert.equal(L.erfarenhetOk(ny, "nej"), true);
  assert.equal(L.erfarenhetOk(ny, "ny"), true);
  assert.equal(L.erfarenhetOk(kraver, "ny"), false);
  assert.equal(L.erfarenhetOk({}, "nej"), true);
  assert.equal(L.aktivaFilter({ status: "alla", match: "alla", erf: "ny" }), 1);
  assert.equal(L.aktivaFilter({ status: "alla", match: "alla", klim: "risk" }), 1);
  assert.equal(L.aktivaFilter({ status: "alla", match: "alla", klim: "" }), 0);
});

test("hela annonstexten blir stycken och escapas", () => {
  assert.equal(L.annonsHtml("Om jobbet\n\n<img src=x>"), "<p>Om jobbet</p><p>&lt;img src=x&gt;</p>");
  assert.equal(L.annonsHtml(undefined), "");
});

test("bestämda examina och anställningskrav visas på kortet", () => {
  assert.deepEqual(L.kortKrav({ krav: ["Akademisk examen", "Körkort", "Tidigare erfarenhet"] }), ["Akademisk examen", "Körkort"]);
  assert.deepEqual(L.kortKrav({ krav: ["Akademisk examen", "Körkort"], examen: ["Socionomexamen"] }), ["Socionomexamen", "Körkort"]);
  const prof = { krav: [], erfarenheter: [], anstallning: "gästprofessor" };
  assert.deepEqual(L.kortKrav(prof), ["Anställning som gästprofessor"]);
  assert.equal(L.erfarenhetOk(prof, "nej"), false);
  assert.equal(L.erfarenhetOk(prof, "ja"), true);
  assert.deepEqual(L.kortKrav({}), []);
});

test("kortets datum och omfattning", () => {
  const L = require("../skript/logik.js");
  assert.match(L.datumText({ status: "aktuell", sista: "2027-01-15", publicerad: "2026-12-29" }), /^Sista dag 15 jan\.? 2027$/);
  assert.match(L.datumText({ status: "arkiverad", sista: "2026-11-30", publicerad: "2026-11-05" }), /^Publicerad nov\.? 2026$/);
  assert.equal(L.datumText({ status: "aktuell", sista: "", publicerad: "2026-12-29" }), "Ingen sista dag angiven");
  assert.equal(L.omfText({ omf: "deltid", omf_procent: "75 %" }), "Deltid 75 %");
  assert.equal(L.omfText({ omf: "heltid", omf_procent: "" }), "Heltid");
});
