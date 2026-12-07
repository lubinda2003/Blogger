"""Offline topic-aware editorial cover images rendered with local HTML, CSS, SVG and Playwright."""

import hashlib
import html
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

logger = logging.getLogger(__name__)

WIDTH, HEIGHT = 1200, 675
BRAND = "Behind the Ordinary"
TAGLINE = "There's more to the ordinary than meets the eye."
JPEG_MAGIC = b"\xff\xd8\xff"

# A restrained navy editorial system; accents distinguish the six publication desks.
PALETTES = {
    "everyday_things": ("#101d35", "#8fb6d9", "#e2b86b", "#f5f7fb"),
    "science": ("#12233d", "#7fc4d0", "#e5bd72", "#f5f8fb"),
    "nature": ("#142b32", "#9bc7a1", "#e4c27a", "#f4f7f2"),
    "earth": ("#1a293b", "#c5a77c", "#83b8c2", "#f7f5f0"),
    "space": ("#101a32", "#a9a9df", "#e5bd72", "#f5f5fb"),
    "technology": ("#10233d", "#83b9d4", "#d8b779", "#f3f7fb"),
    "default": ("#101d35", "#8fb6d9", "#e2b86b", "#f5f7fb"),
}

def _topic_family(title: str, kicker: str = "") -> str:
    text = f"{title} {kicker}".lower()
    if "how everyday things work" in text or any(w in text for w in ("appliance", "washing machine", "refrigerator", "elevator", "automatic door", "thermos")):
        return "everyday_things"
    if "nature explained" in text or any(w in text for w in ("bird migration", "firefl", "pollination", "plant", "animal", "insect", "leaf")):
        return "nature"
    if "earth and our world" in text or any(w in text for w in ("ocean", "tide", "mountain", "volcano", "earthquake", "weather", "river", "water cycle")):
        return "earth"
    if "space and the universe" in text or any(w in text for w in ("moon", "planet", "star", "galaxy", "solar system", "eclipse", "asteroid")):
        return "space"
    if "technology explained" in text or any(w in text for w in ("wi-fi", "wifi", "touchscreen", "gps", "qr code", "computer", "internet", "chip", "digital")):
        return "technology"
    if "everyday science" in text or any(w in text for w in ("rainbow", "static electricity", "echo", "shadow", "temperature", "heat", "sound", "light", "ice")):
        return "science"
    return "default"

def _title_size(length: int) -> int:
    for limit, size in ((30, 82), (45, 70), (60, 62), (80, 54)):
        if length <= limit:
            return size
    return 46


def _visual_concept(title: str, family: str, brief: Optional[dict] = None) -> str:
    """Resolve an article subject before falling back to the broader editorial family."""
    from src.cover_visual_brief import build_visual_brief

    subject = build_visual_brief(title, family, brief).get("visual_subject", "")
    if subject != "editorial_concept":
        return subject
    text = title.lower()
    if any(word in text for word in ("account", "password", "security", "safe", "phishing", "privacy", "passkey")):
        return "security"
    if any(word in text for word in ("digital product", "ebook", "e-book", "online course", "membership", "template shop")):
        return "digital_products"
    if any(word in text for word in ("portfolio", "proposal", "freelance", "client", "invoice")):
        return "freelance"
    if any(word in text for word in ("spreadsheet", "formula", "excel", "sheets", "dashboard", "report")):
        return "spreadsheet"
    if any(word in text for word in ("assistant", "chatgpt", "gemini", "claude", "copilot", "artificial intelligence", " ai ")):
        return "ai"
    return family


def _artwork(concept: str, accent: str, pop: str, ink: str, pale: str) -> str:
    """Purpose-drawn SVG scenes; recognised physical subjects get dedicated artwork."""
    from src.cover_visual_brief import render_subject_scene

    subject_scene = render_subject_scene(concept, accent, pop)
    if subject_scene:
        return subject_scene
    scenes = {
        "ai": '<rect x="665" y="145" width="270" height="360" rx="24" fill="#172b49" stroke="#7dd3fc" stroke-width="4"/><rect x="690" y="175" width="220" height="42" rx="12" fill="#29486a"/><circle cx="713" cy="196" r="6" fill="#fbbf24"/><circle cx="735" cy="196" r="6" fill="#86efac"/><text x="695" y="252" fill="#dbeafe" font-size="18" font-weight="700">YOUR PROMPT</text><rect x="690" y="270" width="220" height="82" rx="12" fill="#203c5b"/><path d="M710 295h160m-160 22h132m-132 22h94" stroke="#8bc9e8" stroke-width="8" stroke-linecap="round"/><path d="M805 370v38m-15-14 15 14 15-14" fill="none" stroke="#fbbf24" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><rect x="950" y="190" width="205" height="285" rx="20" fill="#f8fafc" stroke="#7dd3fc" stroke-width="4"/><rect x="975" y="220" width="155" height="74" rx="12" fill="#dbeafe"/><circle cx="1005" cy="257" r="16" fill="#38bdf8"/><path d="M1033 248h78m-78 18h58" stroke="#2563eb" stroke-width="7" stroke-linecap="round"/><path d="M980 330h140m-140 32h115m-115 32h128" stroke="#94a3b8" stroke-width="8" stroke-linecap="round"/><rect x="980" y="420" width="18" height="18" rx="4" fill="#16a36a"/><path d="M984 429l5 5 8-10" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M1008 429h105" stroke="#64748b" stroke-width="7" stroke-linecap="round"/><path d="M935 320h12" stroke="#fbbf24" stroke-width="8" stroke-linecap="round"/>',
        "security": '<rect x="680" y="170" width="470" height="300" rx="28" fill="#102b48" stroke="#4aa9e8" stroke-width="4"/><rect x="710" y="200" width="410" height="230" rx="12" fill="#153d61"/><path d="M845 170v-48q0-90 75-90t75 90v48" transform="translate(0 130)" fill="none" stroke="#7bd8ff" stroke-width="28" stroke-linecap="round"/><rect x="850" y="245" width="145" height="150" rx="24" fill="#2c8cc7"/><path d="M922 280v38m-22 18q22 26 44 0" stroke="#fff" stroke-width="12" stroke-linecap="round" fill="none"/><circle cx="922" cy="340" r="12" fill="#fff"/><path d="M720 480h390" stroke="#4aa9e8" stroke-width="12" stroke-linecap="round"/><circle cx="760" cy="520" r="12" fill="#f4c95d"/><path d="M1040 110l42 18v48q0 48-42 72-42-24-42-72v-48z" fill="#123f59" stroke="#79e0d0" stroke-width="6"/><path d="M1020 168l15 15 29-34" fill="none" stroke="#79e0d0" stroke-width="8" stroke-linecap="round"/>',
        "freelance": '<rect x="690" y="145" width="440" height="345" rx="24" fill="#14243d" stroke="#c6a6ff" stroke-width="3"/><rect x="715" y="175" width="390" height="46" rx="12" fill="#3b3158"/><circle cx="742" cy="198" r="7" fill="#ffb77a"/><circle cx="765" cy="198" r="7" fill="#c6a6ff"/><rect x="730" y="250" width="155" height="185" rx="14" fill="#31506b"/><rect x="905" y="250" width="185" height="78" rx="14" fill="#594273"/><rect x="905" y="345" width="185" height="90" rx="14" fill="#24545b"/><path d="M750 390l40-65 45 45 28-35" fill="none" stroke="#f6c56c" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="M930 286h130m-130 20h82M930 380h120m-120 20h88" stroke="#f1eaff" stroke-width="7" stroke-linecap="round"/><path d="M820 520h180" stroke="#c6a6ff" stroke-width="12" stroke-linecap="round"/>',
        "spreadsheet": '<rect x="675" y="120" width="470" height="420" rx="24" fill="#f4fbf7" stroke="#62c69a" stroke-width="5"/><rect x="675" y="120" width="470" height="64" rx="22" fill="#16734f"/><path d="M675 184h470M770 184v356M865 184v356M960 184v356M1055 184v356M675 270h470M675 356h470M675 442h470" stroke="#b9d9c9" stroke-width="3"/><rect x="772" y="272" width="91" height="82" fill="#b8ebd0"/><rect x="867" y="358" width="91" height="82" fill="#8edbb4"/><path d="M715 490l70-65 70 24 90-105 75-35" fill="none" stroke="#14885d" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/><path d="M1000 306h32v32" fill="none" stroke="#14885d" stroke-width="10" stroke-linecap="round"/>',
        "design": '<rect x="700" y="145" width="410" height="360" rx="26" fill="#251b3e" stroke="#d6a5f5" stroke-width="3"/><circle cx="830" cy="280" r="85" fill="#f5a9ca"/><circle cx="830" cy="280" r="42" fill="#ffc96b"/><path d="M830 195a85 85 0 0 1 85 85h-85z" fill="#71d7c1"/><rect x="945" y="225" width="115" height="24" rx="12" fill="#9b83e8"/><rect x="945" y="270" width="90" height="24" rx="12" fill="#f5a9ca"/><rect x="945" y="315" width="105" height="24" rx="12" fill="#71d7c1"/><path d="M750 420h300" stroke="#f8eaff" stroke-width="8" stroke-linecap="round"/>',
        "digital_products": '<rect x="665" y="145" width="250" height="345" rx="22" fill="#f8fafc" stroke="#fbbf24" stroke-width="5"/><rect x="695" y="180" width="190" height="120" rx="12" fill="#dbeafe"/><path d="M725 265l42-48 34 29 45-54" fill="none" stroke="#2563eb" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M700 335h180M700 370h150M700 405h165" stroke="#64748b" stroke-width="9" stroke-linecap="round"/><rect x="940" y="205" width="205" height="145" rx="18" fill="#263b59" stroke="#7dd3fc" stroke-width="4"/><rect x="965" y="232" width="155" height="90" rx="10" fill="#365f85"/><path d="M985 295l30-30 26 18 45-37" fill="none" stroke="#fbbf24" stroke-width="8" stroke-linecap="round"/><rect x="935" y="385" width="215" height="105" rx="18" fill="#1c5b50" stroke="#86efac" stroke-width="4"/><path d="M970 420h145M970 450h100" stroke="#d1fae5" stroke-width="8" stroke-linecap="round"/><circle cx="850" cy="520" r="22" fill="#fbbf24"/><path d="M850 507v26m-13-13h26" stroke="#172033" stroke-width="5" stroke-linecap="round"/>',
        "business": '<path d="M700 270l210-120 210 120v240H700z" fill="#273a50" stroke="#f6c56c" stroke-width="4"/><path d="M670 275h480" stroke="#f6c56c" stroke-width="18" stroke-linecap="round"/><rect x="750" y="330" width="110" height="180" rx="10" fill="#356a68"/><rect x="900" y="330" width="150" height="95" rx="10" fill="#8d6bb8"/><path d="M920 380h110M920 400h80" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path d="M930 245l80-60 80 30" fill="none" stroke="#8be0c2" stroke-width="10" stroke-linecap="round"/>',
        "student": '<path d="M680 230q120-70 240 0v270q-120-70-240 0z" fill="#234568" stroke="#85d6f0" stroke-width="4"/><path d="M920 230q120-70 240 0v270q-120-70-240 0z" fill="#31577a" stroke="#85d6f0" stroke-width="4"/><path d="M920 230v270" stroke="#f6c56c" stroke-width="5"/><path d="M720 290h145m-145 42h145m-145 42h110m130-84h145m-145 42h145m-145 42h110" stroke="#dceeff" stroke-width="8" stroke-linecap="round"/>',
        "software": '<rect x="680" y="135" width="470" height="370" rx="25" fill="#152e49" stroke="#79d6e6" stroke-width="4"/><rect x="680" y="135" width="470" height="58" rx="22" fill="#244d68"/><circle cx="720" cy="164" r="8" fill="#f6c56c"/><circle cx="747" cy="164" r="8" fill="#85d6c4"/><rect x="720" y="225" width="125" height="235" rx="12" fill="#315a70"/><rect x="870" y="225" width="245" height="95" rx="12" fill="#3b456f"/><rect x="870" y="340" width="112" height="120" rx="12" fill="#286b65"/><rect x="995" y="340" width="120" height="120" rx="12" fill="#775a92"/>',
        "productivity": '<rect x="710" y="135" width="410" height="390" rx="24" fill="#183a3c" stroke="#91dfc3" stroke-width="4"/><rect x="710" y="135" width="410" height="70" rx="20" fill="#285c53"/><path d="M765 115v55m300-55v55" stroke="#f6c56c" stroke-width="12" stroke-linecap="round"/><path d="M755 270h300m-300 75h300m-300 75h300" stroke="#8bcab7" stroke-width="4"/><rect x="755" y="235" width="28" height="28" rx="6" fill="#f6c56c"/><path d="M761 249l7 7 13-17" stroke="#183a3c" stroke-width="4" fill="none"/><rect x="755" y="310" width="28" height="28" rx="6" fill="#f6c56c"/><path d="M761 324l7 7 13-17" stroke="#183a3c" stroke-width="4" fill="none"/>',
        "default": '<path d="M690 500L820 185l95 205 85-145 115 255" fill="none" stroke="#85d6f0" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/><path d="M700 535h440M760 575h320" stroke="#f6c56c" stroke-width="8" stroke-linecap="round" opacity=".8"/><path d="M745 150h250" stroke="#85d6f0" stroke-width="5" opacity=".45"/>',
    }
    return scenes.get(concept, scenes["default"])


