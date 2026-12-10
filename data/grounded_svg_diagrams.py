"""
Grounded IEEE/IEC Inline SVG Diagrams for LearnLoop
===================================================
Strictly matches existing Study Notes and Quiz Questions in:
- Basic Circuit Analysis (Ohm's & Kirchhoff's Laws, Series-Parallel, Mesh & Nodal)
- Digital Electronics (Number Systems & Codes, Boolean Algebra, Logic Gates, Combinational Logic)

Every SVG uses crisp dark strokes (#1e293b), standard engineering symbols
(zig-zag resistors, DC voltage/current sources, node dots, IEEE logic gates, K-Maps),
and responsive viewBox sizing for white figure cards.
"""

import html
import re
from typing import Any, Dict, List, Optional

STROKE = "#1e293b"
ACCENT = "#1a6b5f"
HIGHLIGHT = "#d97706"
BLUE = "#2563eb"
RED = "#dc2626"

_SVG_HEADER = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
    'class="w-full h-auto max-w-[560px]" style="max-width: 100%; height: auto;" role="img" aria-label="{label}">'
    '<defs>'
    '<marker id="ll-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
    f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{ACCENT}"/>'
    '</marker>'
    '<marker id="ll-arrow-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
    f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{STROKE}"/>'
    '</marker>'
    '</defs>'
)


def _wrap(w: int, h: int, label: str, body: str) -> str:
    return _SVG_HEADER.format(w=w, h=h, label=label) + body + "</svg>"


def _text(x: float, y: float, txt: str, size: int = 12, weight: str = "bold",
          anchor: str = "middle", fill: str = STROKE, italic: bool = False) -> str:
    style = f"font-family: ui-sans-serif, system-ui, sans-serif; font-size: {size}px; font-weight: {weight};"
    if italic:
        style += " font-style: italic;"
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" style="{style}">{txt}</text>'


def _node(x: float, y: float, r: float = 4, fill: str = STROKE) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def _resistor_h(x1: float, y: float, x2: float, label: str = "", label_dy: float = -12) -> str:
    """Horizontal zig-zag IEEE resistor centered between x1 and x2."""
    mid = (x1 + x2) / 2.0
    rw = 48.0
    s = mid - rw / 2.0
    e = mid + rw / 2.0
    pts = [
        (s, y), (s + 4, y - 7), (s + 12, y + 7), (s + 20, y - 7),
        (s + 28, y + 7), (s + 36, y - 7), (s + 44, y + 7), (e, y)
    ]
    d = f"M {x1} {y} L {s} {y} " + " ".join(f"L {px} {py}" for px, py in pts[1:]) + f" L {x2} {y}"
    out = f'<path d="{d}" fill="none" stroke="{STROKE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    if label:
        out += _text(mid, y + label_dy, label, size=12)
    return out


def _resistor_v(x: float, y1: float, y2: float, label: str = "", label_dx: float = 16, anchor: str = "start") -> str:
    """Vertical zig-zag IEEE resistor centered between y1 and y2."""
    mid = (y1 + y2) / 2.0
    rh = 48.0
    s = mid - rh / 2.0
    e = mid + rh / 2.0
    pts = [
        (x, s), (x + 7, s + 4), (x - 7, s + 12), (x + 7, s + 20),
        (x - 7, s + 28), (x + 7, s + 36), (x - 7, s + 44), (x, e)
    ]
    d = f"M {x} {y1} L {x} {s} " + " ".join(f"L {px} {py}" for px, py in pts[1:]) + f" L {x} {y2}"
    out = f'<path d="{d}" fill="none" stroke="{STROKE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
    if label:
        out += _text(x + label_dx, mid + 4, label, size=12, anchor=anchor)
    return out


def _dc_source_v(x: float, y1: float, y2: float, label: str = "", plus_top: bool = True, label_dx: float = -24, anchor: str = "end") -> str:
    """Vertical DC voltage source circle with + / - polarity between y1 (top) and y2 (bottom)."""
    cy = (y1 + y2) / 2.0
    r = 18
    out = (
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{cy - r}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x}" y1="{cy + r}" x2="{x}" y2="{y2}" stroke="{STROKE}" stroke-width="2"/>'
        f'<circle cx="{x}" cy="{cy}" r="{r}" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    )
    top_sym, bot_sym = ("+", "−") if plus_top else ("−", "+")
    out += _text(x, cy - 4, top_sym, size=13, fill=RED if plus_top else STROKE)
    out += _text(x, cy + 12, bot_sym, size=13, fill=STROKE if plus_top else RED)
    if label:
        out += _text(x + label_dx, cy + 4, label, size=12, anchor=anchor, fill=STROKE)
    return out


def _current_source_v(x: float, y1: float, y2: float, label: str = "", up: bool = True, label_dx: float = -24, anchor: str = "end") -> str:
    """Vertical independent current source circle with arrow."""
    cy = (y1 + y2) / 2.0
    r = 18
    out = (
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{cy - r}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x}" y1="{cy + r}" x2="{x}" y2="{y2}" stroke="{STROKE}" stroke-width="2"/>'
        f'<circle cx="{x}" cy="{cy}" r="{r}" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    )
    if up:
        out += f'<line x1="{x}" y1="{cy + 10}" x2="{x}" y2="{cy - 9}" stroke="{STROKE}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
    else:
        out += f'<line x1="{x}" y1="{cy - 10}" x2="{x}" y2="{cy + 9}" stroke="{STROKE}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
    if label:
        out += _text(x + label_dx, cy + 4, label, size=12, anchor=anchor)
    return out


def _dep_source_v(x: float, y1: float, y2: float, label: str = "", plus_top: bool = True, label_dx: float = 24, anchor: str = "start") -> str:
    """Vertical diamond dependent voltage source."""
    cy = (y1 + y2) / 2.0
    r = 20
    pts = f"{x},{cy - r} {x + r},{cy} {x},{cy + r} {x - r},{cy}"
    out = (
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{cy - r}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x}" y1="{cy + r}" x2="{x}" y2="{y2}" stroke="{STROKE}" stroke-width="2"/>'
        f'<polygon points="{pts}" fill="#fffbeb" stroke="{STROKE}" stroke-width="2"/>'
    )
    top_sym, bot_sym = ("+", "−") if plus_top else ("−", "+")
    out += _text(x, cy - 4, top_sym, size=12, fill=RED if plus_top else STROKE)
    out += _text(x, cy + 12, bot_sym, size=12, fill=STROKE if plus_top else RED)
    if label:
        out += _text(x + label_dx, cy + 4, label, size=12, anchor=anchor, fill=HIGHLIGHT)
    return out


def _ground(x: float, y: float) -> str:
    return (
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 10}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x - 12}" y1="{y + 10}" x2="{x + 12}" y2="{y + 10}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x - 8}" y1="{y + 15}" x2="{x + 8}" y2="{y + 15}" stroke="{STROKE}" stroke-width="2"/>'
        f'<line x1="{x - 4}" y1="{y + 20}" x2="{x + 4}" y2="{y + 20}" stroke="{STROKE}" stroke-width="2"/>'
    )


def _gate_and(x: float, y: float, w: float = 44, h: float = 34, nand: bool = False, label: str = "") -> str:
    r = h / 2.0
    d = f"M {x} {y} L {x + w - r} {y} A {r} {r} 0 0 1 {x + w - r} {y + h} L {x} {y + h} Z"
    out = f'<path d="{d}" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    if nand:
        out += f'<circle cx="{x + w + 4}" cy="{y + r}" r="4" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    if label:
        out += _text(x + (w - 4) / 2.0, y + r + 4, label, size=10, fill=ACCENT)
    return out


def _gate_or(x: float, y: float, w: float = 48, h: float = 34, xor: bool = False, nor: bool = False, label: str = "") -> str:
    cy = y + h / 2.0
    d = (
        f"M {x} {y} Q {x + w * 0.65} {y} {x + w} {cy} "
        f"Q {x + w * 0.65} {y + h} {x} {y + h} "
        f"Q {x + 12} {cy} {x} {y} Z"
    )
    out = f'<path d="{d}" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    if xor:
        out += f'<path d="M {x - 6} {y} Q {x + 6} {cy} {x - 6} {y + h}" fill="none" stroke="{STROKE}" stroke-width="2"/>'
    if nor:
        out += f'<circle cx="{x + w + 4}" cy="{cy}" r="4" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    if label:
        out += _text(x + w * 0.48, cy + 4, label, size=10, fill=ACCENT)
    return out


# =============================================================================
# 1. STUDY NOTE GROUNDED SVG DIAGRAMS (Matching Exact Note Examples)
# =============================================================================

# --- Basic Circuit Analysis: Ohm's & Kirchhoff's Laws ---
SVG_OHM_EASY = _wrap(
    460, 200,
    "Single-loop circuit with 12V battery, R1=4 ohm, R2=2 ohm, current I=2A",
    _dc_source_v(90, 40, 160, "12 V", plus_top=True)
    + _resistor_h(90, 40, 290, "R1 = 4 Ω (V1 = 8 V)")
    + _resistor_v(290, 40, 160, "R2 = 2 Ω (V2 = 4 V)", label_dx=14)
    + f'<line x1="90" y1="160" x2="290" y2="160" stroke="{STROKE}" stroke-width="2"/>'
    + f'<path d="M 155 110 A 28 28 0 1 1 180 128" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(170, 102, "I = 2 A", size=13, fill=ACCENT)
    + _node(90, 40) + _node(290, 40) + _node(290, 160) + _node(90, 160)
)

