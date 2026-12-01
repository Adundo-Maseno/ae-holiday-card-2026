# Agri Experience Limited — Holiday Office Closure Email Card

A festive holiday office closure email card built as a **100% live-text HTML email body** (not a flat image) for **Agri Experience Limited**, combining the lush left evergreen pine & ornament garland, snowy whitewashed wood & snowflake backdrop, brush-script *"Happy"* + bold tilted *"HOLIDAYS"*, olive frosted-glass & sculpted claymorphism closure box, tactile on-call contact pill, and clickable transparent brand logo.

## Live GitHub Pages Links

- **Live Holiday Card (View in Browser):** https://adundo-maseno.github.io/ae-holiday-card-2026/
- **Interactive Card Builder & Copy Tool:** https://adundo-maseno.github.io/ae-holiday-card-2026/preview-and-copy.html
- **Hosted Assets Folder:** `https://adundo-maseno.github.io/ae-holiday-card-2026/assets`

## Repository Structure

- `index.html` — Live web-hosted holiday card (relative `assets/` paths).
- `email-template.html` — Standalone, zero-JavaScript HTML email body wired to the live GitHub Pages HTTPS `assets/` URLs, with Outlook VML snowy-wood background, `role="presentation"` layout tables, and MSO 96-DPI scaling.
- `preview-and-copy.html` — Interactive editor, Desktop/Mobile live previewer (**Pause Animation**, **Replay Entrance**), **Copy Email Body** (using hosted HTTPS URLs), **Download `.eml` Draft** (bundled `cid:` attachments), and **Download Standalone HTML Template**.
- `assets/` — Reference-matched evergreen pine garland (`left-garland-animated.gif`, `left-garland-static.png`, `top-garland-mobile.png`), `snowy-wood-bg.png`, and transparent-background `agri-experience-logo.png`.
- `scripts/` — Reproducible asset, builder, and verification scripts (`build_reference_assets.ps1`, `build_helper.py`, `verify_email.py`).

## How to Send Without Distortion

1. **Gmail, Outlook Web, or Campaign Platforms (Mailchimp, Brevo, HubSpot):**
   - Open [preview-and-copy.html](preview-and-copy.html) (or the live builder URL above). The **Hosted Assets Folder HTTPS URL** is pre-filled with GitHub Pages (`https://adundo-maseno.github.io/ae-holiday-card-2026/assets`).
   - Click **Download Standalone HTML Template** to import `email-template.html` into your email platform, **or** click **Copy Email Body (Outlook / Gmail)** and paste (`Ctrl+V`) into Gmail / Outlook Web.
2. **Classic Outlook Desktop / Apple Mail / Thunderbird (Offline-Safe):**
   - Click **Download `.eml` Draft (Outlook Ready)** and double-click the downloaded `.eml` file. All 5 assets are bundled inside as `cid:` attachments—add partner addresses to **BCC** and send.
   - *(Note: Never forward a sent email to partners—always send fresh from the draft or HTML campaign so forwarding wrappers do not distort the 600px layout.)*
