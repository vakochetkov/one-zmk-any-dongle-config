#!/usr/bin/env python3
"""Build a one-picture "stacked" chart from keymap-drawer/ergonaut_one.yaml.

Each key shows its default-layer legend in the centre (hold function at the
bottom) and, in coloured corners, what it does on the other layers:

    top-left  LOWER (hold Enter/Esc)   top-right  RAISE (hold Tab/Del)
    bottom-right  ADJUST (hold LOWER + RAISE)

An extra legend key is placed in the gap between the halves.

Writes keymap-drawer/stacked.yaml and keymap-drawer/stacked-layout.json.
With --fix-svg FILE it instead moves each hold legend from the bottom edge to
just under the tap legend, so it does not collide with the bottom corners.
Run by keymap-drawer/draw.sh after `keymap parse` and after `keymap draw`.
Same approach as the Charybdis config (vakochetkov/zmk-for-charybdis).
"""
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PHYSICAL = ROOT / "config/ergonaut_one.json"

CORNERS = [("lower", "tl"), ("raise", "tr"), ("adjust", "br")]

# Corner text is small: shorten long legends (after newlines become spaces).
SHORT = {
    "Page Up": "PgUp", "Page Down": "PgDn", "Print Scrn": "PrtSc", "Pause Break": "Pause",
    "Insert": "Ins", "Caps Lock": "Caps", "Vol Up": "Vol+", "Vol Down": "Vol−",
    "Out USB": "USB", "Out BLE": "BLE", "BT 1": "BT1", "BT 2": "BT2", "BT 3": "BT3",
    "BT 4": "BT4", "BT 5": "BT5", "BT CLR": "BT clr", "SLCK": "ScrLk", "CLCK": "Caps",
    "Play Pause": "Play", "KP NUM": "NumLk", "KP SLASH": "KP/", "KP MULTIPLY": "KP*",
    "KP MINUS": "KP−", "KP PLUS": "KP+", "KP DOT": "KP.", "MUTE": "Mute", "APP": "Menu",
}


def text(key, layer=""):
    """Short corner legend for a parsed key, or '' for nothing ('●' = this layer's own key)."""
    if key is None or key == "":
        return ""
    if isinstance(key, str):
        return short(key)
    if key.get("type") in ("trans", "ghost"):
        return ""
    t = str(key.get("t", "")).replace("\n", " ")
    if key.get("type") == "held":
        return "●"
    return short(t)


def short(t):
    """Corner-sized legend: SHORT table, keypad digits as KP7."""
    if re.fullmatch(r"KP \d", t):
        return t.replace(" ", "")
    return SHORT.get(t, t)


def physical_keys():
    """Position and rotation of every key, in key units, from config/ergonaut_one.json."""
    layout = json.loads(PHYSICAL.read_text())["layouts"]["LAYOUT"]["layout"]
    return [{k: v for k, v in key.items() if k in ("x", "y", "r", "rx", "ry")} for key in layout]


def main():
    parsed = yaml.safe_load((HERE / "ergonaut_one.yaml").read_text())
    layers = parsed["layers"]
    base = layers["default"]
    keys = []
    for pos, bkey in enumerate(base):
        b = bkey if isinstance(bkey, dict) else {"t": bkey}
        out = {"t": str(b.get("t", "")), "type": "base"}
        if b.get("h"):
            out["h"] = str(b["h"])
        base_text = text(b)
        for layer, corner in CORNERS:
            c = text(layers[layer][pos], layer)
            if c and c != base_text:
                out[corner] = c
        keys.append(out)

    # Legend key in the empty gap between the halves.
    keys.append({"t": "BASE", "h": "hold", "tl": "LWR", "tr": "RSE",
                 "br": "ADJ", "type": "legend"})
    layout = physical_keys()
    layout.append({"x": 7, "y": 1.25})

    (HERE / "stacked.yaml").write_text(yaml.safe_dump(
        {"layers": {"Ergonaut One · all layers": keys}}, allow_unicode=True, sort_keys=False))
    (HERE / "stacked-layout.json").write_text(json.dumps(
        {"layouts": {"LAYOUT": {"layout": layout}}}, indent=1))


def fix_svg(path):
    """Lift hold legends off the bottom edge; nudge their tap legend up to make room."""
    svg = Path(path).read_text()

    def lift(group):
        g = group.group(0)
        if ' hold">' not in g:
            return g
        g = re.sub(r'(<text x="0" y=")0(" class="key \w+ tap">)', r"\g<1>-7\2", g)
        return re.sub(r'(<text x="0" y=")-?\d+(" class="key \w+ hold">)', r"\g<1>17\2", g)

    Path(path).write_text(re.sub(r"<g transform[^>]*keypos-\d+\">.*?</g>", lift, svg, flags=re.S))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fix-svg":
        fix_svg(sys.argv[2])
    else:
        main()
