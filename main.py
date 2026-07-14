import csv
import io
import json
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile

app = FastAPI(title="AI Report Studio")

datasets = {}


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Report Studio is running"}


@app.post("/datasets")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.endswith((".csv", ".json")):
        raise HTTPException(
            status_code=400, detail="Only CSV and JSON files are supported"
        )

    content = await file.read()

    if file.filename.endswith(".csv"):
        try:
            text = content.decode("utf-8")
            reader = csv.DictReader(io.StringIO(text))
            rows = [dict(row) for row in reader]
            columns = list(reader.fieldnames or [])
        except (UnicodeDecodeError, csv.Error) as exc:
            raise HTTPException(
                status_code=400, detail=f"Failed to parse CSV file: {exc}"
            )
    else:  # .json
        try:
            data = json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HTTPException(
                status_code=400, detail=f"Failed to parse JSON file: {exc}"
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
            columns = list(data[0].keys())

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
