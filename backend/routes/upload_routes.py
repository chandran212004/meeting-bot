import os
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models import Meeting, MeetingStatus
from services.processing_service import processing_service
from config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Allowed file extensions and max file size
ALLOWED_EXTENSIONS = {'.mp3', '.mp4', '.wav', '.m4a'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

@router.post("/api/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload audio/video file and start background processing
    Returns meeting_id for tracking progress
    """
    try:
        # Validate file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file format. Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)}MB"
            )
        
        # Generate unique meeting ID and file path
        meeting_id = str(uuid.uuid4())
        safe_filename = f"{meeting_id}_{file.filename}"
        file_path = os.path.join(settings.upload_dir, safe_filename)
        
        # Ensure upload directory exists
        os.makedirs(settings.upload_dir, exist_ok=True)
        
        # Save uploaded file
        try:
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
        except Exception as e:
            logger.error(f"Failed to save uploaded file: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to save uploaded file")
        
        # Create meeting record in database
        try:
            meeting = Meeting(
                id=meeting_id,
                filename=file.filename,
                file_path=file_path,
                status=MeetingStatus.PENDING
            )
            db.add(meeting)
            db.commit()
            
        except Exception as e:
            # Clean up uploaded file if database operation fails
            if os.path.exists(file_path):
                os.remove(file_path)
            logger.error(f"Failed to create meeting record: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to create meeting record")
        
        # Start background processing (pass meeting_id only, not db session)
        background_tasks.add_task(processing_service.process_meeting, meeting_id)
        
        logger.info(f"File uploaded successfully. Meeting ID: {meeting_id}")
        
        return {
            "meeting_id": meeting_id,
            "filename": file.filename,
            "status": "uploaded",
            "message": "File uploaded successfully. Processing started."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")