SVG_OHM_MEDIUM = _wrap(
    480, 200,
    "Power balance loop: 18V source, 3 ohm resistor, and 12V battery being charged at 2A",
    _dc_source_v(85, 45, 160, "18 V (36 W supplied)", plus_top=True, label_dx=-14)
    + _resistor_h(85, 45, 295, "R = 3 Ω (12 W absorbed)")
    + _dc_source_v(295, 45, 160, "12 V (24 W absorbed)", plus_top=True, label_dx=22, anchor="start")
    + f'<line x1="85" y1="160" x2="295" y2="160" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="140" y1="30" x2="215" y2="30" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(178, 22, "I = 2 A", size=12, fill=ACCENT)
)

SVG_OHM_HARD = _wrap(
    460, 200,
    "Dependent voltage source loop: 10V source, 2 ohm resistor Vx, and 2Vx VCVS",
    _dc_source_v(85, 45, 160, "10 V", plus_top=True)
    + _resistor_h(85, 45, 290, "2 Ω (+ Vx −)")
    + _dep_source_v(290, 45, 160, "2·Vx (VCVS)", plus_top=True)
    + f'<line x1="85" y1="160" x2="290" y2="160" stroke="{STROKE}" stroke-width="2"/>'
    + f'<path d="M 165 110 A 25 25 0 1 1 190 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(180, 102, "I = 1.67 A", size=12, fill=ACCENT)
)

# --- Basic Circuit Analysis: Series-Parallel Circuit Analysis ---
SVG_SP_EASY = _wrap(
    480, 210,
    "Series-parallel circuit: 60V source, R3=6 ohm in series with R1=6 ohm parallel R2=12 ohm",
    _dc_source_v(75, 45, 175, "60 V", plus_top=True)
    + _resistor_h(75, 45, 240, "R3 = 6 Ω")
    + f'<line x1="240" y1="45" x2="360" y2="45" stroke="{STROKE}" stroke-width="2"/>'
    + _resistor_v(240, 45, 175, "R1 = 6 Ω", label_dx=-14, anchor="end")
    + _resistor_v(360, 45, 175, "R2 = 12 Ω", label_dx=14, anchor="start")
    + f'<line x1="75" y1="175" x2="360" y2="175" stroke="{STROKE}" stroke-width="2"/>'
    + _node(240, 45) + _node(240, 175)
    + f'<line x1="100" y1="28" x2="145" y2="28" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(122, 20, "I = 6 A", size=11, fill=ACCENT)
    + _text(215, 76, "I1 = 4 A", size=11, fill=ACCENT, anchor="end")
)

SVG_SP_MEDIUM = _wrap(
    520, 190,
    "Source transformation and current divider: 10A parallel 4 ohm and 6 ohm equivalent to 40V series 4 ohm",
    _current_source_v(65, 40, 155, "10 A", up=True)
    + f'<line x1="65" y1="40" x2="215" y2="40" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="65" y1="155" x2="215" y2="155" stroke="{STROKE}" stroke-width="2"/>'
    + _resistor_v(140, 40, 155, "4 Ω", label_dx=12)
    + _resistor_v(215, 40, 155, "6 Ω", label_dx=12)
    + _node(140, 40) + _node(140, 155)
    + _text(275, 102, "⇔", size=22, fill=ACCENT)
    + _dc_source_v(345, 40, 155, "40 V", plus_top=True)
    + _resistor_h(345, 40, 475, "4 Ω (series)")
    + f'<line x1="475" y1="40" x2="475" y2="155" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="345" y1="155" x2="475" y2="155" stroke="{STROKE}" stroke-width="2"/>'
    + _resistor_v(475, 40, 155, "6 Ω", label_dx=12)
)

SVG_SP_HARD = _wrap(
    440, 210,
    "Wheatstone bridge circuit with arms R1, R2, R3, R4 and center detector",
    f'<line x1="70" y1="105" x2="120" y2="105" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="120" y1="105" x2="220" y2="35" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="220" y1="35" x2="320" y2="105" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="120" y1="105" x2="220" y2="175" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="220" y1="175" x2="320" y2="105" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="320" y1="105" x2="370" y2="105" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="220" y1="35" x2="220" y2="175" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="4 3"/>'
    + '<circle cx="220" cy="105" r="14" fill="#fffbeb" stroke="#d97706" stroke-width="2"/>'
    + _text(220, 109, "G", size=12, fill=HIGHLIGHT)
    + _text(155, 62, "R1", size=12)
    + _text(285, 62, "R2", size=12)
    + _text(155, 156, "R3", size=12)
    + _text(285, 156, "R4", size=12)
    + _text(220, 200, "Balanced when R1·R4 = R2·R3 (Ig = 0 A)", size=11, fill=ACCENT)
    + _node(120, 105) + _node(220, 35) + _node(320, 105) + _node(220, 175)
)

# --- Basic Circuit Analysis: Mesh & Nodal Analysis ---
SVG_MN_EASY = _wrap(
    460, 200,
    "Two-mesh circuit: 10V source, R1=4 ohm, shared 2 ohm branch, and R2=6 ohm",
    _dc_source_v(75, 45, 165, "10 V", plus_top=True)
    + _resistor_h(75, 45, 230, "R1 = 4 Ω")
    + _resistor_v(230, 45, 165, "2 Ω", label_dx=12)
    + _resistor_h(230, 45, 385, "R2 = 6 Ω")
    + f'<line x1="385" y1="45" x2="385" y2="165" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="75" y1="165" x2="385" y2="165" stroke="{STROKE}" stroke-width="2"/>'
    + _node(230, 45) + _node(230, 165)
    + f'<path d="M 135 110 A 22 22 0 1 1 158 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(150, 105, "I1", size=12, fill=ACCENT)
    + f'<path d="M 295 110 A 22 22 0 1 1 318 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
    + _text(310, 105, "I2", size=12, fill=ACCENT)
)

SVG_MN_MEDIUM = _wrap(
    470, 210,
    "Two-node nodal circuit: 5A entering V1, 2 ohm to ground, 4 ohm between V1 and V2",
    _current_source_v(75, 55, 165, "5 A", up=True)
    + f'<line x1="75" y1="55" x2="375" y2="55" stroke="{STROKE}" stroke-width="2"/>'
    + _resistor_v(175, 55, 165, "2 Ω (0.5 S)", label_dx=12)
    + _resistor_h(175, 55, 330, "4 Ω (0.25 S)")
    + f'<line x1="75" y1="165" x2="375" y2="165" stroke="{STROKE}" stroke-width="2"/>'
    + _node(175, 55, r=5, fill=ACCENT) + _text(175, 38, "V1", size=13, fill=ACCENT)
    + _node(330, 55, r=5, fill=BLUE) + _text(330, 38, "V2", size=13, fill=BLUE)
    + _ground(175, 165) + _text(200, 185, "GND (0 V)", size=11)
)

SVG_MN_HARD = _wrap(
    480, 210,
    "Supernode formed by 10V voltage source between non-reference nodes V1 and V2",
    f'<rect x="135" y="25" width="210" height="65" rx="14" fill="#fef3c7" fill-opacity="0.55" stroke="{HIGHLIGHT}" stroke-width="2" stroke-dasharray="6 4"/>'
    + _text(240, 18, "Supernode Boundary (V1 − V2 = 10 V)", size=11, fill=HIGHLIGHT)
    + f'<line x1="80" y1="58" x2="175" y2="58" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="175" y1="58" x2="215" y2="58" stroke="{STROKE}" stroke-width="2"/>'
    + '<circle cx="240" cy="58" r="18" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>'
    + _text(229, 62, "+", size=13, fill=RED) + _text(251, 62, "−", size=13)
    + _text(240, 86, "10 V", size=11)
    + f'<line x1="258" y1="58" x2="400" y2="58" stroke="{STROKE}" stroke-width="2"/>'
    + _resistor_v(175, 58, 170, "R1", label_dx=-14, anchor="end")
    + _resistor_v(305, 58, 170, "R2", label_dx=14)
    + f'<line x1="80" y1="170" x2="400" y2="170" stroke="{STROKE}" stroke-width="2"/>'
    + _node(175, 58, r=5, fill=ACCENT) + _text(165, 44, "V1", size=12, fill=ACCENT)
    + _node(305, 58, r=5, fill=ACCENT) + _text(315, 44, "V2", size=12, fill=ACCENT)
    + _ground(240, 170)
)

# --- Digital Electronics: Number Systems & Codes ---
SVG_NUM_MEDIUM = _wrap(
    470, 170,
    "Binary to Gray Code XOR converter diagram: G3=B3, G2=B3^B2, G1=B2^B1, G0=B1^B0",
    _text(235, 22, "Binary (B3 B2 B1 B0) → Gray Code (G3 G2 G1 G0)", size=12, fill=ACCENT)
    + _text(55, 55, "B3", size=12) + f'<line x1="75" y1="51" x2="365" y2="51" stroke="{STROKE}" stroke-width="2"/>' + _text(388, 55, "G3 = B3", size=12, anchor="start")
    + _text(55, 90, "B2", size=12) + f'<line x1="75" y1="86" x2="210" y2="86" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="150" y1="51" x2="150" y2="75" stroke="{STROKE}" stroke-width="2"/>' + _node(150, 51, 3)
    + f'<line x1="150" y1="75" x2="210" y2="75" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_or(210, 64, w=44, h=32, xor=True) + f'<line x1="254" y1="80" x2="365" y2="80" stroke="{STROKE}" stroke-width="2"/>'
    + _text(388, 84, "G2 = B3 ⊕ B2", size=12, anchor="start")
    + _text(55, 130, "B1", size=12) + f'<line x1="75" y1="126" x2="210" y2="126" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="150" y1="86" x2="150" y2="115" stroke="{STROKE}" stroke-width="2"/>' + _node(150, 86, 3)
    + f'<line x1="150" y1="115" x2="210" y2="115" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_or(210, 104, w=44, h=32, xor=True) + f'<line x1="254" y1="120" x2="365" y2="120" stroke="{STROKE}" stroke-width="2"/>'
    + _text(388, 124, "G1 = B2 ⊕ B1", size=12, anchor="start")
)

