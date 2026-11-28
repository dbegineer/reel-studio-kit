#!/bin/sh
# Make a film folder inside the library from a template.
#   sh kit/new_film.sh <slug> <explainer|mood> <channel_id> [vertical|landscape|square]
#   vertical = 1080x1920 reel/short (default) · landscape = 1920x1080 full video (YouTube) · square = 1080x1080
set -e
KIT=$(cd "$(dirname "$0")/.." && pwd)
LIB=${LIB:-/home/claude/lemomo-ai/lemo-opuscar}
SLUG=$1; TPL=$2; CHAN=$3; FMT=${4:-vertical}
case $FMT in vertical) WH='1080 1920';; landscape) WH='1920 1080';; square) WH='1080 1080';; *) echo "bad format $FMT"; exit 1;; esac
set -- $WH; FW=$1; FH=$2
D="$LIB/films/$SLUG"
[ -e "$D" ] && { echo "exists: $D"; exit 1; }
mkdir -p "$D"
cp "$KIT/templates/$TPL/"* "$D/"
sed "s/^export const W = [0-9]*, H = [0-9]*;/export const W = $FW, H = $FH;/" "$KIT/kit/engine.vertical.js" > "$D/engine.js"
sed -i "s/width=\"1080\" height=\"1920\"/width=\"$FW\" height=\"$FH\"/" "$D/index.html"
cp "$KIT/kit/brand.js" "$D/brand.js"
mkdir -p "$D/kit" && cp -r "$KIT/channels.json" "$KIT/channels" "$KIT/kit" "$D/kit/"
if [ "$TPL" = "explainer" ]; then echo "{\"channel\": \"$CHAN\"}" > "$D/film.json"; else sed "s/\"channel\": \"[^\"]*\"/\"channel\": \"$CHAN\"/" "$D/spec.example.json" > "$D/spec.json"; fi
echo "$D  (${FW}x${FH}: render with --size ${FW}x${FH})"
