#!/usr/bin/env bash
# Exportiert technical_report.md und docs/deck/deck.html als PDF für die Abgabe.
# Aufruf aus dem Repo-Wurzelordner: bash scripts/abgabe/export.sh
# Braucht: pandoc, Google Chrome.
set -euo pipefail
cd "$(dirname "$0")/../.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
TMP="$(mktemp -d)"
TITLE="$(head -1 technical_report.md | sed 's/^# //; s/`//g')"

pandoc technical_report.md -f gfm -t html5 --standalone \
  --metadata pagetitle="$TITLE" \
  --css "$PWD/scripts/abgabe/report.css" -o "$TMP/report.html"
# Relative Links (docs/…, LICENSE) zeigen im PDF ins Leere: auf GitHub umbiegen
sed -i '' -E 's#href="(docs/|src/|data/|LICENSE|README)#href="https://github.com/SheylaSam/basel-css/blob/main/\1#g' "$TMP/report.html"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PWD/404SleepNotFound_Report.pdf" "file://$TMP/report.html" 2>/dev/null

"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PWD/404SleepNotFound_Pitch.pdf" "file://$PWD/docs/deck/deck.html" 2>/dev/null

rm -rf "$TMP"
python3 - <<'PY'
import re
for f in ["404SleepNotFound_Report.pdf", "404SleepNotFound_Pitch.pdf"]:
    data = open(f, "rb").read()
    n = len(re.findall(rb"/Type\s*/Page[^s]", data))
    print(f"{f}: {n} Seiten")
PY
