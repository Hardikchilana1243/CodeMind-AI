from fastapi import FastAPI 

app = FastAPI(
    title="CodeMind AI",
    description= "AI-powered GitHub Repository Intelligence Platform",
    version= "0.1.0"
)

@app.get("/")
def root():
    return {"message": "Welcome to CodeMind AI"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
