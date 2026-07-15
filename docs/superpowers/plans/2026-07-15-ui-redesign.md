# UI Redesign (Gradient) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Modernize AI Report Studio's visuals (Modern Gradient direction) across the app page, the in-app report preview, the export buttons, and the exported HTML/PDF files — without changing any backend API behavior.

**Architecture:** A single CSS theme (gradient header, pill buttons, `.doc` document styles) lives in `style.css` and is reused by the in-app preview. A vendored `marked.min.js` renders Markdown→HTML in the browser for the preview. `main.py` embeds the same `.doc` styles as a self-contained `<style>` block in the HTML/PDF export responses so downloads are styled with no external files. Markdown export stays plain text.

**Tech Stack:** HTML/CSS/vanilla JS (frontend, no build step), FastAPI + `markdown` (backend), vendored `marked` (browser Markdown parser).

---

## File Structure

- **Create** `marked.min.js` — vendored Markdown parser (pinned, offline use).
- **Modify** `style.css` — gradient theme, pill buttons, `.doc` document styles (replaces current flat light theme).
- **Modify** `index.html` — load `marked.min.js` before `app.js`; header/buttons inherit theme via CSS.
- **Modify** `app.js` — render the report preview from Markdown to styled HTML (fallback to current text if `marked` is missing).
- **Modify** `main.py` — add `EXPORT_DOC_CSS` constant; wrap HTML/PDF export output in a styled `<html>` document.
- **Modify** `tests/test_endpoints.py` — add TDD tests asserting export responses contain embedded document styles.

---

### Task 1: Vendor the Markdown parser

**Files:**
- Create: `marked.min.js`

- [ ] **Step 1: Download a pinned copy of `marked` into the project root**

Run (requires network once; the file is then committed for offline use):

```bash
curl -L https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js -o marked.min.js
```

Expected: `marked.min.js` exists at the project root, ~40 KB.

If `curl` is unavailable, fetch the same URL in a browser and save it as `marked.min.js`, or `npm pack marked@12.0.2` and copy `marked.min.js` out of the tarball.

- [ ] **Step 2: Verify the file exposes the `marked` global**

Run:

```bash
node -e "const m=require('./marked.min.js'); console.log(typeof (m.marked||m).parse)"
```

Expected output: `function` (the UMD bundle attaches `marked` to `module.exports`; in the browser it sets `window.marked` with `marked.parse`).

- [ ] **Step 3: Commit**

```bash
git add marked.min.js
git commit -m "chore: vendor marked@12.0.2 for client-side markdown preview"
```

---

### Task 2: Gradient theme + document styles in `style.css`

**Files:**
- Modify: `style.css` (full file replacement)

- [ ] **Step 1: Replace `style.css` with the gradient theme and `.doc` styles**

Replace the entire contents of `style.css` with:

```css
:root {
  --bg: #f6f5fb;
  --card-bg: #ffffff;
  --border: #ece7f6;
  --text: #1f2330;
  --muted: #6b7280;
  --accent-1: #6366f1;
  --accent-2: #a855f7;
  --accent-grad: linear-gradient(135deg, #6366f1, #a855f7);
  --error-bg: #fdecea;
  --error-text: #b71c1c;
  --success-bg: #eafaf1;
  --success-text: #1b7a44;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.5;
}

.app-header {
  text-align: center;
  padding: 2.2rem 1rem 1.4rem;
  background: var(--accent-grad);
  color: #fff;
  box-shadow: 0 4px 18px rgba(124, 58, 237, 0.18);
}

.app-header h1 {
  margin: 0;
  font-size: 1.9rem;
  letter-spacing: 0.2px;
}

.subtitle {
  margin: 0.35rem 0 0;
  color: rgba(255, 255, 255, 0.85);
  font-size: 0.95rem;
}

.container {
  max-width: 760px;
  margin: 1.5rem auto;
  padding: 0 1rem 3rem;
}

.card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.4rem 1.6rem;
  margin-bottom: 1.4rem;
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.08);
}

.card h2 {
  margin-top: 0;
  font-size: 1.15rem;
  color: #4c1d95;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card h2::before {
  content: "";
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--accent-grad);
  display: inline-block;
}

.upload-row,
.template-row,
.export-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
}

input[type="file"] {
  flex: 1 1 240px;
  padding: 0.5rem;
  border: 1px dashed #c4b5fd;
  border-radius: 10px;
  background: #faf8ff;
  font-size: 0.9rem;
}

select {
  flex: 1 1 240px;
  padding: 0.55rem 0.6rem;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: #fff;
  font-size: 0.95rem;
}

button {
  padding: 0.6rem 1.3rem;
  border: none;
  border-radius: 999px;
  background: var(--accent-grad);
  color: #fff;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.12s ease, box-shadow 0.12s ease;
  box-shadow: 0 3px 10px rgba(124, 58, 237, 0.25);
}

button:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(124, 58, 237, 0.32);
}

button:disabled {
  background: #c9c3e6;
  box-shadow: none;
  cursor: not-allowed;
  transform: none;
}

.status {
  margin-top: 0.8rem;
  min-height: 1.2rem;
  font-size: 0.9rem;
}

.status.error {
  color: var(--error-text);
  background: var(--error-bg);
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
}

.status.success {
  color: var(--success-text);
  background: var(--success-bg);
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
}

.report-content {
  margin-top: 1rem;
  padding: 1.2rem 1.4rem;
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 12px;
  word-wrap: break-word;
}

.hidden {
  display: none;
}

/* Document styling — shared with exported files.
   Keep in sync with EXPORT_DOC_CSS in main.py. */
.doc {
  max-width: 100%;
  color: #334155;
  font-size: 16px;
  line-height: 1.7;
}

.doc h1 {
  color: #4c1d95;
  font-size: 24px;
  margin: 0 0 6px;
}

.doc h2 {
  color: #5b21b6;
  font-size: 19px;
  margin: 24px 0 8px;
  padding-bottom: 4px;
  border-bottom: 2px solid #ede9fe;
}

.doc h3 {
  color: #5b21b6;
  font-size: 16px;
  margin: 18px 0 6px;
}

.doc p {
  margin: 10px 0;
}

.doc strong {
  color: #4c1d95;
}

.doc ul,
.doc ol {
  margin: 8px 0;
  padding-left: 22px;
}

.doc li {
  margin: 4px 0;
}

.doc table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
  font-size: 14px;
}

.doc th {
  background: #f5f3ff;
  color: #5b21b6;
  text-align: left;
  padding: 8px 10px;
  border: 1px solid #ede9fe;
}

.doc td {
  padding: 8px 10px;
  border: 1px solid #ede9fe;
}

.doc code {
  background: #f5f3ff;
  padding: 1px 5px;
  border-radius: 4px;
  font-size: 0.9em;
}

.doc blockquote {
  margin: 12px 0;
  padding: 8px 14px;
  border-left: 4px solid #c4b5fd;
  color: #64748b;
  background: #faf5ff;
}

.doc a {
  color: #7c3aed;
}
```

- [ ] **Step 2: Confirm the app still serves and the new theme is present**

Run the backend and open `http://localhost:8000` (see Task 6 for how to start it). Visually confirm: gradient header, rounded pill Upload/Generate buttons, cards with soft shadows. No automated test for pure styling — verified in browser.

- [ ] **Step 3: Commit**

```bash
git add style.css
git commit -m "style: apply gradient theme and shared .doc document styles"
```

---

### Task 3: Wire `marked.min.js` into `index.html`

**Files:**
- Modify: `index.html`

- [ ] **Step 1: Add the `marked.min.js` script before `app.js`**

In `index.html`, change the two trailing script tags at the bottom of `<body>` from:

```html
  <script src="app.js"></script>
</body>
```

to:

```html
  <script src="marked.min.js"></script>
  <script src="app.js"></script>
</body>
```

(The gradient header and pill buttons are driven by `style.css` from Task 2, so no other markup changes are required. Keep the existing `fileInput`, `templateSelect`, and the three `exportReport(...)` buttons.)

- [ ] **Step 2: Confirm the page loads both scripts**

Serve the app and open the browser devtools Console. There should be no 404 for `marked.min.js`, and typing `typeof marked` in the console should return `"object"`.

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: load vendored marked parser for report preview"
```

---

### Task 4: Render the report preview as styled HTML in `app.js`

**Files:**
- Modify: `app.js`

- [ ] **Step 1: Render Markdown instead of raw text in `generateReport`**

In `app.js`, find this line inside `generateReport()` (currently the only place that fills the preview):

```js
        this.reportContent.textContent = report.content || "";
```

Replace it with:

```js
        const raw = report.content || "";
        if (window.marked && typeof window.marked.parse === "function") {
          this.reportContent.innerHTML =
            '<div class="doc">' + window.marked.parse(raw) + "</div>";
        } else {
          // Fallback: keep the previous plain-text behavior if marked is missing.
          this.reportContent.textContent = raw;
        }
```

This is the only change to `app.js`. All API calls, upload, template loading, and export logic stay unchanged.

- [ ] **Step 2: Verify the preview renders as a styled document**

Start the backend, upload a CSV, choose a template, click Generate. The report should appear as a styled document (indigo headings, bordered table, readable body) — not monospaced raw text. If `marked` fails to load, the report still shows as plain text (fallback).

- [ ] **Step 3: Commit**

```bash
git add app.js
git commit -m "feat: render report preview from markdown with .doc styles"
```

---

### Task 5: Embed document styles in HTML/PDF exports (TDD)

**Files:**
- Modify: `main.py` — add `EXPORT_DOC_CSS` constant; wrap HTML/PDF export body.
- Test: `tests/test_endpoints.py` — add export-style assertions.

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_endpoints.py`:

```python
def test_export_html_includes_document_styles():
    csv_content = b"name,sales\nAlice,100\nBob,200\nCharlie,150"
    upload = client.post(
        "/datasets",
        files={"file": ("data.csv", csv_content, "text/csv")},
    )
    dataset_id = upload.json()["id"]
    report = client.post(
        "/reports",
        json={"dataset_id": dataset_id, "template_name": "weekly_digest"},
    )
    report_id = report.json()["id"]

    response = client.get(f"/reports/{report_id}/export?format=html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert 'class="doc"' in body
    assert ".doc" in body
    assert "Weekly Digest" in body


def test_export_pdf_is_styled_html():
    csv_content = b"name,sales\nAlice,100\nBob,200\nCharlie,150"
    upload = client.post(
        "/datasets",
        files={"file": ("data.csv", csv_content, "text/csv")},
    )
    dataset_id = upload.json()["id"]
    report = client.post(
        "/reports",
        json={"dataset_id": dataset_id, "template_name": "weekly_digest"},
    )
    report_id = report.json()["id"]

    response = client.get(f"/reports/{report_id}/export?format=pdf")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert 'class="doc"' in response.text


def test_export_md_stays_plain_text():
    csv_content = b"name,sales\nAlice,100\nBob,200\nCharlie,150"
    upload = client.post(
        "/datasets",
        files={"file": ("data.csv", csv_content, "text/csv")},
    )
    dataset_id = upload.json()["id"]
    report = client.post(
        "/reports",
        json={"dataset_id": dataset_id, "template_name": "weekly_digest"},
    )
    report_id = report.json()["id"]

    response = client.get(f"/reports/{report_id}/export?format=md")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "<html" not in response.text
```

- [ ] **Step 2: Run the new tests to confirm they fail**

Run:

```bash
pytest tests/test_endpoints.py -k export -v
```

Expected: the three new `test_export_*` tests FAIL (current export returns unwrapped HTML with no `.doc` styles / no `<html>` wrapper for pdf).

