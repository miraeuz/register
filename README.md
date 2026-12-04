# Shogirdlik v9 — Focused Developer Studio / GitHub Pages

**No Netlify, external web server, third-party database, or extra secret.** The site is static; GitHub Actions periodically processes files received by your Telegram bot. A student must send the generated `.json` application as a Telegram document with a parent. This is not a direct browser-to-Telegram submission. The official PDF is generated only after validation on the GitHub runner, then sent privately to the teacher. The bot sends the applicant a receipt and verification link.

## V9 visual upgrade and reliability fixes

- Removed all ten ambient code windows. The only animated full-page background is the green binary stream. The six language examples below the hero are stationary, scrollable, readable content; they do not overlap text or controls.
- The live macOS-style terminal is still a real Three.js `CSS3DObject` with a perspective camera. The WebGL layer now renders a layered circuit chassis, two elliptical orbits, rotating wireframe nodes and luminous points behind the editor. A regular HTML editor is the fallback if Three.js cannot load; CSS3D remains available if WebGL cannot start or loses its context. The CSS3D renderer is designed for 100% browser/display zoom.
- Pointer tilt is bounded and smoothed, reduced on narrow screens, and settles when keyboard focus enters the terminal. The WebGL loop stops when the hero is offscreen or the tab is hidden, and settles when the global animation toggle is paused. Responsive stage height follows the real editor size.
- Page content renders immediately while public bot configuration loads. Direct links ending in `/register/index.html` and `/verify/index.html` work on repository subpaths. Draft restores reject malformed data and do not restore consent; verification rejects malformed registry records. Bot worker handles invalid document metadata, unreadable files and failed notification replies without blocking the entire queue.
- Dark-only design, separate registration and verification routes, one-page A4 PDF, GitHub-only deployment and `token` / `user_id` secrets are preserved. Existing registry branch and application file format are unchanged.

## Deploy (GitHub only)

1. Create a repository, upload the extracted ZIP contents to the root of its **main** branch (default branch must be `main`). Include the hidden `.github/workflows/deploy.yml` file. If upgrading, remove old Netlify workflows and files rather than merging old and new projects.
2. Open **Settings → Secrets and variables → Actions → New repository secret** and create exactly `token` (renewed BotFather token) and `user_id` (your private Telegram chat ID). Never put either value in JavaScript, a commit, a screenshot or a workflow input. No `NETLIFY_AUTH_TOKEN`, `REGISTRY_SECRET`, `PUBLIC_BASE_URL` or repository variables are required. GitHub automatically provides its own `GITHUB_TOKEN`.
3. On Telegram open your bot and press **Start** using the teacher account whose numeric ID you provided. Use a dedicated bot; stop any previous polling program and remove any existing webhook yourself (without dropping pending updates). Do not run two consumers of the same bot. Never use a public channel/group ID.
4. In GitHub **Settings → Pages**, set Source to **GitHub Actions** (as in your screenshot). Do not choose Next.js, Hugo, or another suggested workflow. Enable Actions if prompted. Repository/organization policies must permit the workflow's `contents: write`, `pages: write`, `id-token: write` permissions, including creating/updating the `shogirdlik-registry` branch. For a private repository GitHub Pages availability depends on your plan.
5. Open the **Actions** tab, choose **Shogirdlik — GitHub Pages and Telegram**, then **Run workflow** on main. A successful deployment publishes the URL in the github-pages environment. The workflow discovers your bot username and Pages base URL automatically. It copies separate HTML entry points for `/register/` and `/verify/` (also under repository subpaths).
6. Test using fictional information and a parent: fill the form, download the `.json` file, open the displayed official bot, press Start, attach the file as a document. Trigger **Run workflow** manually to process it sooner. Check for the PDF in your teacher chat and the confirmation in the applicant chat. Scan the QR, then select the exact PDF in the verification page to compare SHA-256. A modified PDF must fail the comparison. Do not advertise until this live test succeeds.

## Scheduling and limits

