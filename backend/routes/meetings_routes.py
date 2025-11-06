from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database import get_db
from models import Meeting
from typing import Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/api/meetings")
async def get_meetings(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by filename"),
    db: Session = Depends(get_db)
):
    """
    Get list of all meetings with pagination and search
    Returns: {meetings: [], total_count: int, page: int, limit: int}
    """
    try:
        # Build query
        query = db.query(Meeting)
        
        # Apply search filter if provided
        if search:
            query = query.filter(Meeting.filename.ilike(f"%{search}%"))
        
        # Get total count for pagination
        total_count = query.count()
        
        # Apply pagination and ordering
        meetings = (
            query
            .order_by(desc(Meeting.upload_date))
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )
        
        # Format response
        meeting_list = []
        for meeting in meetings:
            meeting_data = {
                "id": str(meeting.id),
                "filename": meeting.filename,
                "status": meeting.status.value,
                "upload_date": meeting.upload_date.isoformat(),
                "error_message": meeting.error_message
            }
            meeting_list.append(meeting_data)
        
        return {
            "meetings": meeting_list,
            "total_count": total_count,
            "page": page,
            "limit": limit,
            "total_pages": (total_count + limit - 1) // limit
        }
        
    except Exception as e:
        logger.error(f"Error getting meetings list: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/api/meetings/{meeting_id}")
async def get_meeting_details(meeting_id: str, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific meeting
    """
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        return {
            "id": str(meeting.id),
            "filename": meeting.filename,
            "status": meeting.status.value,
            "upload_date": meeting.upload_date.isoformat(),
            "error_message": meeting.error_message,
            "has_transcript": meeting.transcript is not None,
            "has_summary": meeting.summary is not None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting meeting details for {meeting_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
