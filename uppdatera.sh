#!/bin/bash
# Hämtar nya annonser och/eller kopierar in kurskalendern, och bygger om index.html.
# Kör:  ./uppdatera.sh            (både annonser och kalender)
#       ./uppdatera.sh kalender   (bara kalendern, tar några sekunder)
#       ./uppdatera.sh annonser   (bara annonserna)
set -euo pipefail
cd "$(dirname "$0")"
PY="$(command -v python3 || echo /usr/bin/python3)"
LAGE="${1:-allt}"
case "$LAGE" in
  allt|kalender|annonser) ;;
  *) echo "Okänt val: $LAGE. Kör: ./uppdatera.sh [kalender|annonser]" >&2; exit 1 ;;
esac
if [ "$LAGE" != kalender ]; then
  echo "== $(date '+%Y-%m-%d %H:%M') Hämtar annonser"
  "$PY" skript/hamta_annonser.py
fi
if [ "$LAGE" != annonser ]; then
  # Hämta senaste kalenderfilen från ~/rhad-kalender om den finns (bara på din dator)
  NY_KAL="$(ls -t "$HOME"/rhad-kalender/*.ics 2>/dev/null | head -1 || true)"
  # Kopieras bara in om den är nyare än data/kurskalender.ics, så en nyare fil i projektet aldrig skrivs över
  if [ -n "$NY_KAL" ] && [ "$NY_KAL" -nt data/kurskalender.ics ]; then
    cp "$NY_KAL" data/kurskalender.ics; echo "== Kalender: $(basename "$NY_KAL")"
  else
    echo "== Kalender: ingen nyare fil i ~/rhad-kalender, behåller data/kurskalender.ics"
  fi
fi
# Lokala tillägg som inte publiceras (privat/ står i .gitignore)
if [ "$LAGE" != kalender ] && [ -x privat/kor.sh ]; then
  privat/kor.sh || true
fi
echo "== Bygger index.html"
"$PY" skript/bygg_sida.py
echo "== Testar"
./testa.sh