SVG_NUM_HARD = _wrap(
    500, 145,
    "Hamming(7,4) codeword bit positions D7 D6 D5 P4 D3 P2 P1 = 1 0 1 0 1 0 1",
    _text(250, 22, "Hamming (7,4) 7-Bit Word Layout (Parity at 2^k)", size=12, fill=ACCENT)
    + "".join([
        f'<rect x="{40 + idx*60}" y="42" width="56" height="44" rx="6" fill="{"#fef3c7" if is_p else "#f8fafc"}" stroke="{HIGHLIGHT if is_p else STROKE}" stroke-width="2"/>'
        + _text(68 + idx*60, 60, lbl, size=11, fill=HIGHLIGHT if is_p else STROKE)
        + _text(68 + idx*60, 78, val, size=13, fill=ACCENT)
        + _text(68 + idx*60, 104, f"pos {pos}", size=10, weight="normal", fill="#64748b")
        for idx, (lbl, val, pos, is_p) in enumerate([
            ("D7", "1", 7, False), ("D6", "0", 6, False), ("D5", "1", 5, False),
            ("P4", "0", 4, True), ("D3", "1", 3, False), ("P2", "0", 2, True), ("P1", "1", 1, True)
        ])
    ])
    + _text(250, 130, "P1 checks (1,3,5,7) • P2 checks (2,3,6,7) • P4 checks (4,5,6,7)", size=11, fill=STROKE)
)

# --- Digital Electronics: Boolean Algebra & K-Maps ---
SVG_BOOL_EASY = _wrap(
    380, 210,
    "3-variable K-Map for F(A,B,C) = sum m(1,3,5,7) simplifying to F = C",
    _text(190, 20, "3-Var K-Map: F(A, B, C) = Σm(1, 3, 5, 7) = C", size=12, fill=ACCENT)
    + f'<line x1="95" y1="45" x2="65" y2="75" stroke="{STROKE}" stroke-width="1.5"/>'
    + _text(64, 58, "A", size=11) + _text(88, 70, "BC", size=11)
    + "".join(_text(125 + i*55, 58, code, size=11) for i, code in enumerate(["00", "01", "11", "10"]))
    + _text(72, 102, "0", size=11) + _text(72, 147, "1", size=11)
    + f'<rect x="95" y="75" width="220" height="90" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="95" y1="120" x2="315" y2="120" stroke="{STROKE}" stroke-width="1.5"/>'
    + "".join(f'<line x1="{150 + i*55}" y1="75" x2="{150 + i*55}" y2="165" stroke="{STROKE}" stroke-width="1.5"/>' for i in range(3))
    + f'<rect x="155" y="80" width="100" height="80" rx="10" fill="#d1fae5" fill-opacity="0.55" stroke="{ACCENT}" stroke-width="2.2"/>'
    + "".join(
        _text(122 + c*55, 103 + r*45, val, size=14, fill=ACCENT if val == "1" else "#94a3b8")
        for r, row_vals in enumerate([["0", "1", "1", "0"], ["0", "1", "1", "0"]])
        for c, val in enumerate(row_vals)
    )
    + _text(190, 190, "Quad (m1, m3, m5, m7) -> C stays 1 -> F = C", size=11, fill=ACCENT)
)

SVG_BOOL_MEDIUM = _wrap(
    400, 265,
    "4-variable K-Map for F(A,B,C,D) = sum m(0,2,5,7,8,10,13,15) = B'D' + BD",
    _text(200, 20, "4-Var K-Map: Σm(0,2,5,7,8,10,13,15) = B'D' + BD", size=12, fill=ACCENT)
    + _text(70, 58, "AB \\ CD", size=10)
    + "".join(_text(135 + i*52, 58, code, size=11) for i, code in enumerate(["00", "01", "11", "10"]))
    + "".join(_text(85, 92 + r*40, code, size=11) for r, code in enumerate(["00", "01", "11", "10"]))
    + f'<rect x="108" y="68" width="208" height="160" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + "".join(f'<line x1="108" y1="{108 + i*40}" x2="316" y2="{108 + i*40}" stroke="{STROKE}" stroke-width="1.2"/>' for i in range(3))
    + "".join(f'<line x1="{160 + i*52}" y1="68" x2="{160 + i*52}" y2="228" stroke="{STROKE}" stroke-width="1.2"/>' for i in range(3))
    + f'<rect x="164" y="112" width="96" height="72" rx="8" fill="#fef3c7" fill-opacity="0.7" stroke="{HIGHLIGHT}" stroke-width="2"/>'
    + "".join(
        _text(134 + c*52, 93 + r*40, v, size=13, fill=ACCENT if v == "1" else "#cbd5e1")
        for r, row in enumerate([
            ["1", "0", "0", "1"],
            ["0", "1", "1", "0"],
            ["0", "1", "1", "0"],
            ["1", "0", "0", "1"]
        ])
        for c, v in enumerate(row)
    )
    + _text(200, 250, "Corners Quad (m0,m2,m8,m10)=B'D'  |  Center Quad (m5,m7,m13,m15)=BD", size=10, fill=STROKE)
)

SVG_BOOL_HARD = _wrap(
    440, 175,
    "Static-1 Hazard Elimination using Consensus Term BC for F(A,B,C) = AB + A'C + BC",
    _text(220, 20, "Static-1 Hazard Elimination: F = AB + A'C + BC", size=12, fill=ACCENT)
    + _text(40, 55, "A", size=12) + _text(40, 90, "B", size=12) + _text(40, 130, "C", size=12)
    + f'<line x1="55" y1="51" x2="160" y2="51" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="55" y1="86" x2="160" y2="86" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="55" y1="126" x2="160" y2="126" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(160, 42, label="AB") + _gate_and(160, 82, label="A'C")
    + f'<rect x="155" y="118" width="54" height="40" rx="6" fill="#fef3c7" fill-opacity="0.6" stroke="{HIGHLIGHT}" stroke-width="1.5" stroke-dasharray="4 3"/>'
    + _gate_and(160, 121, label="+BC")
    + f'<line x1="204" y1="59" x2="290" y2="86" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="204" y1="99" x2="290" y2="99" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="204" y1="138" x2="290" y2="112" stroke="{HIGHLIGHT}" stroke-width="2" stroke-dasharray="4 2"/>'
    + _gate_or(290, 80, label="F")
    + f'<line x1="338" y1="97" x2="385" y2="97" stroke="{STROKE}" stroke-width="2"/>'
    + _text(400, 101, "F (Glitch-Free)", size=11, anchor="start", fill=ACCENT)
)

# --- Digital Electronics: Logic Gates & Universal Realization ---
SVG_GATE_EASY = _wrap(
    460, 175,
    "OR gate realized using 3 NAND gates",
    _text(230, 20, "OR Gate Using 3 NAND Gates: Y = ((A')·(B'))' = A + B", size=12, fill=ACCENT)
    + _text(40, 62, "A", size=12) + f'<line x1="55" y1="58" x2="95" y2="58" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="48" x2="80" y2="68" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="48" x2="105" y2="48" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="68" x2="105" y2="68" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(105, 41, nand=True, label="1")
    + _text(40, 122, "B", size=12) + f'<line x1="55" y1="118" x2="95" y2="118" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="108" x2="80" y2="128" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="108" x2="105" y2="108" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="80" y1="128" x2="105" y2="128" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(105, 101, nand=True, label="2")
    + f'<line x1="153" y1="58" x2="230" y2="78" stroke="{STROKE}" stroke-width="2"/>' + _text(192, 58, "A'", size=11)
    + f'<line x1="153" y1="118" x2="230" y2="98" stroke="{STROKE}" stroke-width="2"/>' + _text(192, 122, "B'", size=11)
    + _gate_and(230, 71, nand=True, label="3")
    + f'<line x1="278" y1="88" x2="345" y2="88" stroke="{STROKE}" stroke-width="2"/>'
    + _text(360, 92, "Y = A + B", size=12, anchor="start", fill=ACCENT)
)

SVG_GATE_MEDIUM = _wrap(
    490, 185,
    "XOR gate realized using minimum 4 two-input NAND gates",
    _text(245, 20, "Minimum 4-NAND Realization of XOR: Y = A ⊕ B", size=12, fill=ACCENT)
    + _text(35, 65, "A", size=12) + _text(35, 130, "B", size=12)
    + f'<line x1="50" y1="61" x2="175" y2="61" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="50" y1="126" x2="175" y2="126" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="85" y1="61" x2="85" y2="85" stroke="{STROKE}" stroke-width="2"/>' + _node(85, 61, 3)
    + f'<line x1="85" y1="126" x2="85" y2="103" stroke="{STROKE}" stroke-width="2"/>' + _node(85, 126, 3)
    + f'<line x1="85" y1="85" x2="105" y2="85" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="85" y1="103" x2="105" y2="103" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(105, 77, nand=True, label="N1")
    + f'<line x1="153" y1="94" x2="165" y2="94" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="165" y1="75" x2="165" y2="112" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="165" y1="75" x2="185" y2="75" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="165" y1="112" x2="185" y2="112" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="175" y1="61" x2="185" y2="61" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="175" y1="126" x2="185" y2="126" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(185, 51, nand=True, label="N2") + _gate_and(185, 102, nand=True, label="N3")
    + f'<line x1="233" y1="68" x2="295" y2="85" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="233" y1="119" x2="295" y2="101" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_and(295, 76, nand=True, label="N4")
    + f'<line x1="343" y1="93" x2="405" y2="93" stroke="{STROKE}" stroke-width="2"/>'
    + _text(415, 97, "A ⊕ B", size=12, anchor="start", fill=ACCENT)
)

