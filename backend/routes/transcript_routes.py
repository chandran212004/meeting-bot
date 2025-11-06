from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from database import get_db
from models import Meeting, Transcript, MeetingStatus
import os
from config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/api/transcript/{meeting_id}")
async def get_transcript(meeting_id: str, db: Session = Depends(get_db)):
    """
    Get transcript for a meeting
    Returns: {meeting_id, transcript_text, word_count, created_at}
    """
    try:
        # Get meeting from database
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Check if meeting is completed or has transcript
        if meeting.status not in [MeetingStatus.SUMMARIZING, MeetingStatus.COMPLETED]:
            raise HTTPException(
                status_code=400, 
                detail=f"Transcript not available. Current status: {meeting.status.value}"
            )
        
        # Get transcript from database
        transcript = db.query(Transcript).filter(Transcript.meeting_id == meeting_id).first()
        
        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")
        
        return {
            "meeting_id": meeting_id,
            "transcript_text": transcript.full_text,
            "word_count": transcript.word_count,
            "speaker_segments": transcript.speaker_segments,
            "num_speakers": transcript.num_speakers,
            "detected_names": transcript.detected_names or [],
            "created_at": transcript.created_at.isoformat(),
            "filename": meeting.filename
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting transcript for meeting {meeting_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/api/transcript/{meeting_id}/download")
async def download_transcript(meeting_id: str, db: Session = Depends(get_db)):
    """
    Download transcript as a text file
    """
    try:
        # Get meeting from database
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Get transcript from database
        transcript = db.query(Transcript).filter(Transcript.meeting_id == meeting_id).first()
        
        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")
        
        # Create filename for download
        safe_filename = f"transcript_{meeting.filename.rsplit('.', 1)[0]}.txt"
        
        # Return transcript as downloadable file
        return Response(
            content=transcript.full_text,
            media_type="text/plain",
            headers={"Content-Disposition": f"attachment; filename={safe_filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading transcript for meeting {meeting_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