- The included workflow requests polling every 10 minutes and on pushes to main/manual runs. GitHub can delay or skip schedules, especially under load; public repository schedules can be disabled after 60 days of repository inactivity. Telegram retains pending bot updates for no longer than 24 hours. A manual run can process pending files sooner but cannot recover expired updates. GitHub Actions is not a continuously running backend, and scheduled runs consume Actions resources. This is suitable for a small intake, not a guaranteed real-time service.
- Bot replies, PDF processing and verification publication are asynchronous. Receipt preparation in the browser does not mean submission succeeded. The public registry is deployed again only when records or bot configuration change (or on manual runs and pushes); CDN caching may delay visibility.
- Only valid, versioned JSON application documents from private chats are accepted (20 KB maximum, allowed grades, parent phone, consent, bounded text). A single run handles at most 60 updates and five messages per chat. If rate-limited, wait and resend the same document. The teacher must still verify parental consent, identity and eligibility; a checked box is not independent verification.
- The workflow stores opaque codes, document fingerprints, timestamps and delivery state in `shogirdlik-registry` branch, not applicant identities, phones, essays, or Telegram chat IDs. Those metadata are public in the Pages registry; do not publish student personal details there. Student files remain in Telegram and the user's downloaded file; delete them after the selection process according to applicable privacy rules. A hash verifies exact PDF bytes against the delivered document, not identity or admission. Older Netlify/SQLite receipts are not automatically migrated.
- The worker reserves a code before delivering the PDF. A confirmed code cannot send another PDF automatically. If Telegram or GitHub fails mid-delivery, the code remains `pending` to avoid duplicate sending. Teacher only: after manually checking their Telegram messages, send `/confirm <32-character-code>` if the exact PDF arrived, or `/reset <32-character-code>` if it did not; then ask the applicant to resend the same file. The bot processes these commands on the next run. Never reset without checking. Duplicate protection is per application code, not per student identity.
- All student data is kept out of Git commits, Pages artifacts and workflow logs. Telegram is a third-party messaging service; the local application JSON contains private data in plain text. Send only to the official private bot, not a group, and delete the downloaded file after receiving confirmation. Avoid shared devices or disable session draft caching. Do not keep student data longer than needed. Do not enable verbose logging.

## Local development

```bash
npm install
npm run dev
# Browser: http://127.0.0.1:5173
npm test
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py'
npm run build
npm run preview
```

Local UI works without the bot but application file preparation is intentionally disabled until `public/bot-config.json` contains a legitimate public bot username. No secret is used in the React build. For local UI testing only, set the public username in that file and do not send real applications. The static route build writes `dist/register/index.html` and `dist/verify/index.html`. GitHub Actions provides the repository base path automatically.

## What changed from v6

- Removed Netlify functions, Netlify CLI, Python HTTP server, external runtime configuration, third-party blob storage and unused deployment dependencies.
- Dark-only macOS terminal, code tabs, binary background, learning cards and mentor profile remain. Cleaner registration, visible focus indicators, mobile-friendly form sizing, clear file submission instructions, local-only draft caching, verification and privacy messaging.
- GitHub-hosted static routing, scheduled Telegram processing, actual PDF generation on the runner, QR code and SHA-256 matching, and duplicate protection by code. One-page A4 PDF rejects content that cannot fit rather than silently truncating it.
- Automated tests for the Python worker and actual PDF layout, plus the JavaScript form validator. The workflow builds the frontend before deploying.

## Known verification status

All 29 local tests (16 JavaScript and 13 Python) passed, including PDF generation, route parsing, malformed draft/registry handling and Telegram failure simulations. JavaScript syntax and static route generation were checked; npm registry DNS was unavailable in the authoring environment, so the production React build, live GitHub Actions workflow, Telegram delivery and rendered browser layout have not been confirmed. The first Actions run is the real deployment check. GitHub scheduling is best-effort, not instant. If truly instant direct browser submissions are required, use an actual secure backend instead of Pages-only hosting.
