import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import email_analysis, url_analysis, log_analysis, correlation, assistant, reports

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="High-performance forensic analysis engine for CyberInvestigator AI."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(email_analysis.router, prefix="/api/v1")
app.include_router(url_analysis.router, prefix="/api/v1")
app.include_router(log_analysis.router, prefix="/api/v1")
app.include_router(correlation.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "OPERATIONAL",
        "docs": "/docs"
    }

@app.get("/health")
def healthcheck():
    return {
        "status": "UP",
        "engine": "Python 3.14.3 / FastAPI",
        "version": settings.VERSION
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