def build_html(title: str, kicker: str, seed: str, brief: Optional[dict] = None) -> str:
    """Build an article-aware cover with varied compositions and subject-specific artwork."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    family = _topic_family(title, kicker)
    concept = _visual_concept(title, family, brief)
    bg, accent, pop, ink = PALETTES[family]
    scene = _artwork(concept, accent, pop, ink, "#f8fafc")
    # Four composition families. The title can move, shrink or disappear when the visual carries the story.
    layout = digest[0] % 4
    title_text = (brief or {}).get("cover_title") or title.strip()
    # Covers must identify the article at a glance. Only an explicit brief may suppress the headline.
    show_title = (brief or {}).get("show_title")
    if show_title is None:
        show_title = True
    title_html = html.escape(str(title_text))
    kicker_html = html.escape((kicker or "Guide").strip().upper())
    if layout == 0:
        copy_css = "left:96px;top:72px;bottom:56px;width:480px;justify-content:space-between;text-align:left"
        title_css = f"font-size:{_title_size(len(title_text))}px;max-width:480px"
        scene_transform = "translate(0 0)"
        panel = '<rect x="0" y="0" width="590" height="675" fill="#081321" opacity=".82"/>'
    elif layout == 1:
        copy_css = "left:96px;right:96px;top:64px;bottom:56px;width:auto;justify-content:space-between;text-align:left"
        title_css = f"font-size:{min(62, _title_size(len(title_text)))}px;max-width:690px"
        scene_transform = "translate(0 0) scale(.86) translate(100 55)"
        panel = '<rect x="0" y="0" width="1200" height="675" fill="#071522" opacity=".20"/>'
    elif layout == 2:
        copy_css = "left:96px;right:96px;top:485px;bottom:42px;width:auto;justify-content:flex-end;text-align:left"
        title_css = f"font-size:{min(54, _title_size(len(title_text)))}px;max-width:1050px"
        scene_transform = "translate(0 -30) scale(1.04)"
        panel = '<rect x="0" y="445" width="1200" height="230" fill="#071522" opacity=".88"/>'
    else:
        copy_css = "left:96px;top:68px;bottom:56px;width:390px;justify-content:space-between;text-align:left"
        title_css = f"font-size:{min(54, _title_size(len(title_text)))}px;max-width:390px"
        scene_transform = "translate(80 0) scale(.92)"
        panel = '<path d="M0 0h560v675H0z" fill="#071522" opacity=".86"/>'
    if not show_title:
        title_block = ""
        title_visibility = "display:none"
    else:
        title_block = f'<div class="title">{title_html}</div>'
        title_visibility = ""
    dots = "".join(
        f'<circle cx="{110 + digest[i] % 980}" cy="{80 + digest[i+1] % 500}" r="{3 + digest[i+2] % 8}" fill="{pop}" opacity=".55"/>'
        for i in (0, 3, 6, 9, 12, 15)
    )
    template = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;width:1200px;height:675px;overflow:hidden}
body{font-family:Inter,-apple-system,"Segoe UI",Arial,sans-serif;background:__BG__;color:#f8fafc;position:relative}
.art{position:absolute;inset:0;width:1200px;height:675px}
.copy{position:absolute;__COPY__}
.kicker{font-size:15px;letter-spacing:.16em;font-weight:800;color:__ACCENT__;text-transform:uppercase;text-shadow:0 2px 12px #000}
.title{font-weight:850;line-height:1.02;letter-spacing:-.045em;text-shadow:0 3px 18px rgba(0,0,0,.55);overflow-wrap:break-word;hyphens:auto;__TITLE__}
.rule{width:76px;height:6px;border-radius:9px;background:__POP__;margin-top:16px}
.brand{display:flex;align-items:center;gap:10px;color:#fff;font-size:15px;font-weight:750;letter-spacing:.01em;text-shadow:0 2px 10px #000}
.mark{width:13px;height:13px;border:3px solid __ACCENT__;border-radius:4px;transform:rotate(45deg)}
</style></head><body>
<svg class="art" viewBox="0 0 1200 675" aria-hidden="true">__SCENE__</svg>
<div class="copy"><div><div class="kicker">__KICKER__</div><div class="rule"></div></div>__TITLE_BLOCK__
<div class="brand"><span class="mark"></span><span>Behind the Ordinary</span></div></div></body></html>"""
    values = {
        "__BG__": bg, "__ACCENT__": accent, "__POP__": pop, "__COPY__": copy_css,
        "__TITLE__": title_css,
        "__SCENE__": panel + f'<g transform="{scene_transform}">{scene}</g>' + dots,
        "__KICKER__": kicker_html, "__TITLE_BLOCK__": title_block,
    }
    for key, value in values.items():
        template = template.replace(key, value)
    return template


