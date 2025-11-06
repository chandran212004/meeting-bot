from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Meeting, MeetingStatus
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/api/status/{meeting_id}")
async def get_meeting_status(meeting_id: str, db: Session = Depends(get_db)):
    """
    Get processing status for a meeting
    Returns: {status, progress_percentage, current_step, error_message}
    """
    try:
        # Get meeting from database
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Calculate progress percentage and current step based on status
        status_info = {
            MeetingStatus.PENDING: {"progress": 0, "step": "Waiting to start processing"},
            MeetingStatus.TRANSCRIBING: {"progress": 25, "step": "Transcribing audio to text"},
            MeetingStatus.SUMMARIZING: {"progress": 75, "step": "Generating AI summary"},
            MeetingStatus.COMPLETED: {"progress": 100, "step": "Processing completed"},
            MeetingStatus.FAILED: {"progress": 0, "step": "Processing failed"}
        }
        
        current_info = status_info.get(meeting.status, {"progress": 0, "step": "Unknown status"})
        
        response = {
            "meeting_id": meeting_id,
            "status": meeting.status.value,
            "progress_percentage": current_info["progress"],
            "current_step": current_info["step"],
            "filename": meeting.filename,
            "upload_date": meeting.upload_date.isoformat(),
            "error_message": meeting.error_message
        }
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting status for meeting {meeting_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
