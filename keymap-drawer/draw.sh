#!/bin/sh
# Draws the printable keymap charts into keymap-drawer/:
#   ergonaut_one.svg/.png  one diagram per layer
#   stacked.svg/.png       all layers on one keyboard, other layers in coloured corners
# Needs: pip install keymap-drawer resvg-py
# Print: open an SVG or PNG and print it landscape, fit to page.
set -e
cd "$(dirname "$0")/.."
KEYMAP=config/boards/shields/ergonaut_one/ergonaut_one.keymap
png() {
  python3 -c "import resvg_py, sys; open(sys.argv[2], 'wb').write(bytes(resvg_py.svg_to_bytes(svg_path=sys.argv[1], zoom=2, background='white')))" "$1" "$2"
}
keymap -c keymap-drawer/config.yaml parse -z "$KEYMAP" > keymap-drawer/ergonaut_one.yaml
keymap -c keymap-drawer/config.yaml draw keymap-drawer/ergonaut_one.yaml \
  -j config/ergonaut_one.json > keymap-drawer/ergonaut_one.svg
png keymap-drawer/ergonaut_one.svg keymap-drawer/ergonaut_one.png

python3 keymap-drawer/make_stacked.py
keymap -c keymap-drawer/config-stacked.yaml draw keymap-drawer/stacked.yaml \
  -j keymap-drawer/stacked-layout.json > keymap-drawer/stacked.svg
python3 keymap-drawer/make_stacked.py --fix-svg keymap-drawer/stacked.svg
png keymap-drawer/stacked.svg keymap-drawer/stacked.png
