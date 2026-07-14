from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_upload_csv_file():
    csv_content = b"name,value\nAlice,100\nBob,200\nCharlie,300"
    response = client.post(
        "/datasets",
        files={"file": ("data.csv", csv_content, "text/csv")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["columns"] == ["name", "value"]
    assert data["row_count"] == 3
    assert data["filename"] == "data.csv"
    assert "id" in data


def test_upload_json_file():
    json_content = b'[{"name":"Alice","value":100},{"name":"Bob","value":200}]'
    response = client.post(
        "/datasets",
        files={"file": ("data.json", json_content, "application/json")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["columns"] == ["name", "value"]
    assert data["row_count"] == 2


def test_upload_invalid_file_type():
    response = client.post(
        "/datasets",
        files={"file": ("data.txt", b"some text", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Only CSV and JSON files are supported"}
