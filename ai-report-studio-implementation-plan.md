# AI Report Studio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a web application that allows users to upload CSV/JSON data files and generate AI-powered written reports using a Python REST backend and plain HTML/CSS/JavaScript frontend.

**Architecture:** Incremental endpoint-by-endpoint approach following the sequence: file upload → file retrieval → stats computation → template management → report generation → export → frontend development. Backend uses modular structure with separate files for API endpoints (main.py), statistics (stats.py), AI abstraction (ai.py), and templates. Frontend uses plain HTML/CSS/JavaScript with Fetch API.

**Tech Stack:** Python 3.12+, FastAPI (preferred) or Flask, Google Gemini API, pytest for backend testing, plain HTML/CSS/JavaScript for frontend.

---

### Task 1: Project Setup and Health Check Endpoint

**Files:**
- Create: `main.py`
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `.gitignore`

- [ ] **Step 1: Create project structure and initialize git repo**

```bash
mkdir -p ai-report-studio/{uploads,templates,tests}
touch ai-report-studio/.gitignore
```

- [ ] **Step 2: Write requirements.txt**

```txt
fastapi
uvicorn[standard]
python-multipart
python-dotenv
google-generativeai
pytest
```

- [ ] **Step 3: Write .env.example**

```txt
GEMINI_API_KEY=your_gemini_api_key_here
MODEL_NAME=gemini-1.5-flash
```

- [ ] **Step 4: Write .gitignore**

```txt
# Environment variables
.env
.env.local
.env.*.local

# Virtual environments
.venv/
env/
venv/

# Uploaded files
uploads/

# Python cache
__pycache__/
*.py[cod]
*$py.class

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 5: Write main.py with health check endpoint**

```python
from fastapi import FastAPI

app = FastAPI(title="AI Report Studio")

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "AI Report Studio is running"}
```

- [ ] **Step 6: Run the server to verify health check works**

Run: `uvicorn main:app --reload --port 8000`
Expected: Server starts and responds to http://localhost:8000/health with {"status": "ok", "message": "AI Report Studio is running"}

- [ ] **Step 7: Commit initial setup**

```bash
git add .
git commit -m "feat: project setup with health check endpoint"
```

### Task 2: File Upload Endpoint (POST /datasets)

**Files:**
- Create: `main.py` (modify)
- Create: `tests/test_endpoints.py`

- [ ] **Step 1: Write failing test for file upload endpoint**

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_upload_csv_file():
    csv_content = b"name,value\nAlice,100\nBob,200\nCharlie,300"
    response = client.post(
        "/datasets",
        files={"file": ("test.csv", csv_content, "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["columns"] == ["name", "value"]
    assert len(data["rows"]) == 3
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_endpoints.py::test_upload_csv_file -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation for file upload**

```python
# Add to main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
import csv
import json
import uuid

app = FastAPI(title="AI Report Studio")

datasets = {}

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "AI Report Studio is running"}

@app.post("/datasets")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.endswith(('.csv', '.json')):
        raise HTTPException(status_code=400, detail="Only CSV and JSON files are supported")
    file_id = str(uuid.uuid4())
    content = await file.read()
    if file.filename.endswith('.csv'):
        try:
            decoded = content.decode('utf-8')
            reader = csv.DictReader(decoded.splitlines())
            rows = list(reader)
            columns = reader.fieldnames or []
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid CSV file: {str(e)}")
    else:
        try:
            data = json.loads(content.decode('utf-8'))
            if isinstance(data, list):
                rows = data
                columns = list(rows[0].keys()) if rows else []
            else:
                raise HTTPException(status_code=400, detail="JSON must be an array of objects")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid JSON file: {str(e)}")
    datasets[file_id] = {"filename": file.filename, "content_type": file.content_type, "rows": rows, "columns": columns}
    return {"id": file_id, "filename": file.filename, "columns": columns, "row_count": len(rows)}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_endpoints.py::test_upload_csv_file -v`
Expected: PASS

- [ ] **Step 5: Add test for JSON file upload**

```python
def test_upload_json_file():
    json_content = b'[{"name": "Alice", "value": 100}, {"name": "Bob", "value": 200}]'
    response = client.post("/datasets", files={"file": ("test.json", json_content, "application/json")})
    assert response.status_code == 200
    data = response.json()
    assert data["columns"] == ["name", "value"]
    assert data["row_count"] == 2
