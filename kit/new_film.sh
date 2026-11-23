#!/bin/sh
# Make a film folder inside the library from a template.
#   sh kit/new_film.sh <slug> <explainer|mood> <channel_id>
set -e
KIT=$(cd "$(dirname "$0")/.." && pwd)
LIB=${LIB:-/home/claude/lemomo-ai/lemo-opuscar}
SLUG=$1; TPL=$2; CHAN=$3
D="$LIB/films/$SLUG"
[ -e "$D" ] && { echo "exists: $D"; exit 1; }
mkdir -p "$D"
cp "$KIT/templates/$TPL/"* "$D/"
cp "$KIT/kit/engine.vertical.js" "$D/engine.js"
cp "$KIT/kit/brand.js" "$D/brand.js"
mkdir -p "$D/kit" && cp -r "$KIT/channels.json" "$KIT/channels" "$KIT/kit" "$D/kit/"
if [ "$TPL" = "explainer" ]; then echo "{\"channel\": \"$CHAN\"}" > "$D/film.json"; else sed "s/\"channel\": \"[^\"]*\"/\"channel\": \"$CHAN\"/" "$D/spec.example.json" > "$D/spec.json"; fi
echo "$D"
