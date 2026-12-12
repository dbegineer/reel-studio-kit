#!/bin/sh
# Put a film's text + CTA on top of real footage (Strings of Life clips, phone videos).
#   1. spec.json: "look": "matte"; render twice, once with "matte_bg": "#000" and once with "#fff"
#   2. sh kit/kit/footage.sh black.mp4 white.mp4 footage.mp4 out.mp4
# Why two renders: on black the overlay is B = colour*alpha; on white it is B + 255*(1-alpha).
# So out = B + (W - B) * footage / 255 per channel: exact alpha for glows, shadows and the scrim.
set -e
BLK=$1; WHT=$2; FOOT=$3; OUT=$4
ffmpeg -v error -y -i "$BLK" -i "$WHT" -i "$FOOT" -filter_complex "\
[0:v]format=gbrp,split[b1][b2];\
[1:v]format=gbrp[w];\
[2:v]format=gbrp[v];\
[w][b1]blend=all_mode=difference[d];\
[d][v]blend=all_mode=multiply[m];\
[m][b2]blend=all_mode=addition,format=yuv420p[o]" \
  -map "[o]" -an -c:v libx264 -preset veryfast -crf 20 -movflags +faststart "$OUT"
echo "$OUT"
