import requests
import time
import os

print("🤖 TESTING RENAMED PROJECT: MEETING BOT")
print("=" * 60)
print("🔍 Verifying all systems work after folder rename")
print("📁 New location: c:/Users/Win11/meeting-bot")
print("🎯 Testing: Backend + Frontend + AI Features")
print("=" * 60)

def test_backend_health():
    """Test backend health"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend Health: WORKING")
            return True
        else:
            print(f"⚠️ Backend Health: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend Health: FAILED - {e}")
        return False

def test_api_docs():
    """Test API documentation"""
    try:
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API Docs: ACCESSIBLE")
            return True
        else:
            print(f"⚠️ API Docs: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Docs: FAILED - {e}")
        return False

def test_frontend():
    """Test frontend accessibility"""
    try:
        response = requests.get("http://localhost:3000", timeout=10)
        if response.status_code == 200:
            print("✅ Frontend: ACCESSIBLE")
            return True
        else:
            print(f"⚠️ Frontend: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend: FAILED - {e}")
        return False

def test_file_upload():
    """Test file upload functionality"""
    upload_dir = r"C:\Users\Win11\meeting-bot\backend\data\uploads"
    
    if not os.path.exists(upload_dir):
        print("❌ Upload directory not found")
        return None
    
    files = os.listdir(upload_dir)
    audio_files = [f for f in files if f.endswith(('.mp3', '.wav', '.m4a'))]
    
    if not audio_files:
        print("⚠️ No test audio files found")
        return None
    
    test_file = os.path.join(upload_dir, audio_files[0])
    try:
        with open(test_file, "rb") as f:
            files = {"file": ("renamed_test.mp3", f, "audio/mpeg")}
            response = requests.post("http://localhost:8000/api/upload", files=files, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            meeting_id = data.get("meeting_id")
            print(f"✅ File Upload: WORKING")
            print(f"📋 Meeting ID: {meeting_id}")
            return meeting_id
        else:
            print(f"❌ File Upload: FAILED - {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ File Upload: FAILED - {e}")
        return None

def test_ai_processing(meeting_id):
    """Test AI processing pipeline"""
    if not meeting_id:
        return False
    
    print("🤖 Testing AI Processing...")
    
    for i in range(45):
        try:
            response = requests.get(f"http://localhost:8000/api/status/{meeting_id}", timeout=5)
            if response.status_code == 200:
                status_data = response.json()
                status = status_data.get('status', 'unknown')
                print(f"   Status ({i+1}s): {status}")
                
                if status == 'completed':
                    print("✅ AI Processing: COMPLETED")
                    return True
                elif status == 'failed':
                    error_msg = status_data.get('error_message', 'Unknown error')
                    print(f"❌ AI Processing: FAILED - {error_msg}")
                    return False
                
                time.sleep(1)
            else:
                print(f"⚠️ Status check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Status check error: {e}")
            return False
    
    print("⏰ Processing timeout")
    return False

def test_ai_features(meeting_id):
    """Test AI features"""
    if not meeting_id:
        return False
    
    # Test AI transcript with speaker detection
    try:
        response = requests.get(f"http://localhost:8000/api/transcript/{meeting_id}", timeout=10)
        if response.status_code == 200:
            transcript_data = response.json()
            print("✅ AI Transcript: WORKING")
            print(f"   🎤 Speakers: {transcript_data.get('num_speakers', 'N/A')}")
            print(f"   📋 Segments: {len(transcript_data.get('speaker_segments', []))}")
            print(f"   🏷️ Names: {transcript_data.get('detected_names', [])}")
        else:
            print(f"❌ AI Transcript: FAILED - {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ AI Transcript: FAILED - {e}")
        return False
    
    # Test AI summary
    try:
        response = requests.get(f"http://localhost:8000/api/summary/{meeting_id}", timeout=10)
        if response.status_code == 200:
            summary_data = response.json()
            print("✅ AI Summary: WORKING")
            print(f"   📄 Length: {len(summary_data.get('summary_text', ''))}")
            print(f"   🔑 Key points: {len(summary_data.get('key_points', []))}")
            print(f"   ✅ Action items: {len(summary_data.get('action_items', []))}")
        else:
            print(f"❌ AI Summary: FAILED - {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ AI Summary: FAILED - {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🚀 Starting comprehensive test of renamed project...")
    
    results = {
        'backend_health': test_backend_health(),
        'api_docs': test_api_docs(),
        'frontend': test_frontend(),
    }
    
    # Test upload and AI processing
    meeting_id = test_file_upload()
    if meeting_id:
        results['file_upload'] = True
        results['ai_processing'] = test_ai_processing(meeting_id)
        if results['ai_processing']:
            results['ai_features'] = test_ai_features(meeting_id)
        else:
            results['ai_features'] = False
    else:
        results['file_upload'] = False
        results['ai_processing'] = False
        results['ai_features'] = False
    
    # Print results
    print("\n" + "=" * 60)
    print("📊 RENAMED PROJECT TEST RESULTS")
    print("=" * 60)
    
    for component, status in results.items():
        status_icon = "✅" if status else "❌"
        component_name = component.replace('_', ' ').title()
        print(f"{status_icon} {component_name}: {'PASSED' if status else 'FAILED'}")
    
    passed_tests = sum(results.values())
    total_tests = len(results)
    success_rate = (passed_tests / total_tests) * 100
    
    print(f"\n📈 Overall Success Rate: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
    
    if success_rate >= 85:
        print("🎉 PROJECT RENAME: SUCCESSFUL!")
        print("✅ Meeting Bot is fully operational in new location")
    else:
        print("⚠️ PROJECT RENAME: Issues detected")
    
    print(f"\n🔗 Access URLs:")
    print(f"   🤖 Meeting Bot Backend: http://localhost:8000")
    print(f"   🌐 Meeting Bot Frontend: http://localhost:3000")
    print(f"   📚 API Documentation: http://localhost:8000/docs")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
