import os
from sqlalchemy.orm import Session
from models import Meeting, Transcript, Summary, MeetingStatus
from services.whisper_service import whisper_service
from services.groq_service import groq_service
from database import SessionLocal
from config import settings
import logging

logger = logging.getLogger(__name__)

class ProcessingService:
    def __init__(self):
        pass
    
    async def process_meeting(self, meeting_id: str):
        """
        Background processing pipeline for a meeting:
        1. Update status to transcribing
        2. Transcribe audio using Whisper
        3. Save transcript to DB and file
        4. Update status to summarizing
        5. Generate summary using Groq
        6. Save summary to DB
        7. Update status to completed
        """
        # Create new database session for background task
        db = SessionLocal()
        try:
            # Get meeting from database
            meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
            if not meeting:
                logger.error(f"Meeting not found: {meeting_id}")
                return
            
            logger.info(f"Starting processing for meeting: {meeting_id}")
            
            # Step 1: Update status to transcribing
            meeting.status = MeetingStatus.TRANSCRIBING
            db.commit()
            logger.info(f"Status updated to TRANSCRIBING for meeting: {meeting_id}")
            
            # Step 2: Transcribe audio using Whisper
            try:
                transcription_result = whisper_service.transcribe_file(meeting.file_path)
                transcript_text = transcription_result["text"]
                word_count = transcription_result["word_count"]
                
                if not transcript_text.strip():
                    raise Exception("Transcription resulted in empty text")
                
            except Exception as e:
                logger.error(f"Transcription failed for meeting {meeting_id}: {str(e)}")
                meeting.status = MeetingStatus.FAILED
                meeting.error_message = f"Transcription failed: {str(e)}"
                db.commit()
                return
            
            # Step 3: Save transcript to database and file
            try:
                # Save to database with speaker information
                transcript = Transcript(
                    meeting_id=meeting_id,
                    full_text=transcript_text,
                    word_count=word_count,
                    speaker_segments=transcription_result.get("speaker_segments"),
                    num_speakers=transcription_result.get("num_speakers"),
                    detected_names=transcription_result.get("detected_names", [])
                )
                db.add(transcript)
                db.commit()
                
                # Save to text file
                transcript_dir = os.path.join(settings.upload_dir, "../transcripts")
                os.makedirs(transcript_dir, exist_ok=True)
                transcript_file_path = os.path.join(transcript_dir, f"{meeting_id}.txt")
                
                with open(transcript_file_path, 'w', encoding='utf-8') as f:
                    # Write speaker-separated transcript if available
                    speaker_segments = transcription_result.get("speaker_segments")
                    if speaker_segments:
                        f.write("MEETING TRANSCRIPT WITH SPEAKERS\n")
                        f.write("=" * 50 + "\n\n")
                        
                        current_speaker = None
                        for segment in speaker_segments:
                            speaker = segment.get("speaker", "Unknown")
                            text = segment.get("text", "").strip()
                            
                            if text:
                                if speaker != current_speaker:
                                    f.write(f"\n{speaker}:\n")
                                    current_speaker = speaker
                                f.write(f"{text}\n")
                    else:
                        # Fallback to plain text
                        f.write(transcript_text)
                
                logger.info(f"Transcript saved for meeting: {meeting_id}")
                
            except Exception as e:
                logger.error(f"Failed to save transcript for meeting {meeting_id}: {str(e)}")
                meeting.status = MeetingStatus.FAILED
                meeting.error_message = f"Failed to save transcript: {str(e)}"
                db.commit()
                return
            
            # Step 4: Update status to summarizing
            meeting.status = MeetingStatus.SUMMARIZING
            db.commit()
            logger.info(f"Status updated to SUMMARIZING for meeting: {meeting_id}")
            
            # Step 5: Generate summary using Groq
            try:
                summary_result = groq_service.generate_summary(transcript_text)
                
            except Exception as e:
                logger.error(f"Summary generation failed for meeting {meeting_id}: {str(e)}")
                meeting.status = MeetingStatus.FAILED
                meeting.error_message = f"Summary generation failed: {str(e)}"
                db.commit()
                return
            
            # Step 6: Save summary to database
            try:
                summary = Summary(
                    meeting_id=meeting_id,
                    summary_text=summary_result["summary"],
                    key_points=summary_result["key_points"],
                    action_items=summary_result["action_items"],
                    next_steps=summary_result.get("next_steps", [])
                )
                db.add(summary)
                db.commit()
                
                logger.info(f"Summary saved for meeting: {meeting_id}")
                
            except Exception as e:
                logger.error(f"Failed to save summary for meeting {meeting_id}: {str(e)}")
                meeting.status = MeetingStatus.FAILED
                meeting.error_message = f"Failed to save summary: {str(e)}"
                db.commit()
                return
            
            # Step 7: Update status to completed
            meeting.status = MeetingStatus.COMPLETED
            meeting.error_message = None  # Clear any previous error
            db.commit()
            
            logger.info(f"Processing completed successfully for meeting: {meeting_id}")
            
        except Exception as e:
            logger.error(f"Unexpected error processing meeting {meeting_id}: {str(e)}")
            try:
                meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
                if meeting:
                    meeting.status = MeetingStatus.FAILED
                    meeting.error_message = f"Unexpected error: {str(e)}"
                    db.commit()
            except Exception as db_error:
                logger.error(f"Failed to update meeting status after error: {str(db_error)}")
        finally:
            # Always close the database session
            db.close()

# Service instance
processing_service = ProcessingService()
