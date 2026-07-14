import csv
import glob
import io
import json
import os
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile

app = FastAPI(title="AI Report Studio")

datasets = {}


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Report Studio is running"}


@app.post("/datasets")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".csv", ".json")):
        raise HTTPException(
            status_code=400, detail="Only CSV and JSON files are supported"
        )

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413, detail="File too large (max 10 MB)"
        )

    text = content.decode("utf-8")

    if file.filename.lower().endswith(".csv"):
        try:
            reader = csv.DictReader(io.StringIO(text))
            rows = [dict(row) for row in reader]
            columns = list(reader.fieldnames or [])
        except (UnicodeDecodeError, csv.Error) as exc:
            print(f"Failed to parse CSV file: {exc}")
            raise HTTPException(
                status_code=400, detail="Failed to parse CSV file"
            )
    else:  # .json
        try:
            data = json.loads(text)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(f"Failed to parse JSON file: {exc}")
            raise HTTPException(
                status_code=400, detail="Failed to parse JSON file"
            )
        if not isinstance(data, list):
            raise HTTPException(
                status_code=400, detail="JSON must be an array of objects"
            )
        if not all(isinstance(item, dict) for item in data):
            raise HTTPException(
                status_code=400, detail="JSON must be an array of objects"
            )
        if not data:
            rows = []
            columns = []
        else:
            rows = data
            columns = sorted({k for row in rows for k in row.keys()})

    file_id = str(uuid.uuid4())
    datasets[file_id] = {
        "filename": file.filename,
        "content_type": file.content_type,
        "rows": rows,
        "columns": columns,
    }

    return {
        "id": file_id,
        "filename": file.filename,
        "columns": columns,
        "row_count": len(rows),
    }


@app.get("/datasets/{file_id}")
def get_dataset(file_id: str):
    dataset = datasets.get(file_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "id": file_id,
        "filename": dataset["filename"],
        "columns": dataset["columns"],
        "rows": dataset["rows"],
    }


@app.get("/templates")
def get_templates():
    templates_dir = os.path.join(os.path.dirname(__file__), "templates")
    if not os.path.isdir(templates_dir):
        return {"templates": []}

    results = []
    for path in glob.glob(os.path.join(templates_dir, "*.txt")):
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, "r", encoding="utf-8") as fh:
            results.append({"name": name, "content": fh.read()})

    results.sort(key=lambda t: t["name"])
    return {"templates": results}
