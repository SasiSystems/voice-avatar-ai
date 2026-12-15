from core.settings import Settings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

settings = Settings.from_environment()
app = FastAPI(title="Voice Avatar AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=[],
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Report that the API process is available."""
    return {"status": "ok"}