SVG_GATE_HARD = _wrap(
    460, 150,
    "3-input odd-parity XOR cascade: A XOR B XOR C",
    _text(230, 20, "Multi-Input Parity Chain (Odd N: N-XOR ≡ N-XNOR)", size=12, fill=ACCENT)
    + _text(45, 58, "A", size=12) + _text(45, 84, "B", size=12) + _text(45, 115, "C", size=12)
    + f'<line x1="65" y1="54" x2="120" y2="54" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="65" y1="80" x2="120" y2="80" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_or(120, 50, xor=True, label="XOR")
    + f'<line x1="168" y1="67" x2="235" y2="82" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="65" y1="111" x2="235" y2="101" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_or(235, 75, xor=True, label="XOR")
    + f'<line x1="283" y1="92" x2="340" y2="92" stroke="{STROKE}" stroke-width="2"/>'
    + _text(350, 96, "Y = A ⊕ B ⊕ C", size=12, anchor="start", fill=ACCENT)
)

# --- Digital Electronics: Combinational Logic Circuits ---
SVG_COMB_EASY = _wrap(
    490, 185,
    "1-Bit Full Adder built from 2 Half Adders and 1 OR gate",
    _text(245, 20, "1-Bit Full Adder = 2 Half Adders + 1 OR Gate", size=12, fill=ACCENT)
    + _text(35, 58, "A", size=12) + _text(35, 84, "B", size=12) + _text(35, 136, "Cin", size=12)
    + f'<line x1="52" y1="54" x2="95" y2="54" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="52" y1="80" x2="95" y2="80" stroke="{STROKE}" stroke-width="2"/>'
    + f'<rect x="95" y="42" width="76" height="50" rx="6" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + _text(133, 71, "HA 1", size=12)
    + f'<line x1="171" y1="56" x2="225" y2="56" stroke="{STROKE}" stroke-width="2"/>' + _text(198, 48, "S1", size=10, fill=ACCENT)
    + f'<line x1="171" y1="78" x2="345" y2="132" stroke="{STROKE}" stroke-width="2"/>' + _text(245, 118, "C1", size=10)
    + f'<line x1="52" y1="132" x2="205" y2="132" stroke="{STROKE}" stroke-width="2"/>'
    + f'<line x1="205" y1="132" x2="225" y2="78" stroke="{STROKE}" stroke-width="2"/>'
    + f'<rect x="225" y="42" width="76" height="50" rx="6" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + _text(263, 71, "HA 2", size=12)
    + f'<line x1="301" y1="56" x2="415" y2="56" stroke="{STROKE}" stroke-width="2"/>' + _text(425, 60, "Sum (S)", size=12, anchor="start", fill=ACCENT)
    + f'<line x1="301" y1="78" x2="345" y2="112" stroke="{STROKE}" stroke-width="2"/>'
    + _gate_or(345, 105, label="OR")
    + f'<line x1="393" y1="122" x2="415" y2="122" stroke="{STROKE}" stroke-width="2"/>' + _text(425, 126, "Cout", size=12, anchor="start", fill=ACCENT)
)

SVG_COMB_MEDIUM = _wrap(
    450, 215,
    "4:1 Multiplexer implementing F(A,B,C) = sum m(1,3,5,6) with select lines A, B",
    _text(225, 20, "4:1 MUX Realizing F(A, B, C) = Σm(1, 3, 5, 6)", size=12, fill=ACCENT)
    + f'<polygon points="180,45 270,65 270,155 180,175" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + _text(225, 114, "4:1 MUX", size=13, fill=ACCENT)
    + f'<line x1="120" y1="65" x2="180" y2="65" stroke="{STROKE}" stroke-width="2"/>' + _text(112, 69, "I0 = C", size=11, anchor="end")
    + f'<line x1="120" y1="95" x2="180" y2="95" stroke="{STROKE}" stroke-width="2"/>' + _text(112, 99, "I1 = C", size=11, anchor="end")
    + f'<line x1="120" y1="125" x2="180" y2="125" stroke="{STROKE}" stroke-width="2"/>' + _text(112, 129, "I2 = C", size=11, anchor="end")
    + f'<line x1="120" y1="155" x2="180" y2="155" stroke="{STROKE}" stroke-width="2"/>' + _text(112, 159, "I3 = C'", size=11, anchor="end")
    + f'<line x1="270" y1="110" x2="345" y2="110" stroke="{STROKE}" stroke-width="2"/>' + _text(355, 114, "F(A,B,C)", size=12, anchor="start", fill=ACCENT)
    + f'<line x1="210" y1="168" x2="210" y2="195" stroke="{STROKE}" stroke-width="2"/>' + _text(210, 208, "S1 = A", size=11)
    + f'<line x1="245" y1="160" x2="245" y2="195" stroke="{STROKE}" stroke-width="2"/>' + _text(255, 208, "S0 = B", size=11)
)

SVG_COMB_HARD = _wrap(
    490, 170,
    "4-bit Carry Look-Ahead Adder Gi and Pi carry generation block",
    _text(245, 20, "Carry Look-Ahead Adder (CLA): Constant O(1) Carry Delay", size=12, fill=ACCENT)
    + f'<rect x="75" y="48" width="120" height="72" rx="8" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
    + _text(135, 78, "G_i = A_i · B_i", size=11) + _text(135, 98, "P_i = A_i ⊕ B_i", size=11)
    + f'<line x1="35" y1="70" x2="75" y2="70" stroke="{STROKE}" stroke-width="2"/>' + _text(28, 74, "A_i", size=11, anchor="end")
    + f'<line x1="35" y1="98" x2="75" y2="98" stroke="{STROKE}" stroke-width="2"/>' + _text(28, 102, "B_i", size=11, anchor="end")
    + f'<line x1="195" y1="72" x2="255" y2="72" stroke="{STROKE}" stroke-width="2"/>' + _text(225, 65, "G_i", size=11, fill=ACCENT)
    + f'<line x1="195" y1="98" x2="255" y2="98" stroke="{STROKE}" stroke-width="2"/>' + _text(225, 114, "P_i", size=11, fill=ACCENT)
    + f'<rect x="255" y="45" width="150" height="82" rx="8" fill="#f0fdfa" stroke="{ACCENT}" stroke-width="2"/>'
    + _text(330, 78, "Look-Ahead Carry", size=12, fill=ACCENT)
    + _text(330, 98, "C_{i+1} = G_i + P_i·C_i", size=11, fill=STROKE)
    + f'<line x1="405" y1="86" x2="445" y2="86" stroke="{STROKE}" stroke-width="2"/>' + _text(452, 90, "C1..C4", size=11, anchor="start", fill=ACCENT)
    + _text(330, 150, "All carries computed simultaneously in 2-level SOP delay", size=11, fill="#475569")
)

NOTE_DIAGRAMS = {
    ("Ohm's & Kirchhoff's Laws", "easy"): SVG_OHM_EASY,
    ("Ohm's & Kirchhoff's Laws", "medium"): SVG_OHM_MEDIUM,
    ("Ohm's & Kirchhoff's Laws", "hard"): SVG_OHM_HARD,
    ("Series-Parallel Circuit Analysis", "easy"): SVG_SP_EASY,
    ("Series-Parallel Circuit Analysis", "medium"): SVG_SP_MEDIUM,
    ("Series-Parallel Circuit Analysis", "hard"): SVG_SP_HARD,
    ("Mesh & Nodal Analysis", "easy"): SVG_MN_EASY,
    ("Mesh & Nodal Analysis", "medium"): SVG_MN_MEDIUM,
    ("Mesh & Nodal Analysis", "hard"): SVG_MN_HARD,
    ("Number Systems & Codes", "medium"): SVG_NUM_MEDIUM,
    ("Number Systems & Codes", "hard"): SVG_NUM_HARD,
    ("Boolean Algebra & Logic Simplification", "easy"): SVG_BOOL_EASY,
    ("Boolean Algebra & Logic Simplification", "medium"): SVG_BOOL_MEDIUM,
    ("Boolean Algebra & Logic Simplification", "hard"): SVG_BOOL_HARD,
    ("Logic Gates & Universal Realization", "easy"): SVG_GATE_EASY,
    ("Logic Gates & Universal Realization", "medium"): SVG_GATE_MEDIUM,
    ("Logic Gates & Universal Realization", "hard"): SVG_GATE_HARD,
    ("Combinational Logic Circuits", "easy"): SVG_COMB_EASY,
    ("Combinational Logic Circuits", "medium"): SVG_COMB_MEDIUM,
    ("Combinational Logic Circuits", "hard"): SVG_COMB_HARD,
}


# =============================================================================
# 2. QUESTION-SPECIFIC GROUNDED DIAGRAMS (Matching Exact Question Prompts)
# =============================================================================

def _svg_q_10ohm_2a() -> str:
    return _wrap(
        380, 130, "10 ohm resistor with 2A DC current",
        f'<line x1="65" y1="65" x2="125" y2="65" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(95, 50, "I = 2 A", size=12, fill=ACCENT)
        + _resistor_h(125, 65, 295, "R = 10 Ω")
        + _node(65, 65) + _node(295, 65)
    )


def _svg_q_12v_6ohm() -> str:
    return _wrap(
        400, 175, "12V DC source across 6 ohm resistor",
        _dc_source_v(100, 40, 140, "12 V", plus_top=True)
        + f'<line x1="100" y1="40" x2="275" y2="40" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(275, 40, 140, "R = 6 Ω", label_dx=14)
        + f'<line x1="100" y1="140" x2="275" y2="140" stroke="{STROKE}" stroke-width="2"/>'
        + _node(100, 40) + _node(275, 40)
    )


