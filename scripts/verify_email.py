import re
import struct
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class EmailHTMLChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.scripts = 0
        self.tables = 0
        self.presentation_tables = 0
        self.imgs: list[dict[str, str]] = []
        self.pictures = 0
        self.sources: list[dict[str, str]] = []
        self.tags: set[str] = set()
        self.has_role_main = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        self.tags.add(t)
        if attr_map.get("role") == "main" or t == "main":
            self.has_role_main = True
        if t == "script":
            self.scripts += 1
        elif t == "table":
            self.tables += 1
            if attr_map.get("role") == "presentation":
                self.presentation_tables += 1
        elif t == "img":
            self.imgs.append(attr_map)
        elif t == "picture":
            self.pictures += 1
        elif t == "source":
            self.sources.append(attr_map)


def check_file_non_empty(rel: str) -> Path:
    p = ROOT / rel
    assert p.exists(), f"Missing required file: {rel}"
    assert p.stat().st_size > 0, f"Empty file: {rel}"
    return p


def read_png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {path.name}"
    assert data[12:16] == b"IHDR", f"Missing PNG IHDR chunk: {path.name}"
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def parse_gif_metadata(path: Path) -> dict[str, float | int]:
    data = path.read_bytes()
    assert data[:6] in (b"GIF89a", b"GIF87a"), f"Invalid GIF signature: {path.name}"
    width, height = struct.unpack("<HH", data[6:10])

    ns_idx = data.find(b"NETSCAPE2.0\x03\x01")
    assert ns_idx != -1, f"GIF missing NETSCAPE2.0 loop extension block: {path.name}"
    repeat_count = struct.unpack("<H", data[ns_idx + 13 : ns_idx + 15])[0]
    assert repeat_count > 0, f"GIF must use a finite loop count (> 0), found {repeat_count} (infinite)"

    # Parse Graphic Control Extension blocks (0x21 0xF9 0x04) for frame count & exact duration
    delays_cs: list[int] = []
    idx = 0
    while True:
        gce = data.find(b"\x21\xf9\x04", idx)
        if gce == -1 or gce + 7 >= len(data):
            break
        if data[gce + 7] == 0x00:
            delay_cs = struct.unpack("<H", data[gce + 4 : gce + 6])[0]
            delays_cs.append(max(delay_cs, 2))
        idx = gce + 3

    assert len(delays_cs) >= 2, f"GIF expected animated frames, found {len(delays_cs)}"
    single_loop_s = sum(delays_cs) / 100.0
    total_plays = repeat_count + 1
    total_duration_s = single_loop_s * total_plays
    return {
        "width": width,
        "height": height,
        "frames": len(delays_cs),
        "repeat_count": repeat_count,
        "total_plays": total_plays,
        "single_loop_s": single_loop_s,
        "total_duration_s": total_duration_s,
    }


def _srgb_channel(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    r, g, b = rgb
    return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)


