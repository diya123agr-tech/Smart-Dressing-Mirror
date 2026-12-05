
from fastapi import FastAPI

app = FastAPI(
    title="Smart Dressing Mirror AI",
    description="AI Backend for Smart Dressing Mirror",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Smart Dressing Mirror AI is running!",
        "status": "Active"
    }

@app.get("/health")
def health():
    return {
        "status": "Healthy",
        "ai_backend": "Ready"
    }
