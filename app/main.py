# app/main.py (Versi Sederhana)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

# Buat aplikasi
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Test endpoint
@app.get("/")
async def root():
    return {"message": "API is running!"}

@app.get("/api/v1/health")
async def health():
    return {"status": "ok"}

# Untuk development
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)