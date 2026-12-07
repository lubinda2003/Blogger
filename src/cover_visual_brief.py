"""Article-aware visual briefs and local, subject-specific cover scenes."""
from __future__ import annotations
from typing import Any

RULES = (
    ("washing_machine", ("washing machine", "washer", "laundry cycle")),
    ("refrigerator", ("refrigerator", "fridge", "refrigeration", "keeps food cold")),
    ("elevator", ("elevator", "lift", "floor to stop")),
    ("water_cycle", ("water cycle", "evaporation", "precipitation")),
    ("moon_phases", ("moon phase", "phases of the moon", "lunar phases")),
    ("pollination", ("pollination", "pollinate", "pollen")),
)

def build_visual_brief(title: str, kicker: str = "", supplied: dict | None = None) -> dict[str, Any]:
    supplied = supplied or {}
    text = f"{title} {kicker}".lower()
    subject = supplied.get("visual_subject") or next(
        (name for name, words in RULES if any(word in text for word in words)), "editorial_concept"
    )
    descriptions = {
        "washing_machine": "front-loading washing machine with visible drum, water and clothes",
        "refrigerator": "household refrigerator cutaway showing shelves and cooling airflow",
        "elevator": "elevator car in a shaft with multiple floors and position indicators",
        "water_cycle": "landscape showing evaporation, clouds and rainfall",
        "moon_phases": "accurate sequence of lunar phases around Earth",
        "pollination": "flower, pollen grains and pollinator showing pollen transfer",
    }
    return {
        **supplied,
        "visual_subject": subject,
        "visual_description": supplied.get("visual_description") or descriptions.get(subject, title.strip()),
        "visual_purpose": supplied.get("visual_purpose") or f"Help readers recognise: {title.strip()}",
        "composition": supplied.get("composition") or "Prominent subject with uncluttered space for a readable headline.",
        "avoid": supplied.get("avoid") or ["generic circular motifs", "unrelated symbols", "repeated split-panel layout"],
    }