def _svg_q_kcl_5branches() -> str:
    return _wrap(
        440, 210, "Circuit junction with entering I1=4A, I2=6A, I3=2A and leaving I4=7A, I5",
        _node(220, 105, r=6, fill=ACCENT) + _text(220, 88, "Node", size=11, fill=ACCENT)
        + f'<line x1="60" y1="55" x2="214" y2="102" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(110, 58, "I1 = 4 A", size=11, fill=ACCENT)
        + f'<line x1="50" y1="105" x2="212" y2="105" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(110, 100, "I2 = 6 A", size=11, fill=ACCENT)
        + f'<line x1="60" y1="160" x2="214" y2="108" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(110, 165, "I3 = 2 A", size=11, fill=ACCENT)
        + f'<line x1="226" y1="102" x2="380" y2="62" stroke="{RED}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(325, 62, "I4 = 7 A", size=11, fill=RED)
        + f'<line x1="226" y1="108" x2="380" y2="152" stroke="{HIGHLIGHT}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(325, 158, "I5 = ?", size=12, fill=HIGHLIGHT)
    )


def _svg_q_kcl_4branches() -> str:
    return _wrap(
        420, 185, "Junction node with entering I1=3A, I2=5A and leaving I3=4A, I4",
        _node(210, 95, r=6, fill=ACCENT)
        + f'<line x1="65" y1="50" x2="204" y2="92" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(115, 52, "I1 = 3 A", size=11, fill=ACCENT)
        + f'<line x1="65" y1="140" x2="204" y2="98" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(115, 146, "I2 = 5 A", size=11, fill=ACCENT)
        + f'<line x1="216" y1="92" x2="355" y2="50" stroke="{RED}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(305, 52, "I3 = 4 A", size=11, fill=RED)
        + f'<line x1="216" y1="98" x2="355" y2="140" stroke="{HIGHLIGHT}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(305, 146, "I4 = ?", size=12, fill=HIGHLIGHT)
    )


def _svg_q_24v_3res() -> str:
    return _wrap(
        470, 200, "24V DC source in series with R1=2 ohm, R2=4 ohm, R3=6 ohm",
        _dc_source_v(80, 45, 165, "24 V", plus_top=True)
        + _resistor_h(80, 45, 220, "R1 = 2 Ω")
        + _resistor_h(220, 45, 375, "R2 = 4 Ω (V_R2 = ?)")
        + _resistor_v(375, 45, 165, "R3 = 6 Ω", label_dx=12)
        + f'<line x1="80" y1="165" x2="375" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(80, 45) + _node(375, 45) + _node(375, 165)
    )


def _svg_q_opposing_50_20_diode() -> str:
    return _wrap(
        480, 200, "50V DC source opposing 20V DC source with 6 ohm resistor and 0.7V diode",
        _dc_source_v(80, 45, 165, "50 V", plus_top=True)
        + _resistor_h(80, 45, 240, "6 Ω")
        + f'<line x1="240" y1="45" x2="310" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + f'<polygon points="310,33 310,57 332,45" fill="#fffbeb" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="332" y1="33" x2="332" y2="57" stroke="{STROKE}" stroke-width="2"/>'
        + _text(321, 24, "Si Diode (0.7 V)", size=11, fill=HIGHLIGHT)
        + f'<line x1="332" y1="45" x2="395" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _dc_source_v(395, 45, 165, "20 V", plus_top=True, label_dx=22, anchor="start")
        + f'<line x1="80" y1="165" x2="395" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + f'<path d="M 215 110 A 22 22 0 1 1 238 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(230, 102, "I = ?", size=12, fill=ACCENT)
    )


def _svg_q_dep_20v_2ohm_3i() -> str:
    return _wrap(
        460, 195, "20V DC source, 2 ohm resistor, and dependent source 3i opposing flow",
        _dc_source_v(85, 45, 160, "20 V", plus_top=True)
        + _resistor_h(85, 45, 300, "2 Ω")
        + _dep_source_v(300, 45, 160, "3·i (opposing)", plus_top=True)
        + f'<line x1="85" y1="160" x2="300" y2="160" stroke="{STROKE}" stroke-width="2"/>'
        + f'<path d="M 165 108 A 22 22 0 1 1 190 122" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(180, 100, "i = ?", size=12, fill=ACCENT)
    )


def _svg_q_thevenin(v_oc: str, r_th: str) -> str:
    return _wrap(
        450, 195, f"Thevenin equivalent {v_oc} in series with {r_th} connected to RL",
        _dc_source_v(85, 45, 160, v_oc, plus_top=True)
        + _resistor_h(85, 45, 290, r_th)
        + _resistor_v(290, 45, 160, "R_L = ?", label_dx=14)
        + f'<line x1="85" y1="160" x2="290" y2="160" stroke="{STROKE}" stroke-width="2"/>'
        + _node(245, 45, 4, ACCENT) + _node(245, 160, 4, ACCENT)
    )


def _svg_q_series_4_6_10() -> str:
    return _wrap(
        460, 115, "Series resistors 4 ohm, 6 ohm, and 10 ohm",
        _resistor_h(40, 60, 170, "4 Ω")
        + _resistor_h(170, 60, 300, "6 Ω")
        + _resistor_h(300, 60, 430, "10 Ω")
        + _node(40, 60) + _node(430, 60)
    )


def _svg_q_parallel_20_30() -> str:
    return _wrap(
        390, 180, "Parallel resistors 20 ohm and 30 ohm",
        f'<line x1="65" y1="90" x2="125" y2="90" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="125" y1="45" x2="125" y2="135" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(125, 45, 275, "20 Ω")
        + _resistor_h(125, 135, 275, "30 Ω", label_dy=22)
        + f'<line x1="275" y1="45" x2="275" y2="135" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="275" y1="90" x2="335" y2="90" stroke="{STROKE}" stroke-width="2"/>'
        + _node(125, 90) + _node(275, 90)
    )


def _svg_q_vdr() -> str:
    return _wrap(
        410, 195, "Series voltage divider R1 and R2 across V_total",
        _dc_source_v(90, 40, 165, "V_total", plus_top=True)
        + f'<line x1="90" y1="40" x2="245" y2="40" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(245, 40, 102, "R1", label_dx=14)
        + _resistor_v(245, 102, 165, "R2", label_dx=14)
        + f'<line x1="90" y1="165" x2="245" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(245, 102)
    )


def _svg_q_cdr() -> str:
    return _wrap(
        400, 180, "Current divider with total current I into parallel R1 and R2",
        f'<line x1="55" y1="90" x2="125" y2="90" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(88, 76, "I", size=12, fill=ACCENT)
        + f'<line x1="125" y1="45" x2="125" y2="135" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(125, 45, 285, "R1 (I1 →)")
        + _resistor_h(125, 135, 285, "R2 (I2 →)", label_dy=22)
        + f'<line x1="285" y1="45" x2="285" y2="135" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="285" y1="90" x2="345" y2="90" stroke="{STROKE}" stroke-width="2"/>'
        + _node(125, 90) + _node(285, 90)
    )


def _svg_q_series_parallel_custom(r_ser: str, r_p1: str, r_p2: str) -> str:
    return _wrap(
        470, 175, f"{r_ser} resistor in series with parallel {r_p1} and {r_p2}",
        _resistor_h(45, 88, 175, r_ser)
        + f'<line x1="175" y1="42" x2="175" y2="134" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(175, 42, 345, r_p1)
        + _resistor_h(175, 134, 345, r_p2, label_dy=22)
        + f'<line x1="345" y1="42" x2="345" y2="134" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="345" y1="88" x2="415" y2="88" stroke="{STROKE}" stroke-width="2"/>'
        + _node(45, 88) + _node(175, 88) + _node(345, 88) + _node(415, 88)
    )


def _svg_q_3parallel_40v() -> str:
    return _wrap(
        470, 200, "40V source across parallel 10 ohm, 20 ohm, and 20 ohm resistors",
        _dc_source_v(75, 40, 165, "40 V", plus_top=True)
        + f'<line x1="75" y1="40" x2="385" y2="40" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(180, 40, 165, "10 Ω", label_dx=12)
        + _resistor_v(285, 40, 165, "20 Ω", label_dx=12)
        + _resistor_v(385, 40, 165, "20 Ω", label_dx=12)
        + f'<line x1="75" y1="165" x2="385" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(180, 40) + _node(285, 40) + _node(180, 165) + _node(285, 165)
    )


def _svg_q_infinite_ladder() -> str:
    return _wrap(
        490, 185, "Infinite ladder network with 1 ohm series and 2 ohm shunt repeating stages",
        _resistor_h(55, 45, 170, "1 Ω")
        + _resistor_v(170, 45, 150, "2 Ω", label_dx=10)
        + _resistor_h(170, 45, 285, "1 Ω")
        + _resistor_v(285, 45, 150, "2 Ω", label_dx=10)
        + _resistor_h(285, 45, 395, "1 Ω")
        + f'<line x1="55" y1="150" x2="395" y2="150" stroke="{STROKE}" stroke-width="2"/>'
        + _text(425, 100, "⋯ → ∞", size=18, fill=ACCENT)
        + _node(55, 45, 4, ACCENT) + _node(55, 150, 4, ACCENT) + _text(38, 100, "Rin →", size=12, fill=ACCENT)
    )


def _svg_q_delta_10_20_30() -> str:
    return _wrap(
        420, 200, "Delta network Rab=10 ohm, Rbc=20 ohm, Rca=30 ohm",
        f'<line x1="120" y1="155" x2="210" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="210" y1="45" x2="300" y2="155" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(120, 155, 300, "R_bc = 20 Ω", label_dy=22)
        + _node(210, 45, 5, ACCENT) + _text(210, 30, "Node a", size=12, fill=ACCENT)
        + _node(120, 155, 5) + _text(95, 165, "Node b", size=12)
        + _node(300, 155, 5) + _text(330, 165, "Node c", size=12)
        + _text(142, 95, "R_ab = 10 Ω", size=11, anchor="end")
        + _text(278, 95, "R_ca = 30 Ω", size=11, anchor="start")
    )