```

- [ ] **Step 6: Run JSON upload test** → PASS

- [ ] **Step 7: Add test for invalid file type**

```python
def test_upload_invalid_file_type():
    response = client.post("/datasets", files={"file": ("test.txt", b"not csv", "text/plain")})
    assert response.status_code == 400
    assert "Only CSV and JSON files are supported" in response.json()["detail"]
```

- [ ] **Step 8: Run invalid file type test** → PASS

- [ ] **Step 9: Commit**

```bash
git add main.py tests/test_endpoints.py
git commit -m "feat: add file upload endpoint with CSV/JSON support"
```

### Task 3: File Retrieval Endpoint (GET /datasets/{id})

**Files:**
- Modify: `main.py`
- Modify: `tests/test_endpoints.py`

- [ ] **Step 1: Write failing test**

```python
def test_get_dataset_by_id():
    csv_content = b"name,value\nAlice,100\nBob,200\nCharlie,300"
    upload_response = client.post("/datasets", files={"file": ("test.csv", csv_content, "text/csv")})
    file_id = upload_response.json()["id"]
    response = client.get(f"/datasets/{file_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == file_id
    assert data["columns"] == ["name", "value"]
    assert len(data["rows"]) == 3

def test_get_nonexistent_dataset():
    response = client.get("/datasets/nonexistent-id")
    assert response.status_code == 404
    assert "Dataset not found" in response.json()["detail"]
```

- [ ] **Step 2: Run test to verify it fails** → FAIL (404 endpoint missing)

- [ ] **Step 3: Write implementation**

```python
@app.get("/datasets/{file_id}")
async def get_dataset(file_id: str):
    if file_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found")
    dataset = datasets[file_id]
    return {"id": file_id, "filename": dataset["filename"], "columns": dataset["columns"], "rows": dataset["rows"]}
```

- [ ] **Step 4: Run tests** → PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_endpoints.py
git commit -m "feat: add file retrieval endpoint"
```

### Task 4: Statistics Computation Module (stats.py)

**Files:**
- Create: `stats.py`
- Create: `tests/test_stats.py`

- [ ] **Step 1: Write failing test**

```python
from stats import compute_basic_stats, compute_summary_stats

def test_compute_basic_stats():
    data = [
        {"sales": 100}, {"sales": 200}, {"sales": 150}, {"sales": 300}
    ]
    result = compute_basic_stats(data, "sales")
    assert result["count"] == 4
    assert result["sum"] == 750
    assert result["mean"] == 187.5
    assert result["min"] == 100
    assert result["max"] == 300

def test_compute_summary_stats():
    data = [
        {"sales": 100, "profit": 20, "region": "North"},
        {"sales": 200, "profit": 50, "region": "South"},
        {"sales": 150, "profit": 30, "region": "North"}
    ]
    result = compute_summary_stats(data)
    assert "sales" in result and "profit" in result
    assert "region" not in result
    assert result["sales"]["sum"] == 450

def test_empty_data():
    assert compute_basic_stats([], "sales") == {"count": 0, "sum": 0, "mean": 0, "min": 0, "max": 0}
    assert compute_summary_stats([]) == {}
```

- [ ] **Step 2: Run test to verify it fails** → FAIL (ModuleNotFoundError)

- [ ] **Step 3: Write stats.py**

```python
from typing import List, Dict, Any
import statistics

def compute_basic_stats(data: List[Dict[str, Any]], column_name: str) -> Dict[str, Any]:
    values = []
    for row in data:
        if column_name in row:
            try:
                values.append(float(row[column_name]))
            except (ValueError, TypeError):
                continue
    if not values:
        return {"count": 0, "sum": 0, "mean": 0, "min": 0, "max": 0}
    return {"count": len(values), "sum": sum(values), "mean": statistics.mean(values), "min": min(values), "max": max(values)}

def compute_summary_stats(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not data:
        return {}
    result = {}
    for column in data[0].keys():
        numeric_values = []
        for row in data:
            if column in row:
                try:
                    numeric_values.append(float(row[column]))
                except (ValueError, TypeError):
                    continue
        if numeric_values:
            result[column] = compute_basic_stats(data, column)
    return result
```

- [ ] **Step 4: Run tests** → PASS

- [ ] **Step 5: Commit**

```bash
git add stats.py tests/test_stats.py
git commit -m "feat: add statistics computation module"
```

### Task 5: Report Templates Management (GET /templates)

**Files:**
- Modify: `main.py`
- Create: `templates/weekly_digest.txt`, `templates/executive_summary.txt`, `templates/incident_report.txt`
- Modify: `tests/test_endpoints.py`

- [ ] **Step 1: Write failing test**

```python
def test_get_templates():
    response = client.get("/templates")
    assert response.status_code == 200
    data = response.json()
    names = [t["name"] for t in data["templates"]]
    assert all(n in names for n in ["weekly_digest", "executive_summary", "incident_report"])

def test_get_specific_template_content():
    response = client.get("/templates")
    weekly = next(t for t in response.json()["templates"] if t["name"] == "weekly_digest")
    assert "Weekly Digest Report" in weekly["content"]
    assert "{total_records}" in weekly["content"]
```

- [ ] **Step 2: Run test to verify it fails** → FAIL

- [ ] **Step 3: Create template files**

`templates/weekly_digest.txt`:
```txt
Weekly Digest Report
===================
Date: {date}
Total Records: {total_records}
Key Metrics:
- Average {numeric_column}: {avg_{numeric_column}}
- Total {numeric_column}: {sum_{numeric_column}}
- Minimum {numeric_column}: {min_{numeric_column}}
- Maximum {numeric_column}: {max_{numeric_column}}
```

`templates/executive_summary.txt`:
```txt
Executive Summary
=================
Period: {date}
Dataset: {filename}
Records Processed: {total_records}
Key Findings:
- Total {numeric_column}: {sum_{numeric_column}}
- Average {numeric_column}: {avg_{numeric_column}}
- Highest {numeric_column}: {max_{numeric_column}}
- Lowest {numeric_column}: {min_{numeric_column}}
```

`templates/incident_report.txt`:
```txt
Incident Report
===============
Incident Date: {date}
Affected Records: {total_records}
Incident Details:
- Primary Metric ({numeric_column}): {current_{numeric_column}}
- Expected: {expected_{numeric_column}}
- Deviation: {deviation_percentage}%
- Severity Level: {severity_level}
```

- [ ] **Step 4: Write implementation**

```python
from pathlib import Path

@app.get("/templates")
async def get_templates():
    templates_dir = Path("templates")
    templates = []
    if templates_dir.exists():
        for f in sorted(templates_dir.glob("*.txt")):
            with open(f) as fh:
                templates.append({"name": f.stem, "content": fh.read()})
    return {"templates": templates}
```

- [ ] **Step 5: Run tests** → PASS

- [ ] **Step 6: Commit**

```bash
git add main.py templates/ tests/test_endpoints.py
git commit -m "feat: add report templates management endpoint"
```

### Task 6: AI Model Abstraction Layer (ai.py)

**Files:**
- Create: `ai.py`
- Create: `tests/test_ai.py`

- [ ] **Step 1: Write failing test**

```python
from ai import generate_report
import unittest.mock as mock

def test_generate_report_success():
    with mock.patch('ai.genai') as mock_genai:
        mock_model = mock.Mock()
        mock_resp = mock.Mock()
        mock_resp.text = "Generated"
        mock_model.generate_content.return_value = mock_resp
        mock_genai.GenerativeModel.return_value = mock_model
        assert generate_report("prompt") == "Generated"

def test_generate_report_error():
    with mock.patch('ai.get_ai_model') as m:
        m.return_value.generate_content.side_effect = Exception("API Error")
        try:
            generate_report("p")
            assert False
        except Exception as e:
            assert "Failed to generate report" in str(e)
```

- [ ] **Step 2: Run test to verify it fails** → FAIL

- [ ] **Step 3: Write ai.py**

```python
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class AIModel:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(os.getenv("MODEL_NAME", "gemini-1.5-flash"))
    def generate_content(self, prompt: str) -> str:
        return self.model.generate_content(prompt).text

_ai_model = None

def get_ai_model():
    global _ai_model
    if _ai_model is None:
        _ai_model = AIModel()
    return _ai_model

def generate_report(prompt: str) -> str:
    try:
        return get_ai_model().generate_content(prompt)
    except Exception as e:
        raise Exception(f"Failed to generate report: {str(e)}")
```

- [ ] **Step 4: Run tests** → PASS

- [ ] **Step 5: Commit**

```bash
git add ai.py tests/test_ai.py
git commit -m "feat: add AI model abstraction layer"
```

### Task 7: Report Generation Endpoint (POST /reports)

**Files:**
- Modify: `main.py`
- Modify: `tests/test_endpoints.py`

- [ ] **Step 1: Write failing test**

```python
def test_generate_report():
    csv_content = b"name,sales\nAlice,100\nBob,200\nCharlie,150"
    ds = client.post("/datasets", files={"file": ("test.csv", csv_content, "text/csv")}).json()["id"]
    resp = client.post("/reports", json={"dataset_id": ds, "template_name": "weekly_digest"})
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data and "content" in data
    assert "100" in data["content"] or "200" in data["content"]

def test_generate_report_invalid_dataset():
    resp = client.post("/reports", json={"dataset_id": "x", "template_name": "weekly_digest"})
    assert resp.status_code == 404

def test_generate_report_invalid_template():
    ds = client.post("/datasets", files={"file": ("t.csv", b"a,b\n1,2", "text/csv")}).json()["id"]
    resp = client.post("/reports", json={"dataset_id": ds, "template_name": "nope"})
    assert resp.status_code == 404
```

- [ ] **Step 2: Run test to verify it fails** → FAIL

- [ ] **Step 3: Write implementation**

```python
from datetime import date
import uuid

# Module-level store for reports
reports_store = {}

@app.post("/reports")
async def generate_report_endpoint(payload: dict):
    dataset_id = payload.get("dataset_id")
    template_name = payload.get("template_name")
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found")
    dataset = datasets[dataset_id]
    template_path = Path("templates") / f"{template_name}.txt"
    if not template_path.exists():
        raise HTTPException(status_code=404, detail=f"Template '{template_name}' not found")
    template_content = template_path.read_text()
    stats = compute_summary_stats(dataset["rows"])
    replacements = {"date": str(date.today()), "total_records": str(len(dataset["rows"])), "filename": dataset["filename"]}
    for col, s in stats.items():
        replacements[f"sum_{col}"] = str(s["sum"])
        replacements[f"avg_{col}"] = str(round(s["mean"], 2))
        replacements[f"min_{col}"] = str(s["min"])
        replacements[f"max_{col}"] = str(s["max"])
        replacements[f"current_{col}"] = str(round(s["mean"], 2))
        replacements[f"expected_{col}"] = str(round(s["mean"], 2))
        replacements[f"deviation_percentage"] = "0"
        replacements[f"severity_level"] = "Low"
        if dataset["rows"]:
            first = dataset["rows"][0]
            replacements[f"max_record"] = str(first.get(col, "N/A"))
            replacements[f"min_record"] = str(first.get(col, "N/A"))
    import re
    report_content = template_content
    for k, v in replacements.items():
        report_content = report_content.replace("{" + k + "}", v)
    report_id = str(uuid.uuid4())
    reports_store[report_id] = {"dataset_id": dataset_id, "template_name": template_name, "content": report_content}
    return {"id": report_id, "dataset_id": dataset_id, "template_name": template_name, "content": report_content}
```

- [ ] **Step 4: Run tests** → PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_endpoints.py
git commit -m "feat: add report generation endpoint"
```

### Task 8: Report Export Endpoint (GET /reports/{id}/export)

**Files:**
- Modify: `main.py`
- Modify: `tests/test_endpoints.py`

- [ ] **Step 1: Write failing test**

```python
def test_export_report_markdown():
    ds = client.post("/datasets", files={"file": ("t.csv", b"a,b\n1,2", "text/csv")}).json()["id"]
    rid = client.post("/reports", json={"dataset_id": ds, "template_name": "weekly_digest"}).json()["id"]
    resp = client.get(f"/reports/{rid}/export?format=md")
    assert resp.status_code == 200
    assert "Weekly Digest Report" in resp.text

def test_export_report_html():
    ds = client.post("/datasets", files={"file": ("t.csv", b"a,b\n1,2", "text/csv")}).json()["id"]
    rid = client.post("/reports", json={"dataset_id": ds, "template_name": "weekly_digest"}).json()["id"]
    resp = client.get(f"/reports/{rid}/export?format=html")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]

