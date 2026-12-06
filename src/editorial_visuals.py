"""Subject-aware, offline editorial visuals for Behind the Ordinary.

This module creates explanatory vector artwork from an explicit visual brief. It is
not a photorealistic image model; it provides accurate, labelled diagrams and
purpose-built editorial scenes without network calls or paid services.
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

WIDTH, HEIGHT = 1200, 675
NAVY = "#101d35"
PAPER = "#f5f7fb"
BLUE = "#78b8df"
GOLD = "#e2b86b"
TEAL = "#78c5c4"
MUTED = "#60738a"


def _clean(value: Any, limit: int = 160) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def _text(value: str) -> str:
    return html.escape(value, quote=True)


def _shell(title: str, subtitle: str, body: str, *, light: bool = False) -> str:
    bg = "#f4f6f8" if light else NAVY
    fg = NAVY if light else PAPER
    accent = "#287b91" if light else BLUE
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        f'aria-label="{_text(title)}">'
        f'<rect width="1200" height="675" fill="{bg}"/>'
        f'<text x="64" y="55" fill="{accent}" font-family="Arial,sans-serif" font-size="17" '
        f'font-weight="700" letter-spacing="4">BEHIND THE ORDINARY</text>'
        f'<text x="64" y="112" fill="{fg}" font-family="Arial,sans-serif" font-size="35" '
        f'font-weight="700">{_text(title)}</text>'
        f'<text x="64" y="148" fill="{MUTED if light else "#b8c8d9"}" '
        f'font-family="Arial,sans-serif" font-size="19">{_text(subtitle)}</text>'
        f'{body}</svg>'
    )


def _refrigeration(title: str, subtitle: str) -> str:
    body = """
    <defs><marker id="arr" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#287b91"/></marker></defs>
    <rect x="70" y="205" width="1060" height="390" rx="24" fill="#fff" stroke="#d5dee8" stroke-width="2"/>
    <g font-family="Arial,sans-serif" text-anchor="middle">
      <rect x="125" y="285" width="205" height="125" rx="18" fill="#e8f2fb" stroke="#4b86b5" stroke-width="4"/>
      <text x="228" y="337" fill="#17324f" font-size="23" font-weight="700">EVAPORATOR</text><text x="228" y="372" fill="#42566b" font-size="17">absorbs heat</text>
      <rect x="495" y="285" width="205" height="125" rx="18" fill="#fff1d9" stroke="#c58a2b" stroke-width="4"/>
      <text x="598" y="337" fill="#503b1d" font-size="23" font-weight="700">COMPRESSOR</text><text x="598" y="372" fill="#665333" font-size="17">raises pressure</text>
      <rect x="865" y="285" width="205" height="125" rx="18" fill="#fce9e5" stroke="#c66c56" stroke-width="4"/>
      <text x="968" y="337" fill="#60382f" font-size="23" font-weight="700">CONDENSER</text><text x="968" y="372" fill="#755046" font-size="17">releases heat</text>
      <rect x="495" y="475" width="205" height="82" rx="16" fill="#e8f4ef" stroke="#4c9275" stroke-width="4"/>
      <text x="598" y="508" fill="#234b3c" font-size="21" font-weight="700">EXPANSION</text><text x="598" y="534" fill="#456b5b" font-size="16">lowers pressure</text>
    </g>
    <g fill="none" stroke="#287b91" stroke-width="7" stroke-linecap="round" marker-end="url(#arr)">
      <path d="M330 347H485"/><path d="M700 347H855"/><path d="M968 410V445Q968 516 710 516"/><path d="M495 516H410Q228 516 228 420V420"/>
    </g>
    <g font-family="Arial,sans-serif" font-size="18" fill="#40566b">
      <text x="228" y="245" text-anchor="middle">Inside the fridge</text>
      <text x="968" y="245" text-anchor="middle">Outside the fridge</text>
      <text x="600" y="570" text-anchor="middle">The refrigerant circulates through a repeating cycle</text>
    </g>
    """
    return _shell(title, subtitle or "How heat is moved from the cabinet to the room", body, light=True)


def _water_cycle(title: str, subtitle: str) -> str:
    body = """
    <defs><marker id="water" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#287b91"/></marker></defs>
    <rect x="70" y="205" width="1060" height="390" rx="24" fill="#fff" stroke="#d5dee8" stroke-width="2"/>
    <circle cx="210" cy="300" r="54" fill="#f4c96b"/><g stroke="#dca84a" stroke-width="7" stroke-linecap="round"><path d="M210 220v-22M210 402v-22M130 300h-22M312 300h-22M154 244l-16-16M282 372l-16-16M266 244l16-16M154 356l-16 16"/></g>
    <path d="M110 505Q230 460 355 505T600 505T850 505T1090 505V575H110Z" fill="#8ac5dc"/>
    <g fill="#e9f0f5" stroke="#9aafc2" stroke-width="3"><ellipse cx="520" cy="285" rx="95" ry="38"/><ellipse cx="590" cy="270" rx="80" ry="48"/><ellipse cx="660" cy="290" rx="88" ry="35"/></g>
    <path d="M540 340v95M600 340v95M660 340v95" stroke="#4c9cc1" stroke-width="7" stroke-linecap="round" stroke-dasharray="12 12"/>
    <path d="M820 460q80-100 140-155" fill="none" stroke="#287b91" stroke-width="8" marker-end="url(#water)"/>
    <path d="M350 480q-65-100-95-130" fill="none" stroke="#287b91" stroke-width="8" marker-end="url(#water)"/>
    <g font-family="Arial,sans-serif" font-size="22" font-weight="700" fill="#23415a">
      <text x="210" y="390" text-anchor="middle">Evaporation</text><text x="590" y="385" text-anchor="middle">Condensation</text><text x="860" y="420" text-anchor="middle">Precipitation</text>
      <text x="600" y="555" text-anchor="middle">Collection in rivers, lakes and oceans</text>
    </g>
    """
    return _shell(title, subtitle or "Water changes form and moves through the environment", body, light=True)


def _moon_phases(title: str, subtitle: str) -> str:
    phases = []
    labels = ["New", "Waxing crescent", "First quarter", "Waxing gibbous", "Full", "Waning gibbous", "Last quarter", "Waning crescent"]
    for i, label in enumerate(labels):
        x = 145 + i * 130
        # A simplified illuminated-disc sequence; each phase is clearly a schematic.
        shadow = [0, 0.72, 0.5, 0.22, 0, 0.22, 0.5, 0.72][i]
        phases.append(
            f'<circle cx="{x}" cy="355" r="43" fill="#263a55" stroke="#9eb2c8" stroke-width="2"/>'
            f'<path d="M{x} 312 A43 43 0 0 1 {x} 398 A{max(3, 43*(1-shadow)):.1f} 43 0 0 0 {x} 312Z" fill="#f1e6c9"/>'
            f'<text x="{x}" y="440" text-anchor="middle" fill="#dce6f0" font-size="15">{_text(label)}</text>'
        )
    body = '<g font-family="Arial,sans-serif">' + "".join(phases) + '</g><text x="600" y="525" text-anchor="middle" fill="#b8c8d9" font-family="Arial,sans-serif" font-size="18">Schematic sequence — the Moon does not change shape</text>'
    return _shell(title, subtitle or "The changing view of the Moon's sunlit half", body)


def _pollination(title: str, subtitle: str) -> str:
    body = """
    <defs><marker id="pollen" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#d69b36"/></marker></defs>
    <rect x="70" y="205" width="1060" height="390" rx="24" fill="#fff" stroke="#d5dee8" stroke-width="2"/>
    <g stroke="#4b8a67" stroke-width="12" stroke-linecap="round"><path d="M320 520V360M850 520V360"/></g>
    <g fill="#e9a8b4" stroke="#c9788c" stroke-width="3"><ellipse cx="320" cy="300" rx="42" ry="82"/><ellipse cx="320" cy="300" rx="42" ry="82" transform="rotate(72 320 300)"/><ellipse cx="320" cy="300" rx="42" ry="82" transform="rotate(144 320 300)"/><ellipse cx="850" cy="300" rx="42" ry="82"/><ellipse cx="850" cy="300" rx="42" ry="82" transform="rotate(72 850 300)"/><ellipse cx="850" cy="300" rx="42" ry="82" transform="rotate(144 850 300)"/></g>
    <g fill="#e6b94e"><circle cx="320" cy="300" r="27"/><circle cx="850" cy="300" r="27"/></g>
    <path d="M365 280Q560 190 805 280" fill="none" stroke="#d69b36" stroke-width="6" stroke-dasharray="9 10" marker-end="url(#pollen)"/>
    <g fill="#9a6a26"><circle cx="480" cy="235" r="6"/><circle cx="510" cy="224" r="6"/><circle cx="540" cy="218" r="6"/><circle cx="570" cy="218" r="6"/></g>
    <g font-family="Arial,sans-serif" fill="#294b3b" font-size="22" font-weight="700"><text x="320" y="555" text-anchor="middle">Pollen source</text><text x="850" y="555" text-anchor="middle">Flower receiving pollen</text></g>
    <text x="600" y="245" text-anchor="middle" fill="#805c22" font-family="Arial,sans-serif" font-size="18">Pollen is transferred</text>
    """
    return _shell(title, subtitle or "How pollen moves between flowers", body, light=True)


def _generic_process(title: str, subtitle: str) -> str:
    labels = ["START", "CHANGE", "RESULT"]
    body = '<defs><marker id="a" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#78b8df"/></marker></defs>'
    for i, label in enumerate(labels):
        x = 150 + i * 365
        body += f'<rect x="{x}" y="290" width="245" height="150" rx="22" fill="#1c3454" stroke="{BLUE}" stroke-width="3"/>'
        body += f'<text x="{x+122}" y="375" fill="{PAPER}" font-family="Arial,sans-serif" font-size="24" font-weight="700" text-anchor="middle">{label}</text>'
        if i < 2:
            body += f'<path d="M{x+250} 365h105" stroke="{GOLD}" stroke-width="7" marker-end="url(#a)"/>'
    return _shell(title, subtitle or "A simplified view of the main stages", body)


def render_editorial_visual(plan: dict, output_path: str | Path, index: int = 1) -> Path:
    """Render a subject-aware visual using local SVG primitives only."""
    heading = _clean(plan.get("section_heading") or "A closer look", 90)
    prompt = _clean(plan.get("prompt"), 500).lower()
    alt = _clean(plan.get("alt_text"), 240).lower()
    concept = f"{heading.lower()} {prompt} {alt}"
    if any(w in concept for w in ("refrigerator", "refrigeration", "compressor", "evaporator", "condenser")):
        svg = _refrigeration(heading, _clean(plan.get("caption"), 180))
    elif any(w in concept for w in ("water cycle", "evaporation", "condensation", "precipitation")):
        svg = _water_cycle(heading, _clean(plan.get("caption"), 180))
    elif any(w in concept for w in ("moon phase", "phases of the moon", "lunar phase")):
        svg = _moon_phases(heading, _clean(plan.get("caption"), 180))
    elif any(w in concept for w in ("pollination", "pollen", "flower")):
        svg = _pollination(heading, _clean(plan.get("caption"), 180))
    elif any(w in concept for w in ("process", "cycle", "sequence", "how it works", "workflow")):
        svg = _generic_process(heading, _clean(plan.get("caption"), 180))
    else:
        # Unknown subjects are intentionally not dressed up as a specific mechanism.
        svg = _generic_process(heading, _clean(plan.get("caption"), 180))
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg, encoding="utf-8")
    return target
