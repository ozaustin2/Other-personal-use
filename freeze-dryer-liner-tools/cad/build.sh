#!/usr/bin/env bash
# Export print-ready STLs for one tray size.
#   ./build.sh            -> small
#   ./build.sh large      -> large   (pieces/splits recompute from the bed size)
# Extra OpenSCAD overrides can follow, e.g.  ./build.sh small -D clearance=0.35
set -euo pipefail
cd "$(dirname "$0")"
SIZE="${1:-small}"; shift || true
OUT="../stl/$SIZE"; mkdir -p "$OUT"
D=(-D "tray_size=\"$SIZE\"" "$@")

grid() {  # read "nx ny" from the ECHO output of a file
  local t; t="$(mktemp --suffix=.echo)"
  openscad "${D[@]}" -o "$t" "$1" 2>/dev/null
  sed -n "s/.*$2 split \([0-9]*\) x \([0-9]*\).*/\1 \2/p" "$t" | head -1; rm -f "$t"
}

read NX NY < <(grid liner_punch.scad PLUG)
for ((i=0;i<NX;i++)); do for ((j=0;j<NY;j++)); do
  f="$OUT/A-C_press-plug_${SIZE}_piece-$i-$j.stl"; echo "-> $f"
  openscad "${D[@]}" -D 'part="piece"' -D pi=$i -D pj=$j -o "$f" liner_punch.scad 2>/dev/null
done; done

read NX NY < <(grid tray_shoe.scad SHOE)
for ((i=0;i<NX;i++)); do for ((j=0;j<NY;j++)); do
  f="$OUT/B_tray-shoe-ring_${SIZE}_piece-$i-$j.stl"; echo "-> $f"
  openscad "${D[@]}" -D 'part="piece"' -D pi=$i -D pj=$j -o "$f" tray_shoe.scad 2>/dev/null
done; done

for k in 0 1 2 3; do
  f="$OUT/B_tray-shoe-corner_${SIZE}_$k.stl"; echo "-> $f"
  openscad "${D[@]}" -D 'part="piece"' -D 'shoe_style="corners"' -D pi=$k -o "$f" tray_shoe.scad 2>/dev/null
done
echo done