def test_export_report_unsupported_format():
    ds = client.post("/datasets", files={"file": ("t.csv", b"a,b\n1,2", "text/csv")}).json()["id"]
    rid = client.post("/reports", json={"dataset_id": ds, "template_name": "weekly_digest"}).json()["id"]
    resp = client.get(f"/reports/{rid}/export?format=txt")
    assert resp.status_code == 400
```

- [ ] **Step 2: Run test to verify it fails** → FAIL

- [ ] **Step 3: Write implementation**

```python
from fastapi import Response

@app.get("/reports/{report_id}/export")
async def export_report(report_id: str, format: str = "md"):
    if report_id not in reports_store:
        raise HTTPException(status_code=404, detail="Report not found")
    content = reports_store[report_id]["content"]
    if format == "md":
        return Response(content=content, media_type="text/plain")
    elif format == "html":
        try:
            import markdown
            return Response(content=markdown.markdown(content), media_type="text/html")
        except ImportError:
            return Response(content=f"<pre>{content}</pre>", media_type="text/html")
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
```

- [ ] **Step 4: Run tests** → PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_endpoints.py
git commit -m "feat: add report export endpoint"
```

### Task 9: Frontend Development

**Files:**
- Create: `index.html`, `style.css`, `app.js`
- Create: `tests/test_frontend.py`

