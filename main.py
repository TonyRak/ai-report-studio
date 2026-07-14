from fastapi import FastAPI

app = FastAPI(title="AI Report Studio")


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "AI Report Studio is running"}
