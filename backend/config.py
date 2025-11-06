from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    database_url: str
    upload_dir: str = "backend/data/uploads"
    groq_api_key: str
    whisper_model: str = "base"
    huggingface_token: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Make upload_dir absolute path relative to project root
        if not os.path.isabs(self.upload_dir):
            backend_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(backend_dir)  # Go up one level from backend
            self.upload_dir = os.path.join(project_root, self.upload_dir)
        
        # Create upload directories if they don't exist
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(os.path.join(self.upload_dir, "../transcripts"), exist_ok=True)

settings = Settings()
