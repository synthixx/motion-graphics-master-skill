#!/bin/bash
# usage: kit/build_look.sh <project dir> <look id> [cards]
#   <project dir>/build/words.js   var W=[["word",start_s,end_s],...]; var S=[card start frames]; var NSC=<cards>; var TOTAL=<frames>;   (format: kit/proof_words.js)
#   <project dir>/assets/*.png     the cut-outs (split_sheet.py output)
#   <project dir>/build/look.jsx   a copy of templates/<look id>/look.jsx, edited for this film (SET / KEYW / files / devices)
# EffectCraft GUI must be running with `effectcraft.exe --control 9877` and the project open. Builds the main comp (step 0) and one precomp per card (step 1..N); NEVER exports.
set -e; KIT="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$1" && pwd)"; ID=$2; N=${3:-4}
CLI="/c/Program Files/ArtCraft/EffectCraft/effectcraft-cli.exe"
[ -f "$P/build/look.jsx" ] || cp "$KIT/../templates/$ID/look.jsx" "$P/build/look.jsx"
{ echo "var MAIN, DIR = \"$P/assets/\";"; cat "$P/build/words.js" "$KIT/ec_core.jsx" "$P/build/look.jsx"; } > "$P/build/_all.jsx"
for n in $(seq 0 $N); do { cat "$P/build/_all.jsx"; echo "step($n); app.project.save();"; } > "$P/build/_step.jsx"; echo -n "step $n: "; "$CLI" script --bridge 9877 "$P/build/_step.jsx" 2>&1 | tail -2 | head -c 300; echo; done
# stills for QC: $CLI render-frame --bridge 9877 --comp "LOOK <id>" --time 1.8 --max-side 800 --out stills/a.png   (or MCP render_frame with times = contact sheet)
