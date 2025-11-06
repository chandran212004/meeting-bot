# Meeting Bot

Convert audio/video recordings to text transcripts with AI-powered summaries, key points, and action items.

## Features

- **Audio/Video Transcription**: Convert meeting recordings to accurate text using OpenAI Whisper
- **AI-Powered Summaries**: Generate intelligent summaries with key points and action items using Groq's Llama model
- **Multiple File Formats**: Support for MP3, MP4, WAV, and M4A files (up to 500MB)
- **Real-time Processing**: Track progress with live status updates
- **Modern UI**: Clean, responsive React interface with drag-and-drop upload
- **Meeting History**: Browse and search through past meetings
- **Download Transcripts**: Export transcripts as text files

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Database ORM with PostgreSQL
- **OpenAI Whisper**: Local speech-to-text transcription
- **Groq API**: AI summarization with Llama 3.1 8B model
- **FFmpeg**: Video/audio processing

### Frontend
- **React 18**: Modern UI framework
- **Vite**: Fast build tool and dev server
- **TailwindCSS**: Utility-first CSS framework
- **React Router**: Client-side routing
- **Axios**: HTTP client for API calls
- **React Dropzone**: File upload with drag-and-drop

## Prerequisites

1. **Python 3.10+**
2. **Node.js 18+** and npm
3. **PostgreSQL 12+**
4. **FFmpeg** (for video file support)
5. **Groq API Key** (free at https://console.groq.com)

## Installation

### 1. Clone Repository
```bash
git clone <repository-url>
cd meeting-ai-assistant
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Database Setup
1. Create PostgreSQL database:
```sql
CREATE DATABASE meeting_db;
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Update `.env` file:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/meeting_db
UPLOAD_DIR=backend/data/uploads
GROQ_API_KEY=your_groq_api_key_here
WHISPER_MODEL=base
```

#### Get Groq API Key
1. Visit https://console.groq.com
2. Sign up for free account
3. Generate API key
4. Add to `.env` file

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Install FFmpeg

#### Windows
Download from https://ffmpeg.org/download.html and add to PATH

#### macOS
```bash
brew install ffmpeg
```

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install ffmpeg
```

## Running the Application

### 1. Start Backend Server
```bash
cd backend
python main.py
```
Backend will run on http://localhost:8000

### 2. Start Frontend Development Server
```bash
cd frontend
npm run dev
```
Frontend will run on http://localhost:3000

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation.

### Key Endpoints

- `POST /api/upload` - Upload audio/video file
- `GET /api/status/{meeting_id}` - Get processing status
- `GET /api/transcript/{meeting_id}` - Get transcript
- `GET /api/summary/{meeting_id}` - Get AI summary
- `GET /api/meetings` - List all meetings

## Usage

1. **Upload File**: Drag and drop or select an audio/video file
2. **Monitor Progress**: Track transcription and summarization progress
3. **View Results**: See transcript, summary, key points, and action items
4. **Download**: Export transcript as text file
5. **Browse History**: View and search past meetings

## File Support

- **Audio**: MP3, WAV, M4A
- **Video**: MP4 (audio will be extracted)
- **Size Limit**: 500MB per file
- **Duration**: No specific limit (processing time scales with length)

## Processing Times

Typical processing times on modern hardware:
- 10-minute meeting: ~2-3 minutes
- 30-minute meeting: ~5-7 minutes  
- 60-minute meeting: ~10-15 minutes

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify PostgreSQL is running
   - Check DATABASE_URL in .env file
   - Ensure database exists

2. **Whisper Model Download**
   - First run downloads the model (~140MB for base model)
   - Ensure stable internet connection
   - Check disk space

3. **FFmpeg Not Found**
   - Install FFmpeg and add to system PATH
   - Restart terminal/command prompt

4. **Groq API Errors**
   - Verify API key is correct
   - Check rate limits (free tier: 30 requests/minute)
   - Ensure stable internet connection

### Performance Tips

1. **Whisper Model Selection**
   - `tiny`: Fastest, lower accuracy
   - `base`: Good balance (default)
   - `small`: Better accuracy, slower
   - `medium`: High accuracy, much slower

2. **Database Optimization**
   - Use SSD storage for better performance
   - Consider connection pooling for production

## Development

### Backend Structure
```
backend/
├── main.py              # FastAPI application
├── config.py            # Settings and configuration
├── database.py          # Database connection
├── models.py            # SQLAlchemy models
├── routes/              # API route handlers
├── services/            # Business logic services
└── data/               # File storage
```

### Frontend Structure
```
frontend/src/
├── main.jsx            # React entry point
├── App.jsx             # Main application component
├── components/         # Reusable UI components
├── pages/              # Page components
└── utils/              # API client and utilities
```

## Production Deployment

### Backend
- Use production WSGI server (Gunicorn + Uvicorn)
- Set up proper database connection pooling
- Configure file storage (local or cloud)
- Set up monitoring and logging

### Frontend
- Build for production: `npm run build`
- Serve static files with nginx or CDN
- Configure proper API base URL

### Security
- Use HTTPS in production
- Secure API keys and database credentials
- Implement rate limiting
- Add input validation and sanitization

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
1. Check troubleshooting section above
2. Review API documentation at /docs
3. Check application logs for error details