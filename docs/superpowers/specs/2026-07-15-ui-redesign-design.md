# UI Redesign — AI Report Studio

**Date:** 2026-07-15
**Status:** Approved design, pending implementation plan

## Goal

Modernize the visual design of AI Report Studio using the **Modern Gradient**
direction across the entire experience:

1. The 3-step app page (upload → template → report)
2. The in-app report **preview** (rendered as a styled document, not raw text)
3. The **export buttons**
4. The **exported files** (HTML and PDF downloads get embedded styling)

Markdown export stays clean plain text (with tidier wrapping).

## Scope

**In scope**
- App page restyle (`index.html`, `style.css`)
- In-app report preview rendered as a styled document (`app.js` + vendored Markdown parser)
- Export buttons restyled as gradient pills
- Exported HTML/PDF responses get the document CSS embedded server-side (`main.py`)

**Out of scope**
- Any new flow steps or features
- New backend endpoints or changes to existing API behavior
- True server-side PDF generation (PDF remains styled HTML; `weasyprint` is a
  future optional add-on)
- Dark mode / multiple themes / theme switching

## Design direction

**Modern Gradient:** indigo→violet gradient header, white cards with soft
shadows, pill-shaped buttons, generous whitespace, system font stack. Document
styling (`.doc`): indigo headings, left-border "callout" boxes for highlights,
clean bordered tables, readable line-height for body text.

## Approach

**Approach A — Shared CSS, client-side preview** (chosen).

- `style.css` holds the app theme plus the `.doc` preview styles.
- A **vendored** `marked.min.js` (no CDN, works offline) renders
  Markdown→HTML in the browser for the report preview.
- `main.py` embeds the same document CSS as a self-contained `<style>` block in
  the exported HTML/PDF response, so downloads are styled with no external
  dependencies.
- Markdown export remains plain text.

Rationale: one styling language (CSS), no heavy backend dependencies, works
offline, and the preview and exported documents stay visually consistent.

## Files & changes

### `style.css`
- Add CSS variables for the gradient palette (indigo/violet accents, surfaces).
- Gradient `.app-header`.
- Pill buttons: `border-radius: 999px`, gradient background, hover state.
- Card polish: softer shadows, rounded corners, improved spacing.
- New `.doc` document styles used by the preview: `h1`/`h2` in indigo, `.callout`
  (left border + tinted background), `table`/`th`/`td` borders, `ul`/`li`,
  inline `code`.
- Preserve existing `.hidden`, status (`.error`/`.success`), and semantics.

### `index.html`
- Gradient header strip.
- Same structure (3 sections, file input, template select, 3 export buttons).
- Export buttons get a class for pill styling. No structural/flow changes.

### `app.js`
- Load vendored `marked.min.js` via `<script>` before `app.js`.
- Replace `reportContent.textContent = report.content` with Markdown→HTML render
  into a `.doc`-wrapped container (`innerHTML`).
- Keep all existing API calls, upload, template loading, and export flow intact.
- Keep `_friendlyError`, status, and busy helpers.
- Fallback: if `marked` is unavailable, keep current `textContent` behavior so the
  report is still visible.

### `marked.min.js` (new, vendored)
- Small, dependency-free Markdown parser. Committed to the repo for offline use.

### `main.py` — `export_report`
- Define an `EXPORT_DOC_CSS` string containing the `.doc` document styles.
- For `html`/`pdf`: wrap the rendered Markdown HTML in a complete `<html>` document
  with `<style>EXPORT_DOC_CSS</style>` and a centered `.doc` container, so the
  downloaded file is self-contained and styled.
- Keep the existing `markdown` import and the `html.escape` fallback for safety.
- `md`: unchanged (plain text).
- No change to the upload size limit or any other endpoint.

## Data flow

Unchanged request paths:
`upload → POST /datasets`, `templates → GET /templates`,
`report → POST /reports`, `export → GET /reports/{id}/export?format=`.

Only two rendering differences:
- Frontend renders the report preview from Markdown to styled HTML.
- Backend embeds document CSS into HTML/PDF export responses.

## Error handling

- **Preview render failure:** if `marked` fails to load, fall back to
  `textContent` (current behavior) — the report stays visible.
- **Export errors:** unchanged (413 / 404 / 400 responses preserved).
- **XSS note:** report content is produced by the AI from user-uploaded data and
  is rendered as HTML in the preview. For this local, single-user dev tool this is
  acceptable; rely on `marked`'s default escaping of raw HTML and render inside a
  constrained `.doc` container. No user-entered HTML is passed through verbatim.

## Testing

- Existing `tests/test_endpoints.py` continue to pass (no API behavior change);
  the upload size-limit test is unaffected.
- Add a test asserting that `html`/`pdf` export responses contain the embedded
  `<style>` / `.doc` marker.
- Manual verification in a browser: upload a sample CSV, generate a report,
  confirm the preview renders as a styled document; export HTML opens styled;
  export PDF (HTML) prints styled; export Markdown is clean text.

## Future / optional

- `weasyprint` for a true server-side PDF.
- Dark-mode toggle or multiple selectable themes.