def _svg_q_voltmeter_loading() -> str:
    return _wrap(
        450, 205, "100V divider with two 100k ohm resistors and 100k ohm voltmeter across lower resistor",
        _dc_source_v(85, 40, 175, "100 V", plus_top=True)
        + f'<line x1="85" y1="40" x2="225" y2="40" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(225, 40, 108, "100 kΩ", label_dx=-12, anchor="end")
        + _resistor_v(225, 108, 175, "100 kΩ", label_dx=-12, anchor="end")
        + f'<line x1="85" y1="175" x2="335" y2="175" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="225" y1="108" x2="335" y2="108" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="335" y1="108" x2="335" y2="175" stroke="{ACCENT}" stroke-width="2"/>'
        + f'<circle cx="335" cy="142" r="18" fill="#f0fdfa" stroke="{ACCENT}" stroke-width="2"/>'
        + _text(335, 146, "V", size=13, fill=ACCENT)
        + _text(362, 145, "Rm = 100 kΩ", size=11, anchor="start", fill=ACCENT)
        + _node(225, 108) + _node(225, 175)
    )


def _svg_q_4parallel_100() -> str:
    return _wrap(
        470, 180, "Four 100 ohm resistors in parallel",
        f'<line x1="70" y1="38" x2="400" y2="38" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(120, 38, 145, "100 Ω", label_dx=10)
        + _resistor_v(205, 38, 145, "100 Ω", label_dx=10)
        + _resistor_v(290, 38, 145, "100 Ω", label_dx=10)
        + _resistor_v(375, 38, 145, "100 Ω", label_dx=10)
        + f'<line x1="70" y1="145" x2="400" y2="145" stroke="{STROKE}" stroke-width="2"/>'
    )


def _svg_q_nodal_379() -> str:
    return _wrap(
        470, 200, "Node V1 connected to 12V via 2 ohm, 4 ohm to GND, and 3A entering V1",
        _dc_source_v(75, 50, 165, "12 V", plus_top=True)
        + _resistor_h(75, 50, 235, "2 Ω")
        + _resistor_v(235, 50, 165, "4 Ω", label_dx=-12, anchor="end")
        + _current_source_v(355, 50, 165, "3 A", up=True, label_dx=22, anchor="start")
        + f'<line x1="235" y1="50" x2="355" y2="50" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="75" y1="165" x2="355" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(235, 50, 5, ACCENT) + _text(235, 33, "V1 = ?", size=13, fill=ACCENT)
        + _ground(235, 165)
    )


def _svg_q_twomesh_382() -> str:
    return _wrap(
        460, 200, "Two-mesh circuit: 20V source, 4 ohm in mesh 1, shared 6 ohm, 4 ohm in mesh 2",
        _dc_source_v(75, 45, 165, "20 V", plus_top=True)
        + _resistor_h(75, 45, 235, "4 Ω")
        + _resistor_v(235, 45, 165, "6 Ω", label_dx=12)
        + _resistor_h(235, 45, 390, "4 Ω")
        + f'<line x1="390" y1="45" x2="390" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="75" y1="165" x2="390" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(235, 45) + _node(235, 165)
        + f'<path d="M 135 110 A 22 22 0 1 1 158 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(150, 105, "I1 = ?", size=12, fill=ACCENT)
        + f'<path d="M 300 110 A 22 22 0 1 1 323 125" fill="none" stroke="{STROKE}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(315, 105, "I2", size=12)
    )


def _svg_q_supermesh_384() -> str:
    return _wrap(
        460, 200, "Meshes 1 and 2 sharing a 4A upward current source",
        f'<line x1="75" y1="45" x2="385" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="75" y1="45" x2="75" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="385" y1="45" x2="385" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="75" y1="165" x2="385" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _current_source_v(230, 45, 165, "4 A", up=True, label_dx=24, anchor="start")
        + _node(230, 45) + _node(230, 165)
        + f'<path d="M 135 110 A 22 22 0 1 1 158 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(150, 105, "I1", size=12, fill=ACCENT)
        + f'<path d="M 300 110 A 22 22 0 1 1 323 125" fill="none" stroke="{ACCENT}" stroke-width="2" marker-end="url(#ll-arrow)"/>'
        + _text(315, 105, "I2", size=12, fill=ACCENT)
    )


def _svg_q_shared_branch_536() -> str:
    return _wrap(
        440, 185, "Two adjacent meshes with clockwise I1=6A and I2=2A across shared branch",
        f'<rect x="85" y="40" width="135" height="110" fill="none" stroke="{STROKE}" stroke-width="2"/>'
        + f'<rect x="220" y="40" width="135" height="110" fill="none" stroke="{STROKE}" stroke-width="2"/>'
        + _text(152, 98, "I1 = 6 A (CW)", size=12, fill=ACCENT)
        + _text(287, 98, "I2 = 2 A (CW)", size=12, fill=BLUE)
        + f'<line x1="210" y1="75" x2="210" y2="120" stroke="{RED}" stroke-width="2" marker-end="url(#ll-arrow-dark)"/>'
        + _text(220, 26, "Shared Center Branch (Downward I = ?)", size=11, fill=RED)
    )


def _svg_q_nodal_537() -> str:
    return _wrap(
        470, 200, "Node V1 connected to 10V via 2 ohm, and to ground via parallel 2 ohm and 4 ohm",
        _dc_source_v(75, 50, 165, "10 V", plus_top=True)
        + _resistor_h(75, 50, 240, "2 Ω")
        + f'<line x1="240" y1="50" x2="360" y2="50" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(240, 50, 165, "2 Ω", label_dx=-12, anchor="end")
        + _resistor_v(360, 50, 165, "4 Ω", label_dx=12)
        + f'<line x1="75" y1="165" x2="360" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(240, 50, 5, ACCENT) + _text(240, 33, "V1 = ?", size=13, fill=ACCENT)
        + _ground(240, 165)
    )


def _svg_q_supernode_383() -> str:
    return _wrap(
        470, 200, "Supernode dependent source Vdep = 2Vx between Node 1 and Node 2 (+ at node 2)",
        f'<line x1="125" y1="55" x2="205" y2="55" stroke="{STROKE}" stroke-width="2"/>'
        + '<polygon points="225,55 245,38 265,55 245,72" fill="#fffbeb" stroke="#1e293b" stroke-width="2"/>'
        + _text(233, 59, "−", size=12) + _text(257, 59, "+", size=12, fill=RED)
        + _text(245, 28, "V_dep = 2·Vx", size=12, fill=HIGHLIGHT)
        + f'<line x1="265" y1="55" x2="345" y2="55" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(145, 55, 165, "5 Ω (Vx)", label_dx=-12, anchor="end")
        + f'<line x1="145" y1="165" x2="345" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(145, 55, 5, ACCENT) + _text(135, 42, "V1", size=12, fill=ACCENT)
        + _node(345, 55, 5, ACCENT) + _text(355, 42, "V2", size=12, fill=ACCENT)
        + _ground(245, 165)
    )


def _svg_q_and_1_0() -> str:
    return _wrap(
        340, 120, "2-input AND gate with A=1 and B=0",
        _text(55, 48, "A = 1", size=12, fill=ACCENT) + f'<line x1="80" y1="44" x2="140" y2="44" stroke="{STROKE}" stroke-width="2"/>'
        + _text(55, 78, "B = 0", size=12, fill=RED) + f'<line x1="80" y1="74" x2="140" y2="74" stroke="{STROKE}" stroke-width="2"/>'
        + _gate_and(140, 38, w=50, h=42, label="AND")
        + f'<line x1="190" y1="59" x2="255" y2="59" stroke="{STROKE}" stroke-width="2"/>'
        + _text(268, 63, "Y = ?", size=13, anchor="start", fill=HIGHLIGHT)
    )


def _svg_q_nand_inverter() -> str:
    return _wrap(
        350, 120, "2-input NAND gate with both inputs tied together to function as NOT inverter",
        _text(45, 63, "A", size=12) + f'<line x1="60" y1="59" x2="110" y2="59" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="110" y1="45" x2="110" y2="73" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="110" y1="45" x2="145" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="110" y1="73" x2="145" y2="73" stroke="{STROKE}" stroke-width="2"/>'
        + _gate_and(145, 38, w=50, h=42, nand=True, label="NAND")
        + f'<line x1="203" y1="59" x2="265" y2="59" stroke="{STROKE}" stroke-width="2"/>'
        + _text(275, 63, "Y = ?", size=13, anchor="start", fill=ACCENT)
    )


def _svg_q_half_adder() -> str:
    return _wrap(
        360, 135, "Half Adder block with inputs A, B and outputs S, C",
        _text(50, 52, "A", size=12) + f'<line x1="65" y1="48" x2="125" y2="48" stroke="{STROKE}" stroke-width="2"/>'
        + _text(50, 88, "B", size=12) + f'<line x1="65" y1="84" x2="125" y2="84" stroke="{STROKE}" stroke-width="2"/>'
        + f'<rect x="125" y="34" width="110" height="68" rx="8" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
        + _text(180, 72, "Half Adder", size=12, fill=ACCENT)
        + f'<line x1="235" y1="50" x2="295" y2="50" stroke="{STROKE}" stroke-width="2"/>' + _text(302, 54, "Sum (S)", size=12, anchor="start")
        + f'<line x1="235" y1="84" x2="295" y2="84" stroke="{STROKE}" stroke-width="2"/>' + _text(302, 88, "Carry (C)", size=12, anchor="start")
    )


