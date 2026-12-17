# StudyCanvas

A digital notebook for students. Take handwritten-style notes on boards with a pen, highlighter, eraser, shapes and text. Notes stay in the browser on your device, and boards export to PDF.

[Open StudyCanvas](https://www.studycanvas.me/)

StudyCanvas is an independent educational productivity product. The original version was created by Team Spark Coders for Hackwarts 2026 at RKGIT; this credits its origins without implying college ownership or endorsement.

## What it does

- **Notes:** create a note with a title and a subject. The notes list supports search, subject filters, rename and delete.
- **Boards:** pen, translucent highlighter (35%), eraser, line, arrow, rectangle, circle, triangle, text, select and move. Zoom from 25% to 500%, an optional grid, a light or dark board, and multiple pages per board.
- **Saving:** notes are stored in IndexedDB in this browser. A board saves about 1.5 seconds after you stop drawing. If a save fails, the board shows "Not saved", retries automatically, and asks before you leave with unsaved changes.
- **Export:** a board exports to one PDF with all of its pages. Each page is stored as an image, so PDF text is not selectable.
- **Backup:** Settings exports every note to a JSON file and restores from one. Backup files are validated, malformed items are skipped and counted, and a newer copy already on the device is kept.
- **Settings:** light, dark or system theme for the notes list, text size, and default pen width.

## What it does not do

- No accounts, no sign-in and no cloud sync. Notes do not move between devices unless you export and import a backup.
- Notes are tied to the site address used to create them. To move notes from the [previous Vercel address](https://rkgit-hackwarts-study-canvas-eta.vercel.app/notes.html) or the [non-www address](https://studycanvas.me/notes.html), export a backup from Settings there and import it on the [current site](https://www.studycanvas.me/notes.html).
- Clearing this site's browser data removes your notes. Keep a backup.
- After you open your notebook online in a supported browser, the app shell is cached so you can reopen the notebook and boards offline on the same device and browser. Notes are not stored in the app cache; they remain in IndexedDB. Export a JSON backup before clearing site data.

## Run it locally

StudyCanvas is a static site with no build step. Serve the folder over HTTP (IndexedDB needs an origin):

```bash
python3 -m http.server 8000
# open http://localhost:8000/
```

## Deploy

Deploy as a static site on Vercel with no build command and the output directory set to the project root. `vercel.json` sets the security headers and the Content Security Policy, and marks `notes.html` and `canvas.html` as `noindex`. See `DEPLOYMENT.md` in the audit package.

## Project files

| File | Purpose |
|---|---|
| `index.html`, `styles.css` | Public landing page with FAQ |
| `privacy.html` | What is stored, what is not collected, analytics on public pages |
| `404.html` | Not-found page (served with HTTP 404) |
| `notes.html`, `notes-styles.css`, `notes-script.js` | Notes list, settings, backup and restore |
| `canvas.html`, `canvas-styles.css`, `canvas-script.js` | Board editor |
| `pdf-export.js` | Small dependency-free PDF writer |
| `analytics-init.js` | Vercel Web Analytics stub, loaded on public pages only |
| `robots.txt`, `sitemap.xml`, `llms.txt`, `site.webmanifest` | Discovery and app metadata |
| `favicon.svg`, `favicon.ico`, `icon-*.png`, `apple-touch-icon.png`, `og-image.png` | Branding |
| `vercel.json`, `.vercelignore` | Hosting headers and deployment exclusions |
| `tests/` | Regression scripts (not deployed) |

## Tests

`tests/` contains a Vercel-like local server, static checks, browser regression checks (Chromium through Playwright), accessibility rule checks and the scripts used to reproduce the original defects. See `VERIFICATION.md` in the audit package for the results.

```bash
cd tests
python3 serve.py 8800            # serves the repo; /old/ is not available in this package
python3 regress_static.py
python3 regress_browser.py       # needs the original build for the legacy tests, see the README in tests/
```

### Offline release and rollback

- Each release changing a cached file must increment `CACHE` in `offline-worker.js`. Install precaches the complete shell. A new worker waits until users close the old tabs before it replaces that shell. It never writes to IndexedDB.
- To roll back to a release from before offline support, keep serving a replacement worker at `/offline-worker.js`. During activation, unregister it and delete only caches whose names start with `studycanvas-app-shell-`; never clear site data. Also remove registration from the rolled-back HTML so it cannot reattach. Test that reopening in the original browser still shows the existing notebook.