- [ ] **Step 3: Add the `EXPORT_DOC_CSS` constant**

In `main.py`, after the `MAX_UPLOAD_BYTES` constant (near the top, after the `app = FastAPI(...)` block), add:

```python
# Document CSS embedded into HTML/PDF exports so downloaded files are styled
# with no external dependencies. Keep in sync with the `.doc` block in style.css.
EXPORT_DOC_CSS = """
.doc{max-width:720px;margin:0 auto;color:#334155;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-size:16px;line-height:1.7}
.doc h1{color:#4c1d95;font-size:24px;margin:0 0 6px}
.doc h2{color:#5b21b6;font-size:19px;margin:24px 0 8px;padding-bottom:4px;border-bottom:2px solid #ede9fe}
.doc h3{color:#5b21b6;font-size:16px;margin:18px 0 6px}
.doc p{margin:10px 0}
.doc strong{color:#4c1d95}
.doc ul,.doc ol{margin:8px 0;padding-left:22px}
.doc li{margin:4px 0}
.doc table{width:100%;border-collapse:collapse;margin:12px 0;font-size:14px}
.doc th{background:#f5f3ff;color:#5b21b6;text-align:left;padding:8px 10px;border:1px solid #ede9fe}
.doc td{padding:8px 10px;border:1px solid #ede9fe}
.doc code{background:#f5f3ff;padding:1px 5px;border-radius:4px;font-size:.9em}
.doc blockquote{margin:12px 0;padding:8px 14px;border-left:4px solid #c4b5fd;color:#64748b;background:#faf5ff}
.doc a{color:#7c3aed}
body{background:#fff;margin:0;padding:24px}
"""
```

- [ ] **Step 4: Wrap the HTML/PDF export body**

In `main.py`, in `export_report`, replace the final HTML return block:

```python
    return Response(
        content=rendered,
        media_type="text/html",
        headers={"Content-Disposition": disposition},
    )
```

with:

```python
    html_doc = (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        '<title>AI Report Studio</title>'
        f"<style>{EXPORT_DOC_CSS}</style></head>"
        f'<body><div class="doc">{rendered}</div></body></html>'
    )
    return Response(
        content=html_doc,
        media_type="text/html",
        headers={"Content-Disposition": disposition},
    )
```

(The `if format == "md":` branch and the `try: import markdown ... except ImportError:` block that produces `rendered` are unchanged. The `md` export still returns plain text.)

- [ ] **Step 5: Run the new tests to confirm they pass**

Run:

```bash
pytest tests/test_endpoints.py -k export -v
```

Expected: the three `test_export_*` tests PASS.

- [ ] **Step 6: Commit**

```bash
git add main.py tests/test_endpoints.py
git commit -m "feat: embed .doc styles in HTML/PDF exports"
```

---

### Task 6: End-to-end verification

**Files:**
- None changed — verification only.

- [ ] **Step 1: Start the backend**

From the project root:

```bash
uvicorn main:app --reload --port 8000
```

Then open `http://localhost:8000` in a browser.

- [ ] **Step 2: Verify the full flow visually**

1. Header is a gradient; Upload/Generate/Export buttons are pills.
2. Upload a CSV (e.g. `name,sales\nAlice,100\nBob,200`), confirm the success status and that the template section appears.
3. Pick a template, click Generate — the report preview renders as a styled document (headings, table, lists), not raw monospace text.
4. Click **Export HTML** — the downloaded `.html` opens in a browser as a styled standalone document.
5. Click **Export PDF** — the downloaded file is styled HTML (use the browser's Print → Save as PDF for a true PDF).
6. Click **Export Markdown** — the downloaded `.md` is clean plain-text Markdown.

- [ ] **Step 3: Run the full test suite**

```bash
pytest -q
```

Expected: all tests PASS (including the pre-existing 34 and the 3 new export tests). No regressions in upload/size-limit/template/report behavior.
