from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import traceback
import uvicorn
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.routes import chat, files, analysis
from api.middleware.cors import setup_cors

app = FastAPI(
    title="3GPP Rel17 AI Assistant API",
    description="Advanced Physical Layer Engineering Support API",
    version="1.0.0"
)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])

@app.get("/")
async def root():
    return {"message": "3GPP Rel17 AI Assistant API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    """Handle validation errors gracefully"""
    try:
        error_messages = []
        for error in exc.errors():
            field = error.get("loc", ["unknown"])[-1]
            message = error.get("msg", "validation error")
            error_messages.append(f"{field}: {message}")
        
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Validation failed",
                "errors": error_messages,
                "message": "Please check your request format"
            }
        )
    except Exception as e:
        # Fallback for encoding errors
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Request validation failed",
                "message": "Invalid request format"
            }
        )

if __name__ == "__main__":
    uvicorn.run(
        "main:app", 
        host="127.0.0.1", 
        port=8000, 
        reload=True,
        log_level="info"
    )
