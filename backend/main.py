from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import create_tables
from routes.upload_routes import router as upload_router
from routes.status_routes import router as status_router
from routes.transcript_routes import router as transcript_router
from routes.summary_routes import router as summary_router
from routes.meetings_routes import router as meetings_router
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Meeting Bot API",
    description="Convert audio/video to text with AI summary",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload_router)
app.include_router(status_router)
app.include_router(transcript_router)
app.include_router(summary_router)
app.include_router(meetings_router)

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    logger.info("Starting AI Meeting Assistant API...")
    create_tables()
    logger.info("Database tables created/verified")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI Meeting Assistant API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)