from fastapi import FastAPI

app = FastAPI(title="Engineering Docs Copilot")

@app.get("/health")
def health_check():
    return{"status": "ok"}