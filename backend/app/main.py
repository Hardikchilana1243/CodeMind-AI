
from fastapi import FastAPI
from app.api.repositories import router as repository_router
app = FastAPI(
    title="CodeMind AI",
    description= "AI-powered GitHub Repository Intelligence Platform",
    version= "0.1.0"
)
app.include_router(repository_router)
@app.get("/")
def root():
    return {"message": "Welcome to CodeMind AI"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
