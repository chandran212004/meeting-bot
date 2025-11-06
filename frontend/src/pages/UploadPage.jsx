import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { FileAudio, Upload as UploadIcon } from 'lucide-react'
import FileUpload from '../components/FileUpload'
import LoadingSpinner from '../components/LoadingSpinner'
import { uploadFile } from '../utils/api'

const UploadPage = () => {
  const [selectedFile, setSelectedFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleFileSelect = (file) => {
    setSelectedFile(file)
    setError('')
  }

  const handleUpload = async () => {
    if (!selectedFile) return

    setIsUploading(true)
    setError('')
    setUploadProgress(0)

    try {
      const result = await uploadFile(selectedFile, (progressEvent) => {
        const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
        setUploadProgress(progress)
      })

      // Redirect to status page
      navigate(`/status/${result.meeting_id}`)
    } catch (err) {
      setError(err.message || 'Upload failed. Please try again.')
      setIsUploading(false)
      setUploadProgress(0)
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="flex justify-center mb-4">
          <div className="p-3 bg-primary-100 rounded-full">
            <FileAudio className="h-8 w-8 text-primary-600" />
          </div>
        </div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Upload Your Meeting Recording
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Upload your audio or video file and let AI transcribe it and generate a comprehensive summary with key points and action items.
        </p>
      </div>

      {/* Upload Section */}
      <div className="card p-8 mb-6">
        <FileUpload 
          onFileSelect={handleFileSelect}
          isUploading={isUploading}
        />

        {/* Upload Progress */}
        {isUploading && (
          <div className="mt-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">
                Uploading...
              </span>
              <span className="text-sm text-gray-500">
                {uploadProgress}%
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {/* Upload Button */}
        {selectedFile && !isUploading && (
          <div className="mt-6 flex justify-center">
            <button
              onClick={handleUpload}
              className="btn-primary flex items-center space-x-2 px-8 py-3 text-lg"
            >
              <UploadIcon className="h-5 w-5" />
              <span>Start Processing</span>
            </button>
          </div>
        )}

        {/* Loading State */}
        {isUploading && (
          <div className="mt-6">
            <LoadingSpinner size="lg" text="Uploading and starting processing..." />
          </div>
        )}
      </div>

      {/* Features */}
      <div className="grid md:grid-cols-3 gap-6">
        <div className="text-center p-6">
          <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <FileAudio className="h-6 w-6 text-blue-600" />
          </div>
          <h3 className="font-semibold text-gray-900 mb-2">Audio Transcription</h3>
          <p className="text-gray-600 text-sm">
            Accurate speech-to-text conversion using advanced AI models
          </p>
        </div>

        <div className="text-center p-6">
          <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <UploadIcon className="h-6 w-6 text-green-600" />
          </div>
          <h3 className="font-semibold text-gray-900 mb-2">AI Summary</h3>
          <p className="text-gray-600 text-sm">
            Intelligent summarization with key points and action items
          </p>
        </div>

        <div className="text-center p-6">
          <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <FileAudio className="h-6 w-6 text-purple-600" />
          </div>
          <h3 className="font-semibold text-gray-900 mb-2">Multiple Formats</h3>
          <p className="text-gray-600 text-sm">
            Support for MP3, MP4, WAV, and M4A files up to 500MB
          </p>
        </div>
      </div>
    </div>
  )
}

export default UploadPage