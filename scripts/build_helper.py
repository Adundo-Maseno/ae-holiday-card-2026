import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
LEFT_GARLAND_GIF_PATH = ASSETS_DIR / "left-garland-animated.gif"
LEFT_GARLAND_STATIC_PATH = ASSETS_DIR / "left-garland-static.png"
TOP_GARLAND_MOBILE_PATH = ASSETS_DIR / "top-garland-mobile.png"
SNOWY_WOOD_BG_PATH = ASSETS_DIR / "snowy-wood-bg.png"
LOGO_PATH = ASSETS_DIR / "agri-experience-logo.png"
OUT_PATH = ROOT / "preview-and-copy.html"


def b64_bytes(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Required asset missing: {path}")
    return base64.b64encode(path.read_bytes()).decode("ascii")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Agri Experience Limited — Holiday Email Card Builder</title>
  <style>
    :root {
      --bg: #edf2ec;
      --panel: rgba(255, 255, 255, 0.90);
      --border: rgba(51, 84, 21, 0.16);
      --border-control: #6b7e5e;
      --ink: #163b24;
      --muted: #3d5243;
      --olive: #2a7a3b;
      --olive-dark: #1f602e;
      --crimson: #a62417;
      --teal: #2078a0;
      --soft: #f3f7f2;
      --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      height: 100%;
      font-family: 'Segoe UI', system-ui, -apple-system, Arial, sans-serif;
      color: var(--ink);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
    }
    .skip-link {
      position: absolute;
      left: -9999px;
      top: 8px;
      z-index: 100;
      background: var(--ink);
      color: #ffffff;
      padding: 10px 16px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
    }
    .skip-link:focus {
      left: 12px;
      outline: 2px solid var(--teal);
      outline-offset: 2px;
    }
    .app {
      display: grid;
      grid-template-columns: 396px 1fr;
      min-height: 100vh;
    }
    .sidebar {
      background: #ffffff;
      border-right: 1px solid var(--border);
      padding: 20px 22px 28px;
      overflow-y: auto;
      max-height: 100vh;
    }
    .brand-head {
      padding-bottom: 14px;
      margin-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }
    .brand-head h1 {
      font-family: Georgia, 'Times New Roman', serif;
      font-weight: 400;
      font-size: 20px;
      margin: 0 0 4px;
      color: var(--ink);
    }
    .brand-head p {
      margin: 0;
      font-size: 13px;
      color: var(--muted);
    }
    .section-title {
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.2px;
      color: var(--olive);
      margin: 16px 0 8px;
    }
    .field {
      margin-bottom: 10px;
    }
    .field label {
      display: block;
      font-size: 12px;
      font-weight: 600;
      margin-bottom: 4px;
      color: var(--ink);
    }
    .field input, .field textarea, .field select {
      width: 100%;
      min-height: 44px;
      padding: 10px 12px;
      font-size: 14px;
      font-family: inherit;
      border: 1.5px solid var(--border-control);
      border-radius: 10px;
      background: #fcfefd;
      color: var(--ink);
      transition: border-color 160ms var(--ease-out), background-color 160ms var(--ease-out);
    }
    .field input::placeholder, .field textarea::placeholder {
      color: #4b6358;
      opacity: 1;
    }
    .field input:focus-visible, .field textarea:focus-visible, .field select:focus-visible {
      outline: 2px solid var(--teal);
      outline-offset: 2px;
      border-color: var(--teal);
      background: #ffffff;
    }
    .field textarea {
      resize: vertical;
      min-height: 164px;
      line-height: 1.45;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }
    .grid-contact {
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 8px;
    }
    .actions {
      margin-top: 16px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .btn {
      appearance: none;
      min-height: 44px;
      border: 1.5px solid transparent;
      border-radius: 999px;
      padding: 10px 16px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      transition: transform 160ms var(--ease-out), background-color 160ms var(--ease-out), box-shadow 160ms var(--ease-out);
    }
    .btn:active { transform: scale(0.97); }
    .btn:focus-visible {
      outline: 2px solid var(--teal);
      outline-offset: 2px;
    }
    .btn-primary {
      background: var(--olive);
      color: #ffffff;
      box-shadow: 0 6px 14px rgba(51, 84, 21, 0.18);
    }
    .btn-secondary {
      background: var(--teal);
      color: #ffffff;
      box-shadow: 0 6px 14px rgba(27, 95, 122, 0.18);
    }
    .btn-outline {
      background: var(--soft);
      color: var(--ink);
      border-color: var(--border-control);
    }
    @media (hover: hover) and (pointer: fine) {
      .btn-primary:hover { background: var(--olive-dark); transform: translateY(-1px); }
      .btn-secondary:hover { background: #144b61; transform: translateY(-1px); }
      .btn-outline:hover { background: #e5efe4; transform: translateY(-1px); }
    }
    .status {
      min-height: 20px;
      font-size: 12px;
      font-weight: 600;
      color: var(--ink);
      margin-top: 2px;
    }
    .hint {
      font-size: 12px;
      line-height: 1.5;
      color: var(--muted);
      background: var(--soft);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 12px;
      margin-top: 10px;
    }
    .main {
      display: flex;
      flex-direction: column;
      min-width: 0;
      background:
        radial-gradient(circle at 14% 12%, rgba(212, 232, 214, 0.58) 0%, rgba(212, 232, 214, 0) 46%),
        radial-gradient(circle at 86% 82%, rgba(206, 224, 236, 0.48) 0%, rgba(206, 224, 236, 0) 48%),
        var(--bg);
    }
    .toolbar {
      background: rgba(255, 255, 255, 0.88);
      -webkit-backdrop-filter: blur(12px);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }
    .toolbar-left {
      margin: 0;
      font-size: 13px;
      font-weight: 600;
      color: var(--muted);
    }
    .toolbar-controls {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .replay-btn {
      min-height: 44px;
      padding: 10px 16px;
      border-radius: 999px;
      border: 1.5px solid var(--border-control);
      background: #ffffff;
      color: var(--ink);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 160ms var(--ease-out), background-color 160ms var(--ease-out), border-color 160ms var(--ease-out);
    }
    .replay-btn:active { transform: scale(0.97); }
    .replay-btn:focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }
    .replay-btn[aria-pressed="true"] {
      background: var(--soft);
      border-color: var(--olive);
      color: var(--olive-dark);
    }
    @media (hover: hover) and (pointer: fine) {
      .replay-btn:hover { background: var(--soft); transform: translateY(-1px); }
    }
    .toggle-group {
      display: inline-flex;
      background: var(--soft);
      border: 1.5px solid var(--border-control);
      border-radius: 999px;
      padding: 3px;
      gap: 4px;
    }
    .toggle-btn {
      border: 0;
      background: transparent;
      min-height: 44px;
      padding: 10px 16px;
      font-size: 12px;
      font-weight: 600;
      border-radius: 999px;
      color: var(--muted);
      cursor: pointer;
      transition: background-color 160ms var(--ease-out), color 160ms var(--ease-out), transform 140ms var(--ease-out);
    }
    .toggle-btn:active { transform: scale(0.97); }
    .toggle-btn:focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }
    .toggle-btn.active {
      background: var(--ink);
      color: #ffffff;
    }
    .preview-stage {
      flex: 1;
      padding: 20px 24px 28px;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      overflow: auto;
    }
    .preview-frame {
      border: 1.5px solid rgba(255, 255, 255, 0.90);
      border-radius: 22px;
      background: #ffffff;
      box-shadow: 0 20px 44px rgba(20, 75, 102, 0.14);
      width: 640px;
      max-width: 100%;
      height: 430px;
    }
    .preview-frame.mobile {
      width: 375px;
      max-width: 100%;
      height: 820px;
    }
    @media (prefers-reduced-motion: reduce) {
      .btn, .replay-btn, .toggle-btn, .field input, .field textarea {
        transition: none !important;
      }
      .btn:active, .btn-primary:hover, .btn-secondary:hover, .btn-outline:hover,
      .replay-btn:active, .replay-btn:hover, .toggle-btn:active {
        transform: none !important;
      }
    }
    @media (max-width: 980px) {
      .app { grid-template-columns: 1fr; }
      .sidebar { max-height: none; border-right: 0; border-bottom: 1px solid var(--border); }
      .preview-frame { width: 100%; }
    }
  </style>
</head>
<body>
  <a class="skip-link" href="#main-preview">Skip to preview</a>
  <div class="app">
    <section class="sidebar" aria-label="Email Card Editor">
      <div class="brand-head">
        <h1>Agri Experience Limited</h1>
        <p>Holiday Email Card Builder</p>
      </div>

      <h2 class="section-title">Display Title &amp; Greeting</h2>
      <div class="grid-2">
        <div class="field">
          <label for="f-title-line1">Display Title Line 1</label>
          <input id="f-title-line1" type="text" value="Happy" />
        </div>
        <div class="field">
          <label for="f-title-line2">Display Title Line 2</label>
          <input id="f-title-line2" type="text" value="HOLIDAYS" />
        </div>
      </div>
      <div class="field">
        <label for="f-greeting">Greeting Message (Separate paragraphs with blank lines)</label>
        <textarea id="f-greeting" rows="8">Greetings from Agri Experience Limited!

As the year comes to a close, we want to thank you sincerely for your trust, friendship, and partnership. We truly value the journey we have shared and the relationships we continue to build.

May this festive season bring you and your loved ones joy, peace, laughter, and precious moments together.

We look forward to another year of growing together and making every season count!</textarea>
      </div>
      <div class="field">
        <label for="f-signoff">Sign-off Line</label>
        <input id="f-signoff" type="text" value="With warmest wishes," />
      </div>
      <div class="grid-2">
        <div class="field">
          <label for="f-sender-name">Sender Name</label>
          <input id="f-sender-name" type="text" value="Agri Experience Family" />
        </div>
        <div class="field">
          <label for="f-sender-role">Sender Role / Title</label>
          <input id="f-sender-role" type="text" value="" />
        </div>
      </div>

      <h2 class="section-title">Office Closure Notice</h2>
      <div class="grid-2">
        <div class="field">
          <label for="f-closure-label">Closure Heading</label>
          <input id="f-closure-label" type="text" value="Our offices will be closed" />
        </div>
        <div class="field">
          <label for="f-closure-dates">Closure Dates</label>
          <input id="f-closure-dates" type="text" value="Dec 21, 2026 – Jan 6, 2027" />
        </div>
      </div>

      <h2 class="section-title">Logo Placement &amp; Hosted Assets</h2>
      <div class="field">
        <label for="f-logo-pos">Card Layout Variant</label>
        <select id="f-logo-pos">
          <option value="bottom" selected>Logo at Bottom (Default)</option>
          <option value="top">Logo Before Happy Holidays</option>
        </select>
      </div>
      <div class="field">
        <label for="f-website-url">Website URL (opens when clicking logo)</label>
        <input id="f-website-url" type="url" value="https://www.agri-experience.com" />
      </div>

      <div class="field">
        <label for="f-base-url">Hosted Assets Folder HTTPS URL</label>
        <input id="f-base-url" type="url" value="https://adundo-maseno.github.io/ae-holiday-card-2026/assets" placeholder="https://adundo-maseno.github.io/ae-holiday-card-2026/assets" />
      </div>

      <div class="actions">
        <button id="btn-copy" class="btn btn-primary" type="button">Copy Email Body (Outlook / Gmail)</button>
        <button id="btn-eml" class="btn btn-secondary" type="button">Download .eml Draft (Outlook Ready)</button>
        <button id="btn-html" class="btn btn-outline" type="button">Download Standalone HTML Template</button>
        <div id="status" class="status" role="status" aria-live="polite" aria-atomic="true"></div>
      </div>

      <div class="hint">
        <strong>Outlook Desktop:</strong> Click <em>Download .eml Draft</em> and double-click the file to open a ready-to-send draft with embedded garland, snowy wood, and logo assets (<code>cid:</code>).<br />
        <strong>Gmail / Webmail:</strong> Click <em>Copy Email Body</em> and paste (<code>Ctrl+V</code>) directly into your compose window.
      </div>
    </section>

    <main id="main-preview" class="main" aria-label="Live Email Preview" tabindex="-1">
      <div class="toolbar">
        <h2 class="toolbar-left">Live Email Body Preview (Agri Experience Corporate Theme)</h2>
        <div class="toolbar-controls">
          <div class="toggle-group" role="group" aria-label="Card Variant Toggle">
            <button id="variant-bottom" class="toggle-btn active" type="button" aria-pressed="true">Variant 1: Logo at Bottom</button>
            <button id="variant-top" class="toggle-btn" type="button" aria-pressed="false">Variant 2: Logo Before Happy Holidays</button>
          </div>
          <div class="toggle-group" role="group" aria-label="Viewport Toggle">
            <button id="view-desktop" class="toggle-btn active" type="button" aria-pressed="true">Desktop (600px)</button>
            <button id="view-mobile" class="toggle-btn" type="button" aria-pressed="false">Mobile (375px)</button>
          </div>
          <button id="btn-pause" class="replay-btn" type="button" aria-pressed="false">Pause Animation</button>
          <button id="btn-replay" class="replay-btn" type="button">Replay Entrance</button>
        </div>
      </div>
      <div class="preview-stage">
        <iframe id="preview-frame" class="preview-frame" title="Email Card Preview"></iframe>
      </div>
    </main>
  </div>

  <script>
    const LEFT_GARLAND_GIF_B64 = "__LEFT_GARLAND_GIF_B64__";
    const LEFT_GARLAND_STATIC_B64 = "__LEFT_GARLAND_STATIC_B64__";
    const TOP_GARLAND_MOBILE_B64 = "__TOP_GARLAND_MOBILE_B64__";
    const SNOWY_WOOD_BG_B64 = "__SNOWY_WOOD_BG_B64__";
    const LOGO_B64 = "__LOGO_B64__";

    const LEFT_GARLAND_GIF_URI = "data:image/gif;base64," + LEFT_GARLAND_GIF_B64;
    const LEFT_GARLAND_STATIC_URI = "data:image/png;base64," + LEFT_GARLAND_STATIC_B64;
    const TOP_GARLAND_MOBILE_URI = "data:image/png;base64," + TOP_GARLAND_MOBILE_B64;
    const SNOWY_WOOD_BG_URI = "data:image/png;base64," + SNOWY_WOOD_BG_B64;
    const LOGO_DATA_URI = "data:image/png;base64," + LOGO_B64;

    const DEFAULT_BASE_URL = "https://adundo-maseno.github.io/ae-holiday-card-2026/assets";
    const DEFAULT_WEB_VIEW_URL = "https://adundo-maseno.github.io/ae-holiday-card-2026/";
    const REDUCED_MOTION_MQ = window.matchMedia("(prefers-reduced-motion: reduce)");
    let animationPaused = REDUCED_MOTION_MQ.matches;

    function escHtml(str) {
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function escCssUrl(str) {
      return String(str).replace(/['"\\()\r\n]/g, encodeURIComponent);
    }

    function formatGreetingParagraphs(str, isInline) {
      const paras = String(str)
        .split(/\r?\n+/)
        .map((s) => s.trim())
        .filter(Boolean);
      const fontStack = isInline
        ? "'Segoe UI', Arial, Helvetica, sans-serif"
        : "'Plus Jakarta Sans', 'Segoe UI', Arial, Helvetica, sans-serif";
      if (!paras.length) return "";
      return paras
        .map((p, idx) => {
          const isLead = paras.length > 1 && idx === 0;
          const isLast = idx === paras.length - 1;
          if (isLead) {
            const cls = isInline ? "" : ' class="greeting-lead"';
            return `<p${cls} style="margin: 0 0 6px 0; font-family: ${fontStack}; font-size: 13px; line-height: 18px; font-weight: 700; color: #1E5A75; text-align: center;">${escHtml(p)}</p>`;
          }
          const cls = isInline ? "" : ' class="greeting-copy"';
          const mb = isLast ? "10px" : "5px";
          const bodyHtml = escHtml(p)
            .replace(
              /Agri Experience Limited/g,
              '<strong style="font-weight: 700; color: #1E5A75;">Agri Experience Limited</strong>'
            )
            .replace(
              /(making every season count!)/gi,
              '<strong style="font-weight: 600; color: #257599;">$1</strong>'
            );
          return `<p${cls} style="margin: 0 0 ${mb} 0; font-family: ${fontStack}; font-size: 12px; line-height: 16.5px; font-weight: 400; color: #264A32; text-align: justify;">${bodyHtml}</p>`;
        })
        .join("\n                      ");
    }

    function getFields() {
      const val = (id) => document.getElementById(id).value.trim();
      return {
        titleLine1: val("f-title-line1"),
        titleLine2: val("f-title-line2"),
        greeting: val("f-greeting"),
        signoff: val("f-signoff"),
        senderName: val("f-sender-name"),
        senderRole: val("f-sender-role"),
        closureLabel: val("f-closure-label"),
        closureDates: val("f-closure-dates"),
        logoPos: val("f-logo-pos") || "bottom",
        websiteUrl: val("f-website-url") || "https://www.agri-experience.com",
        baseUrl: val("f-base-url").replace(/\/+$/, "")
      };
    }

    function resolveAssets(baseUrl, mode) {
      if (mode === "eml") {
        return {
          garlandStatic: "cid:left-garland-static",
          garlandMain: animationPaused ? "cid:left-garland-static" : "cid:left-garland-animated",
          topMobile: "cid:top-garland-mobile",
          snowyBg: "cid:snowy-wood-bg",
          logo: "cid:ae-logo"
        };
      }
      if (mode === "preview" && (!baseUrl || baseUrl === DEFAULT_BASE_URL)) {
        return {
          garlandStatic: LEFT_GARLAND_STATIC_URI,
          garlandMain: animationPaused ? LEFT_GARLAND_STATIC_URI : LEFT_GARLAND_GIF_URI,
          topMobile: TOP_GARLAND_MOBILE_URI,
          snowyBg: SNOWY_WOOD_BG_URI,
          logo: LOGO_DATA_URI
        };
      }
      if (baseUrl) {
        return {
          garlandStatic: baseUrl + "/left-garland-static.png",
          garlandMain: baseUrl + "/" + (animationPaused ? "left-garland-static.png" : "left-garland-animated.gif"),
          topMobile: baseUrl + "/top-garland-mobile.png",
          snowyBg: baseUrl + "/snowy-wood-bg.png",
          logo: baseUrl + "/agri-experience-logo.png"
        };
      }
      if (mode === "html") {
        return {
          garlandStatic: "assets/left-garland-static.png",
          garlandMain: animationPaused ? "assets/left-garland-static.png" : "assets/left-garland-animated.gif",
          topMobile: "assets/top-garland-mobile.png",
          snowyBg: "assets/snowy-wood-bg.png",
          logo: "assets/agri-experience-logo.png"
        };
      }
      return {
        garlandStatic: LEFT_GARLAND_STATIC_URI,
        garlandMain: animationPaused ? LEFT_GARLAND_STATIC_URI : LEFT_GARLAND_GIF_URI,
        topMobile: TOP_GARLAND_MOBILE_URI,
        snowyBg: SNOWY_WOOD_BG_URI,
        logo: LOGO_DATA_URI
      };
    }

    function buildEmailStyles(assets, disableMotion) {
      const pauseOverride = disableMotion ? `
    .anim-card, .anim-logo, .anim-title, .anim-message, .anim-signature {
      animation: none !important;
      opacity: 1 !important;
      transform: none !important;
    }` : "";

      return `
    :root {
      color-scheme: light;
      supported-color-schemes: light;
    }
    html, body {
      margin: 0 auto !important;
      padding: 0 !important;
      height: 100% !important;
      width: 100% !important;
      background-color: #FFFFFF;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
      -webkit-text-size-adjust: 100%;
      -ms-text-size-adjust: 100%;
    }
    * {
      -ms-text-size-adjust: 100%;
      -webkit-text-size-adjust: 100%;
    }
    table, td {
      mso-table-lspace: 0pt !important;
      mso-table-rspace: 0pt !important;
      border-collapse: collapse;
    }
    img {
      -ms-interpolation-mode: bicubic;
      border: 0;
      outline: none;
      text-decoration: none;
      display: block;
    }
    a[x-apple-data-detectors],
    u + #body a,
    #MessageViewBody a {
      color: inherit !important;
      text-decoration: none !important;
      font-size: inherit !important;
      font-family: inherit !important;
      font-weight: inherit !important;
      line-height: inherit !important;
    }
    .glass-card {
      background-color: #FAFAFA;
      -webkit-backdrop-filter: blur(16px) saturate(125%);
      backdrop-filter: blur(16px) saturate(125%);
      border: 1px solid #B7D2C6 !important;
      border-radius: 22px !important;
      box-shadow:
        0 18px 40px rgba(20, 75, 102, 0.12),
        0 4px 12px rgba(42, 122, 59, 0.07);
      overflow: hidden;
    }
    .desktop-garland-col {
      background-color: #FAFAFA;
      background-image: url('${escCssUrl(assets.garlandStatic)}');
      background-size: cover;
      background-position: left bottom;
      background-repeat: no-repeat;
    }
    .garland-img {
      width: 99px;
      height: 360px;
      display: block;
      object-fit: cover;
      object-position: left center;
    }
    .snowy-content-col {
      background-color: #FAFAFA;
      background-image: url('${escCssUrl(assets.snowyBg)}');
      background-size: cover;
      background-position: right top;
      background-repeat: no-repeat;
    }
    .mobile-garland-row {
      display: none;
      mso-hide: all;
    }
    .mobile-garland-cell {
      display: none;
      max-height: 0;
      overflow: hidden;
      mso-hide: all;
    }
    .happy-script {
      font-family: 'Satisfy', 'Brush Script MT', 'Segoe Script', Georgia, cursive;
      font-size: 35px;
      line-height: 39px;
      font-weight: 400;
      color: #3B8D47;
      letter-spacing: 0.4px;
      display: inline-block;
      vertical-align: baseline;
      margin-right: 6px;
    }
    .holidays-display {
      font-family: 'Montserrat', 'Arial Black', Impact, 'Segoe UI', sans-serif;
      font-size: 24px;
      line-height: 28px;
      font-weight: 900;
      color: #2D83A9;
      letter-spacing: 0.5px;
      display: inline-block;
      vertical-align: baseline;
      -webkit-transform: rotate(-3.5deg);
      transform: rotate(-3.5deg);
      transform-origin: center center;
      text-shadow: 0 2px 6px rgba(45, 131, 169, 0.14);
    }
    .greeting-lead {
      text-wrap: pretty;
    }
    .logo-link {
      display: inline-block;
      text-decoration: none;
      border: 0;
      border-radius: 10px;
    }
    .logo-link:focus-visible {
      outline: 2px solid #2D83A9;
      outline-offset: 4px;
      border-radius: 10px;
    }
    @keyframes settleIn {
      0% {
        opacity: 0;
        transform: translateY(10px) scale(0.985);
      }
      100% {
        opacity: 1;
        transform: none;
      }
    }
    .anim-card {
      animation: settleIn 420ms cubic-bezier(0.23, 1, 0.32, 1) backwards;
    }
    .anim-logo {
      animation: settleIn 420ms cubic-bezier(0.23, 1, 0.32, 1) 60ms backwards;
    }
    .anim-title {
      animation: settleIn 420ms cubic-bezier(0.23, 1, 0.32, 1) 100ms backwards;
    }
    .anim-message {
      animation: settleIn 420ms cubic-bezier(0.23, 1, 0.32, 1) 150ms backwards;
    }
    .anim-signature {
      animation: settleIn 420ms cubic-bezier(0.23, 1, 0.32, 1) 210ms backwards;
    }
    @media (prefers-reduced-motion: reduce) {
      .anim-card,
      .anim-logo,
      .anim-title,
      .anim-message,
      .anim-signature {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
      }
    }
    @media only screen and (max-width: 580px) {
      .outer-pad {
        padding: 10px 8px 16px 8px !important;
      }
      .email-container {
        width: 100% !important;
        max-width: 100% !important;
        border-radius: 18px !important;
      }
      .desktop-garland-col {
        display: none !important;
        width: 0 !important;
        min-width: 0 !important;
        max-width: 0 !important;
        max-height: 0 !important;
        overflow: hidden !important;
        padding: 0 !important;
      }
      .mobile-garland-row {
        display: table-row !important;
      }
      .mobile-garland-cell {
        display: table-cell !important;
        width: 100% !important;
        max-height: none !important;
        overflow: visible !important;
        padding: 0 !important;
      }
      .mobile-garland-img {
        display: block !important;
        width: 100% !important;
        height: auto !important;
      }
      .snowy-content-col {
        display: table-cell !important;
        width: 100% !important;
        max-width: 100% !important;
        height: auto !important;
        padding: 0 !important;
        box-sizing: border-box !important;
      }
      .snowy-inner-table {
        height: auto !important;
      }
      .snowy-inner-pad {
        height: auto !important;
        padding: 16px 18px 22px 18px !important;
      }
      .closing-row-pad {
        padding: 0 !important;
      }
      .header-logo-cell img {
        width: 76px !important;
        height: auto !important;
      }
      .header-sep-cell {
        padding: 0 9px !important;
      }
      .closing-sig-cell,
      .closing-box-cell {
        display: block !important;
        width: 100% !important;
        text-align: center !important;
        padding: 0 !important;
      }
      .closing-sig-inner {
        border-left: 0 !important;
        padding-left: 0 !important;
      }
      .closing-sig-cell td {
        text-align: center !important;
      }
      .closing-box-cell {
        padding-top: 12px !important;
      }
      .closure-box {
        margin: 0 auto !important;
      }
      .footer-logo-cell img {
        width: 80px !important;
        height: auto !important;
      }
      .happy-script {
        font-size: 29px !important;
        line-height: 33px !important;
      }
      .holidays-display {
        font-size: 20px !important;
        line-height: 24px !important;
      }
      .greeting-cell {
        padding: 0 4px !important;
      }
      .greeting-lead {
        font-size: 13.5px !important;
        line-height: 19px !important;
      }
      .greeting-copy {
        font-size: 12.5px !important;
        line-height: 18px !important;
      }
    }${pauseOverride}`;
    }

    function buildClosingRow(data, isInline) {
      const signoff = data.signoff || "";
      const senderName = data.senderName || "";
      const senderRole = data.senderRole || "";
      const closureLabel = data.closureLabel || "";
      const closureDates = data.closureDates || "";
      const hasSig = Boolean(signoff || senderName || senderRole);
      const hasClosure = Boolean(closureLabel || closureDates);
      if (!hasSig && !hasClosure) return "";

      const fontStack = isInline
        ? "'Segoe UI', Arial, Helvetica, sans-serif"
        : "'Plus Jakarta Sans', 'Segoe UI', Arial, Helvetica, sans-serif";
      const sigAlign = hasClosure ? "left" : "center";

      const sigRows = [];
      if (signoff) {
        sigRows.push(`<tr><td align="${sigAlign}" style="font-family: ${fontStack}; font-size: 11.5px; line-height: 15px; font-style: italic; font-weight: 400; color: #338140; text-align: ${sigAlign};">${escHtml(signoff)}</td></tr>`);
      }
      if (senderName) {
        sigRows.push(`<tr><td align="${sigAlign}" style="padding-top: 2px; font-family: ${fontStack}; font-size: 13.5px; line-height: 18px; font-weight: 700; color: #1E5A75; text-align: ${sigAlign};">${escHtml(senderName)}</td></tr>`);
      }
      if (senderRole) {
        sigRows.push(`<tr><td align="${sigAlign}" style="font-family: ${fontStack}; font-size: 11px; line-height: 15px; font-weight: 600; color: #257599; text-align: ${sigAlign};">${escHtml(senderRole)}</td></tr>`);
      }

      const animClass = isInline ? "" : " anim-signature";
      const rowPadClass = isInline ? "" : ' class="closing-row-pad"';
      const sigCellClass = isInline ? "" : ` class="closing-sig-cell${animClass}"`;
      const sigInnerClass = isInline ? "" : ' class="closing-sig-inner"';
      const boxCellClass = isInline ? "" : ` class="closing-box-cell${animClass}"`;
      const boxClass = isInline ? "" : ' class="closure-box"';

      const sigContent = hasClosure
        ? `<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">
                                    <tr>
                                      <td align="left"${sigInnerClass} style="border-left: 2.5px solid #4FA85B; padding: 1px 0 1px 10px;">
                                        <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">
                                          ${sigRows.join("\n                                          ")}
                                        </table>
                                      </td>
                                    </tr>
                                  </table>`
        : `<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">
                                    ${sigRows.join("\n                                    ")}
                                  </table>`;

      const sigCell = hasSig
        ? `<td valign="middle" align="${sigAlign}"${sigCellClass} style="padding: ${hasClosure ? "0 10px 0 0" : "0"}; vertical-align: middle;">
                                  ${sigContent}
                                </td>`
        : "";

      const labelStyle = `margin: 0 0 3px 0; font-family: ${fontStack}; font-size: 10px; line-height: 14px; font-weight: 600; letter-spacing: 0.7px; text-transform: uppercase; color: #FFFFFF; text-align: center;`;

      const boxAlign = hasSig ? "right" : "center";
      const boxMargin = hasSig ? "margin-left: auto;" : "margin: 0 auto;";
      const boxCell = hasClosure
        ? `<td valign="middle" align="${boxAlign}"${boxCellClass} style="padding: 0; vertical-align: middle;">
                                  <table role="presentation" cellpadding="0" cellspacing="0" border="0"${boxClass} style="${boxMargin} border-collapse: separate; border-spacing: 0;">
                                    <tr>
                                      <td align="center" bgcolor="#236E90" style="background-color: #236E90; background-image: linear-gradient(135deg, #338140 0%, #236E90 100%); border: 1px solid #2D83A9; border-radius: 12px; box-shadow: 0 6px 14px rgba(45, 131, 169, 0.18); padding: 8px 15px; text-align: center;">
                                        ${closureLabel ? `<p style="${labelStyle}">${escHtml(closureLabel)}</p>` : ""}
                                        ${closureDates ? `<p style="margin: 0; font-family: ${fontStack}; font-size: 12px; line-height: 16px; font-weight: 700; color: #FFFFFF; letter-spacing: 0.2px; white-space: nowrap; text-align: center;">${escHtml(closureDates)}</p>` : ""}
                                      </td>
                                    </tr>
                                  </table>
                                </td>`
        : "";

      return `
                        <tr>
                          <td align="center"${rowPadClass} style="padding: ${hasSig && hasClosure ? "0 14px" : "0"};">
                            <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">
                              <tr>
                                ${sigCell}
                                ${boxCell}
                              </tr>
                            </table>
                          </td>
                        </tr>`;
    }

    function buildEmailBodyInner(data, assets) {
      const preheaderTitle = (data.titleLine1 + " " + data.titleLine2).trim();
      const rawSite = (data.websiteUrl || "https://www.agri-experience.com").trim();
      const siteHref = /^https?:\/\//i.test(rawSite) ? rawSite : "https://" + rawSite;
      const isTopLogo = data.logoPos === "top";
      const headerRow = isTopLogo
        ? `                  <tr>
                    <td align="center" style="padding: 0 0 10px 0;">
                      <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin: 0 auto;">
                        <tr>
                          <td valign="middle" align="left" class="header-logo-cell anim-logo" style="padding: 0;">
                            <a href="${escHtml(siteHref)}" target="_blank" rel="noopener noreferrer" aria-label="Visit Agri Experience Limited website" class="logo-link" style="display: inline-block; text-decoration: none; border: 0;">
                              <img src="${escHtml(assets.logo)}" width="90" height="49" alt="Agri Experience Limited — making every season count" class="brand-logo" style="width: 90px; height: 49px; display: block; border: 0; color: #338140; font-family: Georgia, 'Times New Roman', serif; font-size: 12px; font-weight: bold;" />
                            </a>
                          </td>
                          <td valign="middle" align="center" class="header-sep-cell" style="padding: 0 14px;">
                            <div style="width: 1px; height: 28px; background-color: rgba(45, 131, 169, 0.28); font-size: 0; line-height: 0;">&nbsp;</div>
                          </td>
                          <td valign="middle" align="left" class="header-title-cell anim-title" style="padding: 2px 0 0 0;">
                            <h1 style="margin: 0; padding: 0; text-align: left; font-weight: normal; white-space: nowrap;">
                              <span class="happy-script" style="font-family: 'Satisfy', 'Brush Script MT', 'Segoe Script', Georgia, cursive; font-size: 35px; line-height: 39px; font-weight: 400; color: #3B8D47; display: inline-block; vertical-align: baseline; margin-right: 6px;">${escHtml(data.titleLine1)}</span>
                              <span class="holidays-display" style="font-family: 'Montserrat', 'Arial Black', Impact, 'Segoe UI', sans-serif; font-size: 24px; line-height: 28px; font-weight: 900; color: #2D83A9; letter-spacing: 0.5px; display: inline-block; vertical-align: baseline;">${escHtml(data.titleLine2)}</span>
                            </h1>
                          </td>
                        </tr>
                      </table>
                    </td>
                  </tr>`
        : `                  <tr>
                    <td align="center" class="header-title-cell anim-title" style="padding: 0 0 7px 0;">
                      <h1 style="margin: 0; padding: 0; text-align: center; font-weight: normal; white-space: nowrap;">
                        <span class="happy-script" style="font-family: 'Satisfy', 'Brush Script MT', 'Segoe Script', Georgia, cursive; font-size: 35px; line-height: 39px; font-weight: 400; color: #3B8D47; display: inline-block; vertical-align: baseline; margin-right: 6px;">${escHtml(data.titleLine1)}</span>
                        <span class="holidays-display" style="font-family: 'Montserrat', 'Arial Black', Impact, 'Segoe UI', sans-serif; font-size: 24px; line-height: 28px; font-weight: 900; color: #2D83A9; letter-spacing: 0.5px; display: inline-block; vertical-align: baseline;">${escHtml(data.titleLine2)}</span>
                      </h1>
                    </td>
                  </tr>`;
      const footerLogoRow = isTopLogo
        ? ""
        : `                  <tr>
                    <td align="center" class="footer-logo-cell anim-logo" style="padding: 8px 0 0 0;">
                      <a href="${escHtml(siteHref)}" target="_blank" rel="noopener noreferrer" aria-label="Visit Agri Experience Limited website" class="logo-link" style="display: inline-block; text-decoration: none; border: 0;">
                        <img src="${escHtml(assets.logo)}" width="84" height="46" alt="Agri Experience Limited — making every season count" class="brand-logo" style="width: 84px; height: 46px; display: block; border: 0; color: #338140; font-family: Georgia, 'Times New Roman', serif; font-size: 12px; font-weight: bold;" />
                      </a>
                    </td>
                  </tr>`;
      return `
  <div style="display: none; font-size: 1px; line-height: 1px; max-height: 0px; max-width: 0px; opacity: 0; overflow: hidden; mso-hide: all; font-family: 'Plus Jakarta Sans', 'Segoe UI', Arial, sans-serif;">
    Greetings from Agri Experience Limited! (${escHtml(preheaderTitle)}) May this festive season bring you and your loved ones joy, peace, laughter, and precious moments together.
    &zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;
  </div>
  <div role="main">
    <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" style="width: 100%; background-color: #FFFFFF; margin: 0; padding: 0;">
      <tr>
        <td align="center" valign="top" class="outer-pad" style="padding: 14px 10px 20px 10px;">
          <!--[if mso]>
          <table role="presentation" align="center" border="0" cellspacing="0" cellpadding="0" width="600">
          <tr>
          <td align="center" valign="top" width="600">
          <![endif]-->

          <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="600" bgcolor="#FAFAFA" class="email-container glass-card anim-card" style="width: 100%; max-width: 600px; margin: 0 auto; background-color: #FAFAFA; border: 1px solid #C2DFC8; border-radius: 22px; overflow: hidden; box-shadow: 0 18px 40px rgba(45, 131, 169, 0.12);">

            <!--[if !mso]><!-->
            <tr class="mobile-garland-row" style="display: none; max-height: 0; overflow: hidden; mso-hide: all;">
              <td colspan="2" align="center" valign="top" bgcolor="#FAFAFA" class="mobile-garland-cell" style="display: none; max-height: 0; overflow: hidden; mso-hide: all; background-color: #FAFAFA; padding: 0; margin: 0; line-height: 0; font-size: 0;">
                <img src="${escHtml(assets.topMobile)}" width="600" height="140" alt="Festive evergreen pine branches decorated with pinecones, red berries, silver baubles, and crimson ornaments" class="mobile-garland-img" style="width: 100%; max-width: 580px; height: auto; display: block; border: 0;" />
              </td>
            </tr>
            <!--<![endif]-->

            <tr>
              <td width="99" valign="top" align="left" bgcolor="#FAFAFA" class="desktop-garland-col" style="width: 99px; min-width: 99px; max-width: 99px; padding: 0; margin: 0; font-size: 0; line-height: 0; background-color: #FAFAFA;">
                <picture>
                  <source srcset="${escHtml(assets.garlandStatic)}" media="(prefers-reduced-motion: reduce)" />
                  <img src="${escHtml(assets.garlandMain)}" width="99" height="360" alt="Festive evergreen pine garland with pinecones, red berries, glittering silver baubles, and glossy crimson ornaments" class="garland-img" style="width: 99px; height: 360px; display: block; border: 0; color: #338140; font-family: 'Segoe UI', Arial, sans-serif; font-size: 13px; line-height: 18px;" />
                </picture>
              </td>

              <td width="501" height="360" valign="top" align="center" bgcolor="#FAFAFA" background="${escHtml(assets.snowyBg)}" class="snowy-content-col" style="width: 501px; height: 360px; padding: 0; background-color: #FAFAFA; background-image: url('${escCssUrl(assets.snowyBg)}'); background-size: cover; background-position: right top; background-repeat: no-repeat; box-sizing: border-box;">
                <!--[if gte mso 9]>
                <v:rect xmlns:v="urn:schemas-microsoft-com:vml" fill="true" stroke="false" style="width:501px;height:360px;">
                  <v:fill type="frame" src="${escHtml(assets.snowyBg)}" color="#FAFAFA" />
                  <v:textbox style="mso-fit-shape-to-text:true" inset="0px,0px,0px,0px">
                <![endif]-->
                <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" height="360" class="snowy-inner-table" style="width: 100%; height: 360px;">
                  <tr height="3">
                    <td height="3" style="height: 3px; padding: 0; margin: 0; line-height: 0; font-size: 0;">
                      <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" style="width: 100%;">
                        <tr>
                          <td width="50%" height="3" bgcolor="#4FA85B" style="width: 50%; height: 3px; background-color: #4FA85B; line-height: 0; font-size: 0;">&nbsp;</td>
                          <td width="50%" height="3" bgcolor="#2D83A9" style="width: 50%; height: 3px; background-color: #2D83A9; line-height: 0; font-size: 0;">&nbsp;</td>
                        </tr>
                      </table>
                    </td>
                  </tr>
                  <tr>
                    <td align="center" valign="middle" height="357" class="snowy-inner-pad" style="height: 357px; padding: 0 20px; vertical-align: middle;">
                      <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">

${headerRow}

                  <tr>
                    <td align="center" class="greeting-cell anim-message" style="padding: 0 14px;">
                      ${formatGreetingParagraphs(data.greeting, false)}
                      <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="68" style="width: 68px; margin: 0 auto ${isTopLogo ? "12px" : "10px"} auto;">
                        <tr>
                          <td width="34" height="2" bgcolor="#4FA85B" style="width: 34px; height: 2px; background-color: #4FA85B; line-height: 0; font-size: 0;">&nbsp;</td>
                          <td width="34" height="2" bgcolor="#2D83A9" style="width: 34px; height: 2px; background-color: #2D83A9; line-height: 0; font-size: 0;">&nbsp;</td>
                        </tr>
                      </table>
                    </td>
                  </tr>
${buildClosingRow(data, false)}
${footerLogoRow}

                      </table>
                    </td>
                  </tr>
                </table>
                <!--[if gte mso 9]>
                  </v:textbox>
                </v:rect>
                <![endif]-->
              </td>
            </tr>

          </table>

          <!--[if mso]>
          </td>
          </tr>
          </table>
          <![endif]-->
        </td>
      </tr>
    </table>
  </div>`;
    }

    function buildCardOnlyCopyHtml(data, assets) {
      const rawSite = (data.websiteUrl || "https://www.agri-experience.com").trim();
      const siteHref = /^https?:\/\//i.test(rawSite) ? rawSite : "https://" + rawSite;
      const isTopLogo = data.logoPos === "top";
      const headerRow = isTopLogo
        ? `        <tr>
          <td align="center" style="padding: 0 0 10px 0;">
            <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin: 0 auto;">
              <tr>
                <td valign="middle" align="left" style="padding: 0;">
                  <a href="${escHtml(siteHref)}" target="_blank" rel="noopener noreferrer" aria-label="Visit Agri Experience Limited website" style="display: inline-block; text-decoration: none; border: 0;">
                    <img src="${escHtml(assets.logo)}" width="90" height="49" alt="Agri Experience Limited — making every season count" style="width: 90px; height: 49px; display: block; border: 0;" />
                  </a>
                </td>
                <td valign="middle" align="center" style="padding: 0 14px;">
                  <div style="width: 1px; height: 28px; background-color: rgba(45, 131, 169, 0.28); font-size: 0; line-height: 0;">&nbsp;</div>
                </td>
                <td valign="middle" align="left" style="padding: 2px 0 0 0;">
                  <div style="margin: 0; padding: 0; text-align: left; white-space: nowrap;">
                    <span style="font-family: 'Brush Script MT', 'Segoe Script', Georgia, cursive; font-size: 33px; line-height: 37px; font-weight: 400; color: #3B8D47; display: inline-block; vertical-align: baseline; margin-right: 6px;">${escHtml(data.titleLine1)}</span>
                    <span style="font-family: 'Arial Black', Impact, 'Segoe UI', sans-serif; font-size: 23px; line-height: 27px; font-weight: 900; color: #2D83A9; letter-spacing: 0.5px; display: inline-block; vertical-align: baseline;">${escHtml(data.titleLine2)}</span>
                  </div>
                </td>
              </tr>
            </table>
          </td>
        </tr>`
        : `        <tr>
          <td align="center" style="padding: 0 0 7px 0;">
            <div style="margin: 0; padding: 0; text-align: center; white-space: nowrap;">
              <span style="font-family: 'Brush Script MT', 'Segoe Script', Georgia, cursive; font-size: 33px; line-height: 37px; font-weight: 400; color: #3B8D47; display: inline-block; vertical-align: baseline; margin-right: 6px;">${escHtml(data.titleLine1)}</span>
              <span style="font-family: 'Arial Black', Impact, 'Segoe UI', sans-serif; font-size: 23px; line-height: 27px; font-weight: 900; color: #2D83A9; letter-spacing: 0.5px; display: inline-block; vertical-align: baseline;">${escHtml(data.titleLine2)}</span>
            </div>
          </td>
        </tr>`;
      const footerLogoRow = isTopLogo
        ? ""
        : `        <tr>
          <td align="center" style="padding: 8px 0 0 0;">
            <a href="${escHtml(siteHref)}" target="_blank" rel="noopener noreferrer" aria-label="Visit Agri Experience Limited website" style="display: inline-block; text-decoration: none; border: 0;">
              <img src="${escHtml(assets.logo)}" width="84" height="46" alt="Agri Experience Limited — making every season count" style="width: 84px; height: 46px; display: block; border: 0;" />
            </a>
          </td>
        </tr>`;
      return `<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="600" bgcolor="#FAFAFA" style="width: 600px; max-width: 100%; background-color: #FAFAFA; border: 1px solid #C2DFC8; border-radius: 22px; overflow: hidden; border-collapse: separate;">
  <tr>
    <td width="99" valign="top" align="left" bgcolor="#FAFAFA" style="width: 99px; min-width: 99px; max-width: 99px; padding: 0; margin: 0; font-size: 0; line-height: 0; background-color: #FAFAFA;">
      <img src="${escHtml(assets.garlandMain)}" width="99" height="360" alt="Festive evergreen pine garland with pinecones, red berries, glittering silver baubles, and glossy crimson ornaments" style="width: 99px; height: 360px; display: block; border: 0;" />
    </td>
    <td width="501" height="360" valign="top" align="center" bgcolor="#FAFAFA" background="${escHtml(assets.snowyBg)}" style="width: 501px; height: 360px; padding: 0; background-color: #FAFAFA; background-image: url('${escCssUrl(assets.snowyBg)}'); background-size: cover; background-position: right top; background-repeat: no-repeat; box-sizing: border-box;">
      <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" height="360" style="width: 100%; height: 360px;">
        <tr height="3">
          <td height="3" style="height: 3px; padding: 0; margin: 0; line-height: 0; font-size: 0;">
            <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" style="width: 100%;">
              <tr>
                <td width="50%" height="3" bgcolor="#4FA85B" style="width: 50%; height: 3px; background-color: #4FA85B; line-height: 0; font-size: 0;">&nbsp;</td>
                <td width="50%" height="3" bgcolor="#2D83A9" style="width: 50%; height: 3px; background-color: #2D83A9; line-height: 0; font-size: 0;">&nbsp;</td>
              </tr>
            </table>
          </td>
        </tr>
        <tr>
          <td align="center" valign="middle" height="357" style="height: 357px; padding: 0 20px; vertical-align: middle;">
            <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">
${headerRow}
        <tr>
          <td align="center" style="padding: 0 14px;">
            ${formatGreetingParagraphs(data.greeting, true)}
            <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="68" style="width: 68px; margin: 0 auto ${isTopLogo ? "12px" : "10px"} auto;">
              <tr>
                <td width="34" height="2" bgcolor="#4FA85B" style="width: 34px; height: 2px; background-color: #4FA85B; line-height: 0; font-size: 0;">&nbsp;</td>
                <td width="34" height="2" bgcolor="#2D83A9" style="width: 34px; height: 2px; background-color: #2D83A9; line-height: 0; font-size: 0;">&nbsp;</td>
              </tr>
            </table>
          </td>
        </tr>
${buildClosingRow(data, true)}
${footerLogoRow}
            </table>
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>`;
    }

    function buildFullHtmlDoc(data, assets, disableMotion) {
      const fullTitle = (data.titleLine1 + " " + data.titleLine2).trim();
      return `<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="X-UA-Compatible" content="IE=edge" />
  <meta name="x-apple-disable-message-reformatting" />
  <meta name="format-detection" content="telephone=no,address=no,email=no,date=no,url=no" />
  <meta name="color-scheme" content="light" />
  <meta name="supported-color-schemes" content="light" />
  <title>${escHtml(fullTitle)} — Agri Experience Limited</title>
  <!--[if !mso]><!-->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@800;900&family=Plus+Jakarta+Sans:wght@400;600;700&family=Satisfy&display=swap" rel="stylesheet" />
  <!--<![endif]-->
  <!--[if mso]>
  <noscript>
    <xml>
      <o:OfficeDocumentSettings>
        <o:AllowPNG/>
        <o:PixelsPerInch>96</o:PixelsPerInch>
      </o:OfficeDocumentSettings>
    </xml>
  </noscript>
  <![endif]-->
  <style type="text/css">
${buildEmailStyles(assets, disableMotion)}
  </style>
</head>
<body id="body" width="100%" style="margin: 0; padding: 0; background-color: #FFFFFF; word-spacing: normal;">
${buildEmailBodyInner(data, assets)}
</body>
</html>`;
    }

    function buildPlainText(data) {
      const closureLine = [data.closureLabel, data.closureDates].filter(Boolean).join(" ");
      return [
        (data.titleLine1 + " " + data.titleLine2).trim(),
        "",
        data.greeting,
        "",
        ...[data.signoff, data.senderName, data.senderRole].filter(Boolean),
        ...(closureLine ? ["", closureLine] : []),
        "",
        "Agri Experience Limited — making every season count (" + (data.websiteUrl || "https://www.agri-experience.com") + ")"
      ].join("\n");
    }

    function wrapBase64Lines(b64) {
      return b64.match(/.{1,76}/g).join("\r\n");
    }

    function syncPauseBtn() {
      const btn = document.getElementById("btn-pause");
      btn.setAttribute("aria-pressed", String(animationPaused));
      btn.textContent = animationPaused ? "Resume Animation" : "Pause Animation";
    }

    function syncVariantUI() {
      const isTop = document.getElementById("f-logo-pos").value === "top";
      const btnBottom = document.getElementById("variant-bottom");
      const btnTop = document.getElementById("variant-top");
      btnBottom.classList.toggle("active", !isTop);
      btnBottom.setAttribute("aria-pressed", String(!isTop));
      btnTop.classList.toggle("active", isTop);
      btnTop.setAttribute("aria-pressed", String(isTop));
    }

    function updatePreview() {
      const data = getFields();
      const assets = resolveAssets(data.baseUrl, "preview");
      const frame = document.getElementById("preview-frame");
      frame.srcdoc = buildFullHtmlDoc(data, assets, animationPaused);
    }

    function setStatus(msg) {
      const el = document.getElementById("status");
      el.textContent = "";
      requestAnimationFrame(() => {
        el.textContent = msg;
      });
    }

    document.querySelectorAll("input, textarea").forEach((el) => {
      el.addEventListener("input", updatePreview);
    });
    document.querySelectorAll("select").forEach((el) => {
      el.addEventListener("change", () => {
        syncVariantUI();
        updatePreview();
      });
    });

    document.getElementById("variant-bottom").addEventListener("click", () => {
      document.getElementById("f-logo-pos").value = "bottom";
      syncVariantUI();
      updatePreview();
      setStatus("Switched to Variant 1: Logo at Bottom.");
    });

    document.getElementById("variant-top").addEventListener("click", () => {
      document.getElementById("f-logo-pos").value = "top";
      syncVariantUI();
      updatePreview();
      setStatus("Switched to Variant 2: Logo Before Happy Holidays.");
    });

    document.getElementById("btn-pause").addEventListener("click", () => {
      animationPaused = !animationPaused;
      syncPauseBtn();
      updatePreview();
      setStatus(animationPaused
        ? "Animation paused — showing static evergreen garland."
        : "Animation resumed — twinkling garland and entrance active.");
    });

    document.getElementById("btn-replay").addEventListener("click", () => {
      if (animationPaused) {
        animationPaused = false;
        syncPauseBtn();
      }
      updatePreview();
      setStatus(REDUCED_MOTION_MQ.matches
        ? "Preview refreshed (animations disabled by OS reduced-motion setting)."
        : "Replayed card entrance choreography.");
    });

    document.getElementById("view-desktop").addEventListener("click", () => {
      document.getElementById("preview-frame").classList.remove("mobile");
      document.getElementById("view-desktop").classList.add("active");
      document.getElementById("view-desktop").setAttribute("aria-pressed", "true");
      document.getElementById("view-mobile").classList.remove("active");
      document.getElementById("view-mobile").setAttribute("aria-pressed", "false");
    });

    document.getElementById("view-mobile").addEventListener("click", () => {
      document.getElementById("preview-frame").classList.add("mobile");
      document.getElementById("view-mobile").classList.add("active");
      document.getElementById("view-mobile").setAttribute("aria-pressed", "true");
      document.getElementById("view-desktop").classList.remove("active");
      document.getElementById("view-desktop").setAttribute("aria-pressed", "false");
    });

    document.getElementById("btn-copy").addEventListener("click", async () => {
      const data = getFields();
      const assets = resolveAssets(data.baseUrl, "copy");
      const htmlBody = buildCardOnlyCopyHtml(data, assets);
      const plain = buildPlainText(data);

      try {
        if (navigator.clipboard && window.ClipboardItem) {
          const item = new ClipboardItem({
            "text/html": new Blob([htmlBody], { type: "text/html" }),
            "text/plain": new Blob([plain], { type: "text/plain" })
          });
          await navigator.clipboard.write([item]);
          setStatus("Copied rich email body! Paste (Ctrl+V) into Outlook or Gmail.");
          return;
        }
      } catch (err) {
        // Fall back to DOM selection copy
      }

      const sandbox = document.createElement("div");
      sandbox.style.position = "fixed";
      sandbox.style.left = "-9999px";
      sandbox.innerHTML = htmlBody;
      document.body.appendChild(sandbox);
      const range = document.createRange();
      range.selectNodeContents(sandbox);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      const ok = document.execCommand("copy");
      sel.removeAllRanges();
      document.body.removeChild(sandbox);
      setStatus(ok
        ? "Copied rich email body! Paste (Ctrl+V) into Outlook or Gmail."
        : "Browser blocked clipboard write — use Download .eml Draft instead.");
    });

    document.getElementById("btn-eml").addEventListener("click", () => {
      const data = getFields();
      const boundary = "----=_AE_Holiday_Card_Boundary_2026";
      const assets = resolveAssets("", "eml");
      const htmlDoc = buildFullHtmlDoc(data, assets, false);
      const subjectTitle = (data.titleLine1 + " " + data.titleLine2).trim() || "Happy Holidays";
      const eml = [
        "X-Unsent: 1",
        "MIME-Version: 1.0",
        "Subject: " + subjectTitle + " - Agri Experience Limited",
        `Content-Type: multipart/related; boundary="${boundary}"; type="text/html"`,
        "",
        `--${boundary}`,
        'Content-Type: text/html; charset="utf-8"',
        "Content-Transfer-Encoding: 8bit",
        "",
        htmlDoc,
        "",
        `--${boundary}`,
        'Content-Type: image/gif; name="left-garland-animated.gif"',
        "Content-Transfer-Encoding: base64",
        "Content-ID: <left-garland-animated>",
        'Content-Disposition: inline; filename="left-garland-animated.gif"',
        "",
        wrapBase64Lines(LEFT_GARLAND_GIF_B64),
        "",
        `--${boundary}`,
        'Content-Type: image/png; name="left-garland-static.png"',
        "Content-Transfer-Encoding: base64",
        "Content-ID: <left-garland-static>",
        'Content-Disposition: inline; filename="left-garland-static.png"',
        "",
        wrapBase64Lines(LEFT_GARLAND_STATIC_B64),
        "",
        `--${boundary}`,
        'Content-Type: image/png; name="top-garland-mobile.png"',
        "Content-Transfer-Encoding: base64",
        "Content-ID: <top-garland-mobile>",
        'Content-Disposition: inline; filename="top-garland-mobile.png"',
        "",
        wrapBase64Lines(TOP_GARLAND_MOBILE_B64),
        "",
        `--${boundary}`,
        'Content-Type: image/png; name="snowy-wood-bg.png"',
        "Content-Transfer-Encoding: base64",
        "Content-ID: <snowy-wood-bg>",
        'Content-Disposition: inline; filename="snowy-wood-bg.png"',
        "",
        wrapBase64Lines(SNOWY_WOOD_BG_B64),
        "",
        `--${boundary}`,
        'Content-Type: image/png; name="agri-experience-logo.png"',
        "Content-Transfer-Encoding: base64",
        "Content-ID: <ae-logo>",
        'Content-Disposition: inline; filename="agri-experience-logo.png"',
        "",
        wrapBase64Lines(LOGO_B64),
        "",
        `--${boundary}--`,
        ""
      ].join("\r\n");

      const blob = new Blob([eml], { type: "message/rfc822" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "Agri-Experience-Holiday-Card-Draft.eml";
      a.click();
      URL.revokeObjectURL(url);
      setStatus("Downloaded .eml draft with embedded cid: assets — double-click to open in Outlook!");
    });

    document.getElementById("btn-html").addEventListener("click", () => {
      const data = getFields();
      const assets = resolveAssets(data.baseUrl, "html");
      const doc = buildFullHtmlDoc(data, assets, false);
      const blob = new Blob([doc], { type: "text/html;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "email-template.html";
      a.click();
      URL.revokeObjectURL(url);
      setStatus("Downloaded customized standalone email-template.html.");
    });

    const urlVariant = new URLSearchParams(window.location.search).get("variant");
    if (urlVariant === "top-logo") {
      document.getElementById("f-logo-pos").value = "top";
    }
    syncVariantUI();
    syncPauseBtn();
    updatePreview();
  </script>
</body>
</html>
"""


def main() -> None:
    replacements = {
        "__LEFT_GARLAND_GIF_B64__": b64_bytes(LEFT_GARLAND_GIF_PATH),
        "__LEFT_GARLAND_STATIC_B64__": b64_bytes(LEFT_GARLAND_STATIC_PATH),
        "__TOP_GARLAND_MOBILE_B64__": b64_bytes(TOP_GARLAND_MOBILE_PATH),
        "__SNOWY_WOOD_BG_B64__": b64_bytes(SNOWY_WOOD_BG_PATH),
        "__LOGO_B64__": b64_bytes(LOGO_PATH),
    }

    html = HTML_TEMPLATE
    for token, value in replacements.items():
        html = html.replace(token, value)

    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
