import whisper
import ffmpeg
import os
import tempfile
from typing import Dict, Any
from config import settings
import logging

logger = logging.getLogger(__name__)

class WhisperService:
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(WhisperService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            # Ensure FFmpeg is available in PATH for Whisper
            self._setup_ffmpeg_path()
            logger.info(f"Loading Whisper model: {settings.whisper_model}")
            self._model = whisper.load_model(settings.whisper_model)
            logger.info("Whisper model loaded successfully")
    
    def _setup_ffmpeg_path(self):
        """Ensure FFmpeg is available in PATH for Whisper's internal use"""
        import shutil
        
        # Check if ffmpeg is already in PATH
        if shutil.which('ffmpeg'):
            return
        
        # Find FFmpeg and add its directory to PATH
        possible_paths = [
            r"C:\Users\Win11\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin",
            r"C:\ffmpeg\bin",
            r"C:\Program Files\ffmpeg\bin"
        ]
        
        for path in possible_paths:
            ffmpeg_exe = os.path.join(path, "ffmpeg.exe")
            if os.path.exists(ffmpeg_exe):
                # Add to PATH environment variable
                current_path = os.environ.get('PATH', '')
                if path not in current_path:
                    os.environ['PATH'] = path + os.pathsep + current_path
                    logger.info(f"Added FFmpeg to PATH: {path}")
                break
    
    def extract_audio_from_video(self, video_path: str) -> str:
        """Extract audio from video file using ffmpeg"""
        try:
            # Check if ffmpeg is available - try multiple paths
            import shutil
            ffmpeg_path = None
            
            # Try system PATH first
            if shutil.which('ffmpeg'):
                ffmpeg_path = 'ffmpeg'
            else:
                # Try common installation paths
                possible_paths = [
                    r"C:\Users\Win11\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin\ffmpeg.exe",
                    r"C:\ffmpeg\bin\ffmpeg.exe",
                    r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        ffmpeg_path = path
                        break
            
            if not ffmpeg_path:
                raise Exception("FFmpeg is not installed or not found. Please install FFmpeg to process video files.")
            
            # Create temporary audio file
            temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            temp_audio.close()
            
            # Extract audio using ffmpeg with the found path
            import subprocess
            cmd = [
                ffmpeg_path,
                '-i', video_path,
                '-acodec', 'pcm_s16le',
                '-ac', '1',
                '-ar', '16000',
                '-y',  # overwrite output
                temp_audio.name
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"FFmpeg failed: {result.stderr}")
            
            return temp_audio.name
        except Exception as e:
            logger.error(f"Error extracting audio from video: {str(e)}")
            raise Exception(f"Failed to extract audio: {str(e)}")
    
    def transcribe_file(self, file_path: str, include_speakers: bool = True) -> Dict[str, Any]:
        """
        Transcribe audio/video file using Whisper with optional speaker diarization
        Returns: {
            text: str, 
            duration: float, 
            word_count: int,
            speaker_segments: List[Dict] (if include_speakers=True),
            num_speakers: int (if include_speakers=True)
        }
        """
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Get file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            
            # If it's a video file, extract audio first
            audio_path = file_path
            temp_audio_path = None
            
            if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                logger.info("Video file detected, extracting audio...")
                temp_audio_path = self.extract_audio_from_video(file_path)
                audio_path = temp_audio_path
            
            # Transcribe using Whisper with word-level timestamps
            logger.info("Starting transcription...")
            result = self._model.transcribe(audio_path, word_timestamps=True)
            
            # Extract basic results
            text = result["text"].strip()
            duration = result.get("duration", 0)
            word_count = len(text.split()) if text else 0
            
            # Prepare return data
            transcription_result = {
                "text": text,
                "duration": duration,
                "word_count": word_count
            }
            
            # Add speaker diarization if requested
            if include_speakers:
                try:
                    logger.info("Starting AI-BASED speaker detection from transcript content...")
                    from services.ai_speaker_detection_service import ai_speaker_detection_service
                    
                    # Get transcript segments from Whisper
                    transcript_segments = result.get("segments", [])
                    
                    # Use AI to analyze transcript content for speakers and names
                    speaker_result = ai_speaker_detection_service.detect_speakers_from_transcript(
                        text, transcript_segments
                    )
                    
                    # Get the AI-detected speaker segments
                    aligned_segments = speaker_result.get("speaker_segments", [])
                    num_speakers = speaker_result.get("num_speakers", 1)
                    detected_names = speaker_result.get("detected_names", [])
                    
                    transcription_result.update({
                        "speaker_segments": aligned_segments,
                        "num_speakers": num_speakers,
                        "detected_names": detected_names
                    })
                    
                    logger.info(f"AI speaker detection completed. Detected {num_speakers} speakers")
                    if detected_names:
                        logger.info(f"Detected speaker names: {detected_names}")
                    
                except Exception as e:
                    logger.warning(f"Advanced speaker detection failed, using fallback: {e}")
                    # Add fallback speaker info
                    transcription_result.update({
                        "speaker_segments": [{"speaker": "Speaker_1", "text": text, "start": 0.0, "end": duration}],
                        "num_speakers": 1
                    })
            
            # Clean up temporary audio file if created
            if temp_audio_path and os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
            
            logger.info(f"Transcription completed. Word count: {word_count}, Duration: {duration:.2f}s")
            
            return transcription_result
            
        except Exception as e:
            logger.error(f"Error during transcription: {str(e)}")
            raise Exception(f"Transcription failed: {str(e)}")

# Singleton instance
whisper_service = WhisperService()