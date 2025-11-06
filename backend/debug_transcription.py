import os
import whisper
from config import settings

print("🔍 Debugging Whisper Transcription Issue")
print("=" * 50)

# Check upload directory and files
upload_dir = r"C:\Users\Win11\meeting-ai-assistant\backend\data\uploads"
print(f"📁 Upload directory: {upload_dir}")
print(f"📁 Directory exists: {os.path.exists(upload_dir)}")

if os.path.exists(upload_dir):
    files = os.listdir(upload_dir)
    print(f"📁 Files found: {len(files)}")
    for file in files:
        file_path = os.path.join(upload_dir, file)
        file_size = os.path.getsize(file_path)
        print(f"   - {file} ({file_size} bytes)")

# Test Whisper model loading
print(f"\n🤖 Testing Whisper model loading...")
print(f"🤖 Model: {settings.whisper_model}")

try:
    model = whisper.load_model(settings.whisper_model)
    print("✅ Whisper model loaded successfully")
    
    # Test with the first audio file
    if os.path.exists(upload_dir):
        audio_files = [f for f in os.listdir(upload_dir) if f.endswith(('.mp3', '.wav', '.m4a'))]
        if audio_files:
            test_file = os.path.join(upload_dir, audio_files[0])
            print(f"\n🎵 Testing transcription with: {audio_files[0]}")
            print(f"🎵 File path: {test_file}")
            print(f"🎵 File exists: {os.path.exists(test_file)}")
            print(f"🎵 File size: {os.path.getsize(test_file)} bytes")
            
            # Try direct Whisper transcription
            try:
                print("🎵 Starting transcription...")
                result = model.transcribe(test_file)
                print("🎉 SUCCESS! Transcription completed:")
                print(f"   Text: {result['text']}")
                print(f"   Language: {result.get('language', 'unknown')}")
            except Exception as e:
                print(f"❌ Direct transcription failed: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("❌ No audio files found")
    else:
        print("❌ Upload directory not found")
        
except Exception as e:
    print(f"❌ Model loading failed: {e}")
    import traceback
    traceback.print_exc()

print("=" * 50)