def _svg_q_8to1_mux() -> str:
    return _wrap(
        380, 185, "8-to-1 Multiplexer block with select lines",
        f'<polygon points="145,30 235,50 235,125 145,145" fill="#ffffff" stroke="{STROKE}" stroke-width="2"/>'
        + _text(190, 92, "8:1 MUX", size=12, fill=ACCENT)
        + f'<line x1="85" y1="52" x2="145" y2="52" stroke="{STROKE}" stroke-width="2"/>' + _text(78, 56, "I0", size=11, anchor="end")
        + f'<line x1="85" y1="88" x2="145" y2="88" stroke="{STROKE}" stroke-width="2"/>' + _text(78, 92, "⋮", size=14, anchor="end")
        + f'<line x1="85" y1="124" x2="145" y2="124" stroke="{STROKE}" stroke-width="2"/>' + _text(78, 128, "I7", size=11, anchor="end")
        + f'<line x1="235" y1="88" x2="305" y2="88" stroke="{STROKE}" stroke-width="2"/>' + _text(312, 92, "Y", size=12, anchor="start")
        + f'<line x1="190" y1="135" x2="190" y2="165" stroke="{STROKE}" stroke-width="2"/>' + _text(190, 178, "Select lines (s = ?)", size=11, fill=HIGHLIGHT)
    )


def get_question_diagram_svg(question_text: str, topic_name: str) -> Optional[str]:
    """
    Returns a strictly grounded inline <svg> matching the exact existing question prompt,
    or None if the question is purely conceptual without a circuit/logic schematic.
    """
    q = (question_text or "").strip()
    ql = q.lower()

    # --- Basic Circuit Analysis ---
    if topic_name == "Ohm's & Kirchhoff's Laws":
        if "10 ω" in ql and "2 a" in ql:
            return _svg_q_10ohm_2a()
        if "12 v" in ql and "6 ω" in ql:
            return _svg_q_12v_6ohm()
        if "i1 = 4 a" in ql and "i4 = 7 a" in ql:
            return _svg_q_kcl_5branches()
        if "i_1 = 3 a" in ql and "i_3 = 4 a" in ql:
            return _svg_q_kcl_4branches()
        if "24 v" in ql and "r1 = 2" in ql and "r2 = 4" in ql:
            return _svg_q_24v_3res()
        if "50 v" in ql and "20 v" in ql and "0.7 v" in ql:
            return _svg_q_opposing_50_20_diode()
        if "20 v" in ql and "2 ω" in ql and "3*i" in ql:
            return _svg_q_dep_20v_2ohm_3i()
        if "v_oc = 36 v" in ql and "r_th = 9" in ql:
            return _svg_q_thevenin("V_oc = 36 V", "R_th = 9 Ω")

    elif topic_name == "Series-Parallel Circuit Analysis":
        if "4 ω, 6 ω, and 10 ω" in ql:
            return _svg_q_series_4_6_10()
        if "20 ω and 30 ω" in ql:
            return _svg_q_parallel_20_30()
        if "voltage divider" in ql and "r1" in ql and "r2" in ql:
            return _svg_q_vdr()
        if "current divider" in ql or ("parallel resistors r_1 and r_2" in ql and "total current i" in ql):
            return _svg_q_cdr()
        if "wheatstone bridge" in ql:
            return SVG_SP_HARD
        if "10 ω resistor is in series with a parallel combination of a 30 ω resistor and a 60 ω" in ql:
            return _svg_q_series_parallel_custom("10 Ω", "30 Ω", "60 Ω")
        if "10 ω resistor is in series with a parallel combination of two 20 ω" in ql:
            return _svg_q_series_parallel_custom("10 Ω", "20 Ω", "20 Ω")
        if "10 ω, 20 ω, and 20 ω are in parallel across a 40 v" in ql:
            return _svg_q_3parallel_40v()
        if "four 100 ω resistors connected in parallel" in ql:
            return _svg_q_4parallel_100()
        if "infinite ladder" in ql:
            return _svg_q_infinite_ladder()
        if "r_ab = 10 ω" in ql and "r_bc = 20 ω" in ql:
            return _svg_q_delta_10_20_30()
        if "100 v dc source" in ql and "100 kω" in ql and "voltmeter" in ql:
            return _svg_q_voltmeter_loading()
        if "v_th = 24 v" in ql and "r_th = 4 ω" in ql:
            return _svg_q_thevenin("V_th = 24 V", "R_th = 4 Ω")

    elif topic_name == "Mesh & Nodal Analysis":
        if "node v1" in ql and "12 v" in ql and "3 a" in ql:
            return _svg_q_nodal_379()
        if "20 v source and a 4 ω resistor, a shared 6 ω" in ql:
            return _svg_q_twomesh_382()
        if "v_dep = 2 * v_x" in ql:
            return _svg_q_supernode_383()
        if "6*i1 + 8*i2 = 60" in ql:
            return _svg_q_supermesh_384()
        if "i_1 = 6 a and i_2 = 2 a" in ql:
            return _svg_q_shared_branch_536()
        if "node v_1 is connected to a 10 v source via 2 ω" in ql:
            return _svg_q_nodal_537()
        if "12 v source has its positive terminal at node v_1" in ql:
            return SVG_MN_HARD.replace("10 V", "12 V").replace("V1 − V2 = 10 V", "V1 − V2 = 12 V")

    # --- Digital Electronics ---
    elif topic_name == "Number Systems & Codes":
        if "gray code equivalent of the binary number (1011)" in ql:
            return SVG_NUM_MEDIUM
        if "hamming" in ql and ("p1" in ql or "parity bits" in ql):
            return SVG_NUM_HARD

    elif topic_name == "Boolean Algebra & Logic Simplification":
        if "how many cells are present in a karnaugh map designed for 4" in ql:
            return SVG_BOOL_MEDIUM
        if "gray code" in ql and "karnaugh" in ql:
            return SVG_BOOL_EASY
        if "σm(1, 3, 5, 7)" in ql:
            return SVG_BOOL_EASY
        if "static-1 hazard" in ql or "static hazard" in ql:
            return SVG_BOOL_HARD

    elif topic_name == "Logic Gates & Universal Realization":
        if "2-input and gate when input a = 1 and input b = 0" in ql:
            return _svg_q_and_1_0()
        if "2-input nand gate be configured to function as a not" in ql or "simple not inverter" in ql:
            return _svg_q_nand_inverter()
        if "minimum" in ql and "nand gates" in ql and "xor" in ql:
            return SVG_GATE_MEDIUM
        if "4-bit data word a3 a2 a1 a0" in ql:
            return SVG_GATE_HARD

    elif topic_name == "Combinational Logic Circuits":
        if "half adder" in ql and ("sum (s)" in ql or "sum and carry" in ql):
            return _svg_q_half_adder()
        if "8-to-1 multiplexer" in ql:
            return _svg_q_8to1_mux()
        if "1-bit full adder" in ql or ("half adders" in ql and "or gates" in ql):
            return SVG_COMB_EASY
        if "4-to-1 mux" in ql:
            return SVG_COMB_MEDIUM
        if "carry lookahead" in ql or "carry look-ahead" in ql:
            return SVG_COMB_HARD

    return None


def attach_svg_to_note_markdown(md_text: Optional[str], svg_html: Optional[str]) -> Optional[str]:
    """Insert an inline SVG diagram alongside the worked/annotated example section without duplicating."""
    if not md_text or not svg_html:
        return md_text
    if "<svg" in md_text:
        return md_text

    # Prefer placing directly under the Example/Walkthrough section (in EN, KN, or HI), else Section 3.
    example_heading = re.search(
        r'^(##\s+[23]\.[^\n]*(?:Example|Walkthrough|ಉದಾಹರಣೆ|उदाहरण)[^\n]*)$',
        md_text,
        flags=re.MULTILINE | re.IGNORECASE,
    )
    target = example_heading or re.search(r'^(##\s+3\.[^\n]*)$', md_text, flags=re.MULTILINE)
    if target:
        pos = target.end()
        return md_text[:pos] + f"\n\n{svg_html}\n" + md_text[pos:]

    return md_text.rstrip() + f"\n\n{svg_html}\n"


# -----------------------------------------------------------------------------
# Parameterized Quiz SVG Builders (420x200) for AI-Generated Questions
# -----------------------------------------------------------------------------
def _esc(val: Any, default: str = "") -> str:
    txt = str(val if val is not None else default).strip()
    return html.escape(txt or default, quote=True)


def render_voltage_divider_svg(vin: str = "12V", r1: str = "4Ω", r2: str = "8Ω") -> str:
    """Renders a 420x200 voltage divider schematic with Vin, R1, R2, and Vout tap."""
    v_lbl = _esc(vin, "12V")
    r1_lbl = _esc(r1, "4Ω")
    r2_lbl = _esc(r2, "8Ω")
    body = (
        _text(210, 20, f"Voltage Divider ({v_lbl}, R1={r1_lbl}, R2={r2_lbl})", size=12, fill=ACCENT)
        + _dc_source_v(80, 45, 165, v_lbl, plus_top=True, label_dx=-22, anchor="end")
        + f'<line x1="80" y1="45" x2="130" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(130, 45, 250, f"R1 = {r1_lbl}", label_dy=-12)
        + f'<line x1="250" y1="45" x2="290" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_v(290, 45, 165, f"R2 = {r2_lbl}", label_dx=14, anchor="start")
        + f'<line x1="80" y1="165" x2="290" y2="165" stroke="{STROKE}" stroke-width="2"/>'
        + _node(290, 45, 4, ACCENT)
        + f'<line x1="290" y1="45" x2="365" y2="45" stroke="{ACCENT}" stroke-width="2"/>'
        + _node(365, 45, 4, ACCENT)
        + _text(375, 49, "Vout", size=12, anchor="start", fill=ACCENT)
        + _ground(185, 165)
    )
    return _wrap(420, 200, f"Voltage divider circuit with {v_lbl}, R1={r1_lbl}, R2={r2_lbl}", body)