def contrast_ratio(fg: tuple[float, float, float], bg: tuple[float, float, float]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def blend_rgba(fg: tuple[int, int, int], alpha: float, bg: tuple[int, int, int]) -> tuple[float, float, float]:
    return (
        fg[0] * alpha + bg[0] * (1.0 - alpha),
        fg[1] * alpha + bg[1] * (1.0 - alpha),
        fg[2] * alpha + bg[2] * (1.0 - alpha),
    )


def hex_to_rgb(code: str) -> tuple[int, int, int]:
    h = code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def main() -> int:
    # 1. Verify required files exist and are non-empty
    required_files = [
        ".nojekyll",
        ".gitignore",
        "index.html",
        "variant-top-logo.html",
        "assets/left-garland-static.png",
        "assets/left-garland-animated.gif",
        "assets/top-garland-mobile.png",
        "assets/snowy-wood-bg.png",
        "assets/agri-experience-logo.png",
        "email-template.html",
        "email-template-top-logo.html",
        "preview-and-copy.html",
        "scripts/build_reference_assets.ps1",
        "scripts/build_helper.py",
        "README.md",
    ]
    for rel in required_files:
        p = check_file_non_empty(rel) if rel != ".nojekyll" else (ROOT / rel)
        assert p.exists(), f"Missing required file: {rel}"
        print(f"OK file: {rel} ({p.stat().st_size:,} bytes)")

    # 2. Verify PNG dimensions
    expected_pngs = {
        "assets/left-garland-static.png": (210, 760),
        "assets/top-garland-mobile.png": (600, 140),
        "assets/snowy-wood-bg.png": (420, 760),
        "assets/agri-experience-logo.png": (157, 86),
    }
    for rel, expected_dim in expected_pngs.items():
        actual_dim = read_png_dimensions(ROOT / rel)
        assert actual_dim == expected_dim, f"{rel} expected {expected_dim}, got {actual_dim}"
        print(f"OK PNG dimensions: {rel} -> {actual_dim[0]}x{actual_dim[1]}")

    # 3. Verify GIF dimensions, NETSCAPE2.0 finite loop, WCAG SC 2.2.2 <= 5s duration, compact size
    gif_path = ROOT / "assets" / "left-garland-animated.gif"
    gif_meta = parse_gif_metadata(gif_path)
    assert (gif_meta["width"], gif_meta["height"]) == (210, 760), (
        f"GIF expected 210x760, got {gif_meta['width']}x{gif_meta['height']}"
    )
    assert gif_meta["total_duration_s"] <= 5.0, (
        f"GIF total animation duration {gif_meta['total_duration_s']:.2f}s exceeds 5.0s WCAG SC 2.2.2 limit"
    )
    assert gif_path.stat().st_size < 900_000, f"GIF size {gif_path.stat().st_size:,} exceeds 900 KB budget"
    print(
        f"OK GIF: {gif_meta['width']}x{gif_meta['height']}, {gif_meta['frames']} frames, "
        f"repeat={gif_meta['repeat_count']} ({gif_meta['total_plays']} plays = {gif_meta['total_duration_s']:.2f}s <= 5.0s)"
    )

    # 4. Parse & verify email-template.html
    email_html = (ROOT / "email-template.html").read_text(encoding="utf-8")
    parser = EmailHTMLChecker()
    parser.feed(email_html)

    assert parser.scripts == 0, f"email-template.html must contain 0 <script> tags, found {parser.scripts}"
    assert parser.tables > 0 and parser.tables == parser.presentation_tables, (
        f"Every layout table must have role='presentation' ({parser.presentation_tables}/{parser.tables})"
    )
    assert parser.has_role_main, "email-template.html missing role='main' landmark"
    assert {"h1", "p"}.issubset(parser.tags), (
        f"Missing semantic h1/p elements in email-template.html (found: {sorted(parser.tags)})"
    )
    pages_base = "https://adundo-maseno.github.io/ae-holiday-card-2026/assets"
    assert parser.pictures >= 1, "Missing <picture> reduced-motion wrapper in email-template.html"
    assert any(
        s.get("media") == "(prefers-reduced-motion: reduce)"
        and s.get("srcset") == f"{pages_base}/left-garland-static.png"
        for s in parser.sources
    ), f"Missing <source srcset='{pages_base}/left-garland-static.png' media='(prefers-reduced-motion: reduce)'>"

    assert len(parser.imgs) == 3, f"Expected 3 <img> tags (mobile top, left garland, logo), found {len(parser.imgs)}"
    expected_srcs = {
        f"{pages_base}/top-garland-mobile.png",
        f"{pages_base}/left-garland-animated.gif",
        f"{pages_base}/agri-experience-logo.png",
    }
    found_srcs = {img.get("src", "") for img in parser.imgs}
    assert found_srcs == expected_srcs, f"Unexpected <img> src set: {found_srcs}"
    for img in parser.imgs:
        assert img.get("alt", "").strip(), f"Image missing non-empty alt text: {img}"
        src = img.get("src", "")
        local_name = src.rsplit("/", 1)[-1]
        assert (ROOT / "assets" / local_name).exists(), f"Hosted asset does not exist locally: assets/{local_name}"
    print(f"OK email HTML structure: 0 scripts, {parser.tables}/{parser.tables} presentation tables, 3 valid HTTPS imgs")

    # Verify index.html & variant-top-logo.html use local relative assets and zero scripts
    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    variant_top_html = (ROOT / "variant-top-logo.html").read_text(encoding="utf-8")
    email_top_html = (ROOT / "email-template-top-logo.html").read_text(encoding="utf-8")
    top_parser = EmailHTMLChecker()
    top_parser.feed(email_top_html)
    assert top_parser.scripts == 0, "email-template-top-logo.html must contain 0 <script> tags"
    assert top_parser.tables > 0 and top_parser.tables == top_parser.presentation_tables, (
        f"email-template-top-logo.html tables must all have role='presentation' ({top_parser.presentation_tables}/{top_parser.tables})"
    )
    assert len(top_parser.imgs) == 3, f"email-template-top-logo.html expected 3 <img> tags, found {len(top_parser.imgs)}"
    assert "header-logo-cell" in email_top_html and "header-logo-cell" in variant_top_html, (
        "Top-logo variant missing header-logo-cell before Happy HOLIDAYS"
    )
    assert "Christmas" not in email_top_html and "Christmas" not in variant_top_html, (
        "Stale 'Christmas' found in top-logo variant"
    )
    assert "<script" not in index_html.lower(), "index.html must contain 0 <script> tags"
    assert "<script" not in variant_top_html.lower(), "variant-top-logo.html must contain 0 <script> tags"
    for local_asset in [
        "assets/top-garland-mobile.png",
        "assets/left-garland-static.png",
        "assets/left-garland-animated.gif",
        "assets/snowy-wood-bg.png",
        "assets/agri-experience-logo.png",
    ]:
        assert local_asset in index_html, f"index.html missing relative asset {local_asset}"

    # Verify email compatibility, VML Outlook bg, corporate logo palette & motion craft tokens
    for token in [
        "<!--[if mso]>",
        "<!--[if !mso]><!-->",
        "<!--[if gte mso 9]>",
        "<v:rect",
        "<v:fill",
        "OfficeDocumentSettings",
        "@media only screen and (max-width: 580px)",
        "backdrop-filter",
        "#4FA85B",
        "#3B8D47",
        "#338140",
        "#2D83A9",
        "#257599",
        "#236E90",
        "#1E5A75",
        "#264A32",
        "#C2DFC8",
        "@keyframes settleIn",
        "prefers-reduced-motion: reduce",
        "cubic-bezier(0.23, 1, 0.32, 1)",
        "rotate(-3.5deg)",
        f"{pages_base}/snowy-wood-bg.png",
        "display: none; max-height: 0; overflow: hidden; mso-hide: all;",
    ]:
        assert token in email_html, f"Missing required CSS/email token in email-template.html: {token!r}"
    assert "View this card in your browser" not in email_html, "Unexpected outer browser bar in email-template.html"
    for landscape_token in ['width="600"', 'width="99" height="360"', 'width="501" height="360"']:
        assert landscape_token in email_html, f"Missing email-body corporate geometry in email-template.html: {landscape_token}"
        assert landscape_token in index_html, f"Missing email-body corporate geometry in index.html: {landscape_token}"
    assert 'width="800" bgcolor' not in email_html, "Legacy 800px card shell still in email-template.html"
    assert 'width="520" bgcolor' not in email_html, "Legacy 520px portrait card shell still in email-template.html"
    assert "#EDF2EC" not in email_html, "Unexpected outer #EDF2EC canvas wrapper in email-template.html"
    for removed in [
        "info@agri-experience.com",
        "+254 (20) 2626888",
        "olive-glass-clay",
        "clay-contact-pill",
    ]:
        assert removed not in email_html, f"Removed contact/legacy artifact still present in email-template.html: {removed!r}"
        assert removed not in index_html, f"Removed contact/legacy artifact still present in index.html: {removed!r}"

    # Anti-AI-slop & forbidden pattern checks
    for forbidden in [
        "transition: all",
        "will-change: all",
        "scale(0)",
    ]:
        assert forbidden not in email_html, f"Forbidden anti-pattern found in email-template.html: {forbidden!r}"

    # Required Agri Experience Limited copy, signature, office closure & website
    for phrase in [
        "Happy",
        "HOLIDAYS",
        "Greetings from Agri Experience Limited!",
        "As the year comes to a close, we want to thank you sincerely for your trust, friendship, and partnership.",
        "May this festive season bring you and your loved ones joy, peace, laughter, and precious moments together.",
        "We look forward to another year of growing together and",
        "making every season count!",
        "With warmest wishes,",
        "Agri Experience Family",
        "Our offices will be closed",
        "Dec 21, 2026",
        "Jan 6, 2027",
        'href="https://www.agri-experience.com"',
    ]:
        assert phrase in email_html, f"Missing required copy in email-template.html: {phrase!r}"

    for stale in [
        "Christmas",
        "Warm Christmas Greetings",
        "We wish you a wonderful Christmas and a New Year",
        "Mulemia Maina",
        "Managing Director",
    ]:
        assert stale not in email_html, f"Stale copy still present in email-template.html: {stale!r}"
        assert stale not in index_html, f"Stale copy still present in index.html: {stale!r}"

    # 5. Programmatic WCAG 2.2 AA contrast verification for Exact Logo Corporate Palette
    card_bg = hex_to_rgb("#FAFAFA")
    contrast_checks = [
        ("Happy script large (#3B8D47 on #FAFAFA)", hex_to_rgb("#3B8D47"), card_bg, 3.0),
        ("HOLIDAYS display large (#2D83A9 on #FAFAFA)", hex_to_rgb("#2D83A9"), card_bg, 3.0),
        ("Sign-off green (#338140 on #FAFAFA)", hex_to_rgb("#338140"), card_bg, 4.5),
        ("Tagline blue (#257599 on #FAFAFA)", hex_to_rgb("#257599"), card_bg, 4.5),
        ("Lead greeting / name (#1E5A75 on #FAFAFA)", hex_to_rgb("#1E5A75"), card_bg, 7.0),
        ("Greeting body (#264A32 on #FAFAFA)", hex_to_rgb("#264A32"), card_bg, 7.0),
        ("Closure heading (#FFFFFF on #338140)", hex_to_rgb("#FFFFFF"), hex_to_rgb("#338140"), 4.5),
        ("Closure dates (#FFFFFF on #236E90)", hex_to_rgb("#FFFFFF"), hex_to_rgb("#236E90"), 4.5),
    ]
    for label, fg, bg, minimum in contrast_checks:
        ratio = contrast_ratio(fg, bg)
        assert ratio >= minimum, f"Contrast failed for {label}: {ratio:.2f}:1 < {minimum}:1"
        print(f"OK contrast: {label} = {ratio:.2f}:1 (>= {minimum}:1)")

    # 6. Verify preview-and-copy.html embedded assets & interactive controls
    helper_html = (ROOT / "preview-and-copy.html").read_text(encoding="utf-8")
    assert "transition: all" not in helper_html, "Forbidden 'transition: all' in preview-and-copy.html"
    assert "scale(0)" not in helper_html, "Forbidden 'scale(0)' in preview-and-copy.html"
    assert not re.search(r"__[A-Z0-9_]+_B64__", helper_html), "Unreplaced base64 placeholder in preview-and-copy.html"

    for b64_const in [
        "LEFT_GARLAND_GIF_B64",
        "LEFT_GARLAND_STATIC_B64",
        "TOP_GARLAND_MOBILE_B64",
        "SNOWY_WOOD_BG_B64",
        "LOGO_B64",
    ]:
        m = re.search(rf'const {b64_const} = "([A-Za-z0-9+/=]+)";', helper_html)
        assert m and len(m.group(1)) > 1000, f"Missing or empty embedded asset {b64_const} in preview-and-copy.html"

    for token in [
        "skip-link",
        'aria-label="Email Card Editor"',
        'aria-label="Live Email Preview"',
        "f-title-line1",
        "f-title-line2",
        "f-greeting",
        "f-signoff",
        "f-sender-name",
        "f-sender-role",
        "f-closure-label",
        "f-closure-dates",
        "f-logo-pos",
        "f-website-url",
        "f-base-url",
        "Desktop (600px)",
        "variant-bottom",
        "variant-top",
        "Greetings from Agri Experience Limited!",
        "Our offices will be closed",
        "Dec 21, 2026",
        "Agri Experience Family",
        "#4FA85B",
        "#2D83A9",
        "https://www.agri-experience.com",
        "https://adundo-maseno.github.io/ae-holiday-card-2026/assets",
        "buildCardOnlyCopyHtml",
        "btn-copy",
        "btn-eml",
        "btn-html",
        "btn-pause",
        "btn-replay",
        "view-desktop",
        "view-mobile",
        "aria-pressed",
        "X-Unsent: 1",
        "cid:left-garland-animated",
        "cid:left-garland-static",
        "cid:top-garland-mobile",
        "cid:snowy-wood-bg",
        "cid:ae-logo",
    ]:
        assert token in helper_html, f"Missing expected feature in preview-and-copy.html: {token!r}"
    assert "Reopening: Thu, Jan 7, 2027" not in email_html, "Unexpected reopening line in email-template.html"
    assert "Reopening: Thu, Jan 7, 2027" not in helper_html, "Unexpected default reopening line in preview-and-copy.html"
    print("OK preview-and-copy.html: all 5 embedded assets & interactive/WCAG controls verified")

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"CHECK FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