def render_subject_scene(subject: str, accent: str, pop: str) -> str | None:
    """SVG artwork fragments for subjects that were falling through to the generic motif."""
    scenes = {
        "washing_machine": (
            '<ellipse cx="900" cy="575" rx="210" ry="20" fill="#050d19" opacity=".3"/>'
            '<rect x="710" y="80" width="380" height="500" rx="32" fill="#e7edf2" stroke="#9bb6c9" stroke-width="8"/>'
            '<rect x="740" y="112" width="320" height="75" rx="12" fill="#cbd9e3"/>'
            '<circle cx="785" cy="150" r="20" fill="#fff" stroke="#6d879b" stroke-width="6"/>'
            '<rect x="850" y="132" width="180" height="36" rx="8" fill="#263d56"/>'
            '<circle cx="900" cy="365" r="155" fill="#526f86" stroke="#fff" stroke-width="16"/>'
            '<circle cx="900" cy="365" r="118" fill="#142a43" stroke="' + accent + '" stroke-width="8"/>'
            '<path d="M815 325q50-55 112-8t-5 100q-55 35-105-18t-2-74" fill="#8fc6df" opacity=".8"/>'
            '<path d="M820 350q70 42 145 0m-135 54q60-30 120 10" fill="none" stroke="' + pop + '" stroke-width="12" stroke-linecap="round"/>'
        ),
        "refrigerator": (
            '<ellipse cx="900" cy="580" rx="205" ry="18" fill="#050d19" opacity=".3"/>'
            '<rect x="710" y="75" width="380" height="505" rx="22" fill="#e8eef3" stroke="#9eb5c6" stroke-width="8"/>'
            '<path d="M710 300h380" stroke="#9eb5c6" stroke-width="7"/>'
            '<rect x="742" y="108" width="316" height="170" rx="10" fill="#d5e9f3"/>'
            '<path d="M755 185h290m-290 48h290" stroke="#91b8cb" stroke-width="7"/>'
            '<rect x="742" y="325" width="316" height="225" rx="10" fill="#c7e1ed"/>'
            '<path d="M755 395h290m-290 78h290" stroke="#8fb6d9" stroke-width="8"/>'
            '<path d="M780 520q-40-55 0-95 40 40 0 95m115 0q-40-55 0-95 40 40 0 95" fill="#69a8c7"/>'
            '<path d="M680 200h-42m42 35h-30m440-35h42m-42 35h30" stroke="' + accent + '" stroke-width="8" stroke-linecap="round"/>'
            '<path d="M660 185l-18 15 18 15m480-30 18 15-18 15" fill="none" stroke="' + pop + '" stroke-width="8"/>'
        ),
        "elevator": (
            '<rect x="700" y="70" width="410" height="520" rx="16" fill="#203954" stroke="' + accent + '" stroke-width="8"/>'
            '<path d="M750 95v475m310-475v475M750 195h310m-310 145h310m-310 145h310" stroke="#66839d" stroke-width="7" stroke-dasharray="12 10"/>'
            '<rect x="825" y="260" width="160" height="200" rx="8" fill="#d8e2e9" stroke="#f4f7fa" stroke-width="8"/>'
            '<path d="M905 265v190" stroke="#91a9ba" stroke-width="6"/>'
            '<rect x="1000" y="105" width="80" height="112" rx="10" fill="#101d35" stroke="' + pop + '" stroke-width="5"/>'
            '<text x="1040" y="176" text-anchor="middle" font-size="48" font-weight="bold" fill="#fff">3</text>'
            '<path d="M790 260v-115m-18 20 18-20 18 20m-18 150v115m-18-20 18 20 18-20" fill="none" stroke="' + pop + '" stroke-width="9" stroke-linecap="round"/>'
        ),
        "water_cycle": (
            '<circle cx="1040" cy="145" r="58" fill="' + pop + '"/>'
            '<path d="M620 520q90-115 180 0 110-150 220 0h150v75H620z" fill="#477b91"/>'
            '<path d="M760 440q-45-90 10-150m-25 25 25-25 18 28M940 420q-25-100 35-155m-27 5 27-5 4 28" fill="none" stroke="#e7f3fa" stroke-width="10" stroke-linecap="round"/>'
            '<path d="M980 285q-40-55-5-95 35-45 85-10 52-15 66 38 52 16 20 67z" fill="#d9e7f0" stroke="' + accent + '" stroke-width="7"/>'
            '<path d="M1030 320l-12 30m48-30-12 30m48-30-12 30" stroke="#7dc4e5" stroke-width="9"/>'
        ),
        "moon_phases": (
            '<circle cx="900" cy="330" r="205" fill="#182a49" stroke="' + accent + '" stroke-width="5"/>'
            '<g fill="#e9edf6"><circle cx="900" cy="150" r="45"/><circle cx="1040" cy="225" r="45"/>'
            '<circle cx="1080" cy="365" r="45"/><circle cx="990" cy="500" r="45"/>'
            '<circle cx="820" cy="500" r="45"/><circle cx="710" cy="365" r="45"/></g>'
            '<g fill="#182a49"><path d="M900 105a45 45 0 0 0 0 90z"/><path d="M1040 180a45 45 0 0 0-45 45h45z"/>'
            '<path d="M1080 320a45 45 0 0 0 0 90z"/><path d="M990 455a45 45 0 0 1 0 90z"/>'
            '<path d="M820 455a45 45 0 0 0 0 90z"/><path d="M710 320a45 45 0 0 1 0 90z"/></g>'
            '<circle cx="900" cy="330" r="25" fill="' + pop + '"/>'
        ),
        "pollination": (
            '<path d="M900 560q-25-160 0-280m0 190q-100-100-160-55m160-15q90-100 160-55" fill="none" stroke="#79a987" stroke-width="17" stroke-linecap="round"/>'
            '<path d="M900 465q-90-70-145-35 55 85 145 35m0-55q75-85 145-35-45 95-145 35" fill="#75ad7b" stroke="#b5d5a8" stroke-width="5"/>'
            '<g transform="translate(900 205)" fill="#e9a7c1"><ellipse cy="-70" rx="32" ry="75"/><ellipse cy="70" rx="32" ry="75"/><ellipse cx="-70" rx="75" ry="32"/><ellipse cx="70" rx="75" ry="32"/></g>'
            '<circle cx="900" cy="205" r="40" fill="' + pop + '"/>'
            '<path d="M710 130q90-55 145 45m-12-34 12 34-35-5" fill="none" stroke="' + accent + '" stroke-width="9"/>'
            '<g fill="' + pop + '"><circle cx="850" cy="145" r="7"/><circle cx="875" cy="160" r="6"/><circle cx="895" cy="180" r="5"/></g>'
        ),
    }
    return scenes.get(subject)