def render_series_parallel_svg(
    vin: str = "24V", r1: str = "6Ω", r2: str = "12Ω", r3: str = "4Ω"
) -> str:
    """Renders a 420x200 series-parallel resistor circuit (R1 in series with R2 || R3)."""
    v_lbl = _esc(vin, "24V")
    r1_lbl = _esc(r1, "6Ω")
    r2_lbl = _esc(r2, "12Ω")
    r3_lbl = _esc(r3, "4Ω")
    body = (
        _text(210, 20, f"Series-Parallel Network ({v_lbl})", size=12, fill=ACCENT)
        + _dc_source_v(70, 45, 170, v_lbl, plus_top=True, label_dx=-22, anchor="end")
        + f'<line x1="70" y1="45" x2="115" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(115, 45, 225, f"R1 = {r1_lbl}", label_dy=-12)
        + f'<line x1="225" y1="45" x2="345" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _node(255, 45, 4, ACCENT)
        + _resistor_v(255, 45, 170, f"R2={r2_lbl}", label_dx=-14, anchor="end")
        + _resistor_v(345, 45, 170, f"R3={r3_lbl}", label_dx=14, anchor="start")
        + f'<line x1="70" y1="170" x2="345" y2="170" stroke="{STROKE}" stroke-width="2"/>'
        + _node(255, 170, 4, ACCENT)
    )
    return _wrap(420, 200, f"Series-parallel circuit with {v_lbl}, R1={r1_lbl}, R2={r2_lbl}, R3={r3_lbl}", body)


def render_two_loop_mesh_svg(
    v1: str = "20V", v2: str = "10V", r1: str = "4Ω", r2: str = "6Ω", r3: str = "2Ω"
) -> str:
    """Renders a 420x200 two-mesh planar circuit with V1, V2, R1, shared R2, and R3."""
    v1_lbl = _esc(v1, "20V")
    v2_lbl = _esc(v2, "10V")
    r1_lbl = _esc(r1, "4Ω")
    r2_lbl = _esc(r2, "6Ω")
    r3_lbl = _esc(r3, "2Ω")
    body = (
        _text(210, 20, "Two-Loop Mesh Circuit", size=12, fill=ACCENT)
        + _dc_source_v(75, 45, 170, v1_lbl, plus_top=True, label_dx=-22, anchor="end")
        + f'<line x1="75" y1="45" x2="105" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _resistor_h(105, 45, 210, f"R1={r1_lbl}", label_dy=-12)
        + _node(210, 45, 4, ACCENT)
        + _resistor_v(210, 45, 170, f"R2={r2_lbl}", label_dx=14, anchor="start")
        + _resistor_h(210, 45, 315, f"R3={r3_lbl}", label_dy=-12)
        + f'<line x1="315" y1="45" x2="345" y2="45" stroke="{STROKE}" stroke-width="2"/>'
        + _dc_source_v(345, 45, 170, v2_lbl, plus_top=True, label_dx=22, anchor="start")
        + f'<line x1="75" y1="170" x2="345" y2="170" stroke="{STROKE}" stroke-width="2"/>'
        + _node(210, 170, 4, ACCENT)
        + f'<path d="M 125 112 A 22 22 0 1 1 155 128" fill="none" stroke="{ACCENT}" stroke-width="1.8" marker-end="url(#ll-arrow)"/>'
        + _text(142, 114, "I1", size=12, fill=ACCENT)
        + f'<path d="M 272 112 A 22 22 0 1 1 302 128" fill="none" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#ll-arrow-dark)"/>'
        + _text(289, 114, "I2", size=12, fill=BLUE)
    )
    return _wrap(420, 200, f"Two-loop mesh circuit with {v1_lbl}, {v2_lbl}", body)


def _draw_gate_by_name(gate_name: str, x: float, y: float) -> str:
    g = (gate_name or "AND").strip().upper()
    if g == "NAND":
        return _gate_and(x, y, nand=True, label="NAND")
    if g == "OR":
        return _gate_or(x, y, label="OR")
    if g == "NOR":
        return _gate_or(x, y, nor=True, label="NOR")
    if g == "XOR":
        return _gate_or(x, y, xor=True, label="XOR")
    return _gate_and(x, y, label="AND")


def render_two_stage_gate_svg(
    gate1: str = "AND", gate2: str = "OR", inputs: Optional[List[str]] = None
) -> str:
    """Renders a 420x200 two-stage digital logic gate schematic (AND, OR, NAND, NOR, XOR)."""
    g1 = _esc((gate1 or "AND").upper(), "AND")
    g2 = _esc((gate2 or "OR").upper(), "OR")
    in_list = list(inputs) if isinstance(inputs, (list, tuple)) and len(inputs) >= 2 else ["A", "B", "C"]
    a_lbl = _esc(in_list[0], "A")
    b_lbl = _esc(in_list[1], "B")
    c_lbl = _esc(in_list[2] if len(in_list) >= 3 else "C", "C")

    g1_out_x = 178 if g1 in ("NAND", "NOR") else 170
    g2_out_x = 328 if g2 in ("NAND", "NOR") else 320

    body = (
        _text(210, 20, f"Two-Stage Logic ({g1} → {g2})", size=12, fill=ACCENT)
        + _text(42, 63, a_lbl, size=12)
        + f'<line x1="56" y1="59" x2="122" y2="59" stroke="{STROKE}" stroke-width="2"/>'
        + _text(42, 85, b_lbl, size=12)
        + f'<line x1="56" y1="81" x2="122" y2="81" stroke="{STROKE}" stroke-width="2"/>'
        + _draw_gate_by_name(g1, 122, 53)
        + f'<line x1="{g1_out_x}" y1="70" x2="225" y2="70" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="225" y1="70" x2="225" y2="104" stroke="{STROKE}" stroke-width="2"/>'
        + f'<line x1="225" y1="104" x2="272" y2="104" stroke="{STROKE}" stroke-width="2"/>'
        + _text(42, 130, c_lbl, size=12)
        + f'<line x1="56" y1="126" x2="272" y2="126" stroke="{STROKE}" stroke-width="2"/>'
        + _draw_gate_by_name(g2, 272, 98)
        + f'<line x1="{g2_out_x}" y1="115" x2="372" y2="115" stroke="{ACCENT}" stroke-width="2"/>'
        + _text(384, 119, "Y", size=13, anchor="start", fill=ACCENT)
    )
    return _wrap(420, 200, f"Two-stage {g1} to {g2} logic circuit", body)


def render_mux_svg(size: str = "4:1", select_lines: Optional[List[str]] = None) -> str:
    """Renders a 420x200 Multiplexer block (2:1, 4:1, 8:1) with data and select lines."""
    sz = _esc(size, "4:1")
    n_inputs = 8 if "8" in sz else (2 if "2" in sz else 4)
    default_sel = ["S2", "S1", "S0"] if n_inputs == 8 else (["S0"] if n_inputs == 2 else ["S1", "S0"])
    sel_list = [_esc(s) for s in select_lines] if isinstance(select_lines, (list, tuple)) and select_lines else default_sel

    top_y, bot_y = 42, 152
    step = (bot_y - top_y) / max(n_inputs - 1, 1)
    in_lines = ""
    for idx in range(n_inputs):
        y = top_y + idx * step
        in_lines += (
            _text(105, y + 4, f"I{idx}", size=10 if n_inputs == 8 else 11, anchor="end")
            + f'<line x1="112" y1="{y}" x2="165" y2="{y}" stroke="{STROKE}" stroke-width="1.8"/>'
        )

    sel_lines_svg = ""
    sel_count = len(sel_list)
    for idx, s_lbl in enumerate(sel_list):
        sx = 195 + idx * (50 / max(sel_count, 1))
        sel_lines_svg += (
            f'<line x1="{sx}" y1="152" x2="{sx}" y2="176" stroke="{BLUE}" stroke-width="1.8"/>'
            + _text(sx, 190, s_lbl, size=11, fill=BLUE)
        )

    body = (
        _text(210, 22, f"{sz} Multiplexer (MUX)", size=12, fill=ACCENT)
        + f'<polygon points="165,34 265,54 265,140 165,160" fill="#f8fafc" stroke="{STROKE}" stroke-width="2.2"/>'
        + _text(215, 95, sz, size=14, fill=ACCENT)
        + _text(215, 113, "MUX", size=12, fill=STROKE)
        + in_lines
        + sel_lines_svg
        + f'<line x1="265" y1="97" x2="330" y2="97" stroke="{ACCENT}" stroke-width="2.2"/>'
        + _text(340, 101, "Y", size=13, anchor="start", fill=ACCENT)
    )
    return _wrap(420, 200, f"{sz} Multiplexer diagram", body)


def build_quiz_svg(diagram_type: Optional[str], params: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """Dispatches parameterized quiz SVG generation; returns None if unsupported."""
    if not diagram_type or not isinstance(diagram_type, str):
        return None
    dtype = diagram_type.strip().lower()
    cfg: Dict[str, Any] = params if isinstance(params, dict) else {}

    if dtype == "voltage_divider":
        return render_voltage_divider_svg(
            vin=cfg.get("vin", "12V"),
            r1=cfg.get("r1", "4Ω"),
            r2=cfg.get("r2", "8Ω"),
        )
    if dtype == "series_parallel":
        return render_series_parallel_svg(
            vin=cfg.get("vin", "24V"),
            r1=cfg.get("r1", "6Ω"),
            r2=cfg.get("r2", "12Ω"),
            r3=cfg.get("r3", "4Ω"),
        )
    if dtype == "two_loop_mesh":
        return render_two_loop_mesh_svg(
            v1=cfg.get("v1", "20V"),
            v2=cfg.get("v2", "10V"),
            r1=cfg.get("r1", "4Ω"),
            r2=cfg.get("r2", "6Ω"),
            r3=cfg.get("r3", "2Ω"),
        )
    if dtype == "two_stage_gate":
        return render_two_stage_gate_svg(
            gate1=cfg.get("gate1", "AND"),
            gate2=cfg.get("gate2", "OR"),
            inputs=cfg.get("inputs"),
        )
    if dtype == "mux":
        return render_mux_svg(
            size=cfg.get("size", "4:1"),
            select_lines=cfg.get("select_lines"),
        )

    return None