@dataclass
class FeaturedImage:
    success: bool
    file_path: Optional[Path] = None
    sha256: str = ""
    alt_text: str = ""
    public_url: Optional[str] = None
    error_message: str = ""


def _clean_cover_title(title: str, brief: Optional[dict] = None) -> str:
    """Prefer a concise editorial headline over a keyword-stuffed SEO title."""
    candidate = str((brief or {}).get("cover_title") or title or "").strip()
    candidate = re.split(r"\s+(?:\||｜|—|–)\s+", candidate, maxsplit=1)[0]
    candidate = re.sub(r"^\s*\d{1,3}(?:\s*[.)\-:]\s*|\s+)", "", candidate)
    candidate = re.sub(r"\s+", " ", candidate).strip(" -|")
    return candidate or "Practical Digital Skills"


class FeaturedImageGenerator:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir) / "featured"

    def _render_png(self, page_html: str, out_path: Path) -> None:
        from playwright.sync_api import sync_playwright  # type: ignore

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
                page.set_content(page_html, wait_until="load", timeout=15000)
                page.evaluate("""async () => {
                    await Promise.race([
                        window.__coverLayoutReady || Promise.resolve(),
                        new Promise((resolve) => setTimeout(resolve, 3000))
                    ]);
                }""")
                page.screenshot(path=str(out_path), type="jpeg", quality=92, animations="disabled", timeout=15000)
            finally:
                browser.close()
        # Pillow performs a deterministic local optimisation pass; no remote service is used.
        try:
            from PIL import Image

            optimised = out_path.with_name(out_path.stem + ".optimised.jpg")
            with Image.open(out_path) as image:
                if image.size != (WIDTH, HEIGHT):
                    raise ValueError(f"cover dimensions must be {WIDTH}x{HEIGHT}, got {image.size}")
                image.convert("RGB").save(
                    optimised, format="JPEG", quality=91, optimize=True, progressive=True
                )
            optimised.replace(out_path)
        except ImportError:
            logger.info("Pillow unavailable; keeping the Playwright-rendered JPEG")

    def generate(self, title: str, kicker: str, slug: str, brief: Optional[dict] = None) -> FeaturedImage:
        try:
            safe = re.sub(r"[^a-z0-9\\-]+", "-", slug.lower()).strip("-") or "article"
            self.output_dir.mkdir(parents=True, exist_ok=True)
            path = self.output_dir / f"{safe}.jpg"
            page_html = build_html(title, kicker, seed=safe, brief=brief)
            self._render_png(page_html, path)
            data = path.read_bytes()
            if not data.startswith(JPEG_MAGIC) or len(data) < 2000:
                raise ValueError("rendered file is not a valid JPEG")
            return FeaturedImage(
                success=True, file_path=path, sha256=hashlib.sha256(data).hexdigest(),
                alt_text=(brief or {}).get("alt_text") or f"Editorial cover illustration for: {title.strip()}",
            )
        except Exception as e:
            logger.warning("Featured image not generated: %s", e)
            return FeaturedImage(success=False, error_message=str(e))


def prepare_featured_image(
    enabled: bool,
    dry_run: bool,
    title: str,
    kicker: str,
    slug: str,
    output_dir: str = "output",
    generator: Optional[FeaturedImageGenerator] = None,
    publisher: Optional[Callable[[Path, str, str], Optional[str]]] = None,
    brief: Optional[dict] = None,
) -> Optional[FeaturedImage]:
    """Render the header image and, in live runs only, publish it. Returns None when disabled.

    Dry-runs render to output/featured/ for review but never commit anything to the repository.
    A failure here is never fatal: the article is simply published without a cover image.
    """
    if not enabled:
        return None
    image = (generator or FeaturedImageGenerator(output_dir)).generate(
        title, kicker, slug, brief=brief
    )
    if image.success and not dry_run:
        if publisher is None:
            from src.screenshot_capture import ScreenshotCapture

            publisher = ScreenshotCapture(output_dir=output_dir, repo_assets_dir="assets/covers").publish_to_repo_assets
        try:
            image.public_url = publisher(image.file_path, slug, image.sha256)
        except Exception as e:
            logger.warning(f"Featured image hosting failed: {e}")
            image.public_url = None
    return image