- [ ] **Step 1: Write failing test**

```python
import os
def test_index_html_exists():
    assert os.path.exists("index.html")
def test_app_js_exists():
    assert os.path.exists("app.js")
```

- [ ] **Step 2: Run test to verify it fails** → FAIL

- [ ] **Step 3: Create index.html**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Report Studio</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>AI Report Studio</h1>
        <div class="upload-section">
            <h2>Upload Data</h2>
            <input type="file" id="fileInput" accept=".csv,.json">
            <button id="uploadBtn">Upload File</button>
            <div id="uploadStatus"></div>
        </div>
        <div class="template-section" id="templateSection" style="display:none;">
            <h2>Select Report Template</h2>
            <select id="templateSelect"></select>
            <button id="generateBtn">Generate Report</button>
            <div id="generateStatus"></div>
        </div>
        <div class="report-section" id="reportSection" style="display:none;">
            <h2>Generated Report</h2>
            <div id="reportContent"></div>
            <div class="export-options">
                <button onclick="window.aiReportStudio.exportReport('md')">Export Markdown</button>
                <button onclick="window.aiReportStudio.exportReport('html')">Export HTML</button>
            </div>
        </div>
    </div>
    <script src="app.js"></script>
</body>
</html>
```

- [ ] **Step 4: Create style.css**

```css
body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
.container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
h1, h2 { color: #333; }
.upload-section, .template-section, .report-section { margin-bottom: 30px; padding: 20px; border: 1px solid #ddd; border-radius: 4px; }
input[type="file"], select, button { padding: 10px; margin: 5px 0; }
button { background: #007bff; color: white; border: none; cursor: pointer; border-radius: 4px; }
button:hover { background: #0056b3; }
#uploadStatus, #generateStatus { margin-top: 10px; padding: 10px; border-radius: 4px; }
.success { background: #d4edda; color: #155724; }
.error { background: #f8d7da; color: #721c24; }
#reportContent { background: #f8f9fa; padding: 20px; border-radius: 4px; white-space: pre-wrap; font-family: monospace; }
```

- [ ] **Step 5: Create app.js**

```javascript
class AIReportStudio {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8000';
        this.currentDatasetId = null;
        this.currentReportId = null;
        this.fileInput = document.getElementById('fileInput');
        this.uploadBtn = document.getElementById('uploadBtn');
        this.uploadStatus = document.getElementById('uploadStatus');
        this.templateSection = document.getElementById('templateSection');
        this.templateSelect = document.getElementById('templateSelect');
        this.generateBtn = document.getElementById('generateBtn');
        this.generateStatus = document.getElementById('generateStatus');
        this.reportSection = document.getElementById('reportSection');
        this.reportContent = document.getElementById('reportContent');
        this.uploadBtn.addEventListener('click', () => this.uploadFile());
        this.generateBtn.addEventListener('click', () => this.generateReport());
        this.fileInput.addEventListener('change', () => this.onFileSelect());
    }
    onFileSelect() {
        const file = this.fileInput.files[0];
        if (file) {
            this.uploadBtn.disabled = false;
            this.uploadStatus.textContent = `Selected: ${file.name}`;
        } else {
            this.uploadBtn.disabled = true;
        }
    }
    async uploadFile() {
        const file = this.fileInput.files[0];
        if (!file) return;
        this.uploadStatus.textContent = 'Uploading...';
        try {
            const formData = new FormData();
            formData.append('file', file);
            const response = await fetch(`${this.apiBaseUrl}/datasets`, { method: 'POST', body: formData });
            if (!response.ok) throw new Error(`Upload failed: ${response.status}`);
            const data = await response.json();
            this.currentDatasetId = data.id;
            this.uploadStatus.textContent = `Uploaded! ID: ${data.id}`;
            this.uploadStatus.className = 'success';
            await this.loadTemplates();
            this.templateSection.style.display = 'block';
        } catch (error) {
            this.uploadStatus.textContent = `Error: ${error.message}`;
            this.uploadStatus.className = 'error';
        }
    }
    async loadTemplates() {
        const response = await fetch(`${this.apiBaseUrl}/templates`);
        const data = await response.json();
        this.templateSelect.innerHTML = '';
        data.templates.forEach(t => {
            const opt = document.createElement('option');
            opt.value = t.name;
            opt.textContent = t.name.replace('_', ' ').toUpperCase();
            this.templateSelect.appendChild(opt);
        });
    }
    async generateReport() {
        if (!this.currentDatasetId) return;
        this.generateStatus.textContent = 'Generating...';
        try {
            const response = await fetch(`${this.apiBaseUrl}/reports`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ dataset_id: this.currentDatasetId, template_name: this.templateSelect.value })
            });
            if (!response.ok) throw new Error(`Failed: ${response.status}`);
            const data = await response.json();
            this.currentReportId = data.id;
            this.reportContent.textContent = data.content;
            this.reportSection.style.display = 'block';
            this.generateStatus.textContent = 'Report generated!';
            this.generateStatus.className = 'success';
        } catch (error) {
            this.generateStatus.textContent = `Error: ${error.message}`;
            this.generateStatus.className = 'error';
        }
    }
    async exportReport(format) {
        if (!this.currentReportId) return;
        const response = await fetch(`${this.apiBaseUrl}/reports/${this.currentReportId}/export?format=${format}`);
        const content = await response.text();
        const blob = new Blob([content], { type: response.headers.get('content-type') });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `report.${format}`;
        a.click();
        window.URL.revokeObjectURL(url);
    }
}
document.addEventListener('DOMContentLoaded', () => { window.aiReportStudio = new AIReportStudio(); });
```

- [ ] **Step 6: Run tests** → PASS

- [ ] **Step 7: Commit**

```bash
git add index.html style.css app.js tests/test_frontend.py
git commit -m "feat: add frontend interface"
```

### Task 10: Integration Testing and README

**Files:**
- Create: `tests/test_integration.py`
- Create: `README.md`

- [ ] **Step 1: Write integration test**

```python
def test_full_workflow():
    csv_content = b"month,sales\nJan,10000\nFeb,12000\nMar,11000"
    ds = client.post("/datasets", files={"file": ("sales.csv", csv_content, "text/csv")}).json()["id"]
    assert client.get(f"/datasets/{ds}").status_code == 200
    assert len(client.get("/templates").json()["templates"]) >= 3
    rid = client.post("/reports", json={"dataset_id": ds, "template_name": "executive_summary"}).json()["id"]
    assert "Executive Summary" in client.get(f"/reports/{rid}/export?format=md").text
```

- [ ] **Step 2: Run test** → PASS

- [ ] **Step 3: Write README.md** (project overview, setup, usage, API endpoints)

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py README.md
git commit -m "feat: add integration tests and README"
```

### Task 11: Final Verification

- [ ] **Step 1: Run full suite** `pytest -v` → all pass
- [ ] **Step 2: Verify .gitignore** excludes .env, uploads/, __pycache__
- [ ] **Step 3: Final commit**

```bash
git add -A
git commit -m "feat: complete AI Report Studio implementation"
```
