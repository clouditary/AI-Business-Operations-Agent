from fastapi import FastAPI

app = FastAPI(title="AI Business Operations Agent")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Business Operations Agent is running"}

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":"Ai business operation agent"
    }