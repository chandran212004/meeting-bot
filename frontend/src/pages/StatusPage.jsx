import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { AlertCircle, CheckCircle, Clock, TrendingUp } from 'lucide-react'
import ProgressIndicator from '../components/ProgressIndicator'
import LoadingSpinner from '../components/LoadingSpinner'
import { getMeetingStatus } from '../utils/api'

const StatusPage = () => {
  const { meetingId } = useParams()
  const navigate = useNavigate()
  const [status, setStatus] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!meetingId) {
      navigate('/')
      return
    }

    const pollStatus = async () => {
      try {
        const statusData = await getMeetingStatus(meetingId)
        setStatus(statusData)
        setError('')

        // Redirect to results page when completed
        if (statusData.status === 'completed') {
          setTimeout(() => {
            navigate(`/results/${meetingId}`)
          }, 2000) // Wait 2 seconds to show completion
        }
      } catch (err) {
        setError(err.message || 'Failed to get status')
      } finally {
        setLoading(false)
      }
    }

    // Initial poll
    pollStatus()

    // Set up polling interval (every 2 seconds)
    const interval = setInterval(pollStatus, 2000)

    // Cleanup interval on unmount
    return () => clearInterval(interval)
  }, [meetingId, navigate])

  const getStatusIcon = () => {
    if (!status) return null

    switch (status.status) {
      case 'completed':
        return <CheckCircle className="h-8 w-8 text-green-500" />
      case 'failed':
        return <AlertCircle className="h-8 w-8 text-red-500" />
      default:
        return <Clock className="h-8 w-8 text-primary-600" />
    }
  }

  const getStatusMessage = () => {
    if (!status) return 'Loading...'

    switch (status.status) {
      case 'pending':
        return 'Your file is in the queue for processing'
      case 'transcribing':
        return 'Converting speech to text using AI'
      case 'summarizing':
        return 'Generating intelligent summary and action items'
      case 'completed':
        return 'Processing completed successfully! Redirecting to results...'
      case 'failed':
        return status.error_message || 'Processing failed'
      default:
        return 'Processing your meeting recording'
    }
  }

  const getCurrentStep = () => {
    if (!status) return 'upload'

    switch (status.status) {
      case 'pending':
        return 'upload'
      case 'transcribing':
        return 'transcribe'
      case 'summarizing':
        return 'summarize'
      case 'completed':
        return 'done'
      case 'failed':
        return 'transcribe' // Show where it failed
      default:
        return 'upload'
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 flex items-center justify-center">
        <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-12">
          <LoadingSpinner size="xl" text="Connecting to your meeting..." variant="modern" />
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Enhanced Header */}
        <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-8 mb-8">
          <div className="text-center">
            <div className="flex justify-center mb-6">
              <div className="p-4 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-2xl shadow-lg">
                {getStatusIcon()}
              </div>
            </div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-gray-900 to-gray-600 bg-clip-text text-transparent mb-3">
              Processing Your Meeting
            </h1>
            <p className="text-xl text-gray-600 font-medium">
              {status?.filename || 'Your file'}
            </p>
          </div>
        </div>

        {/* Enhanced Progress Indicator */}
        <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-8 mb-8">
          <ProgressIndicator 
            currentStep={getCurrentStep()}
            status={status?.status}
          />
          
          <div className="mt-8 text-center">
            <div className="mb-6">
              <div className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent mb-4">
                {status?.progress_percentage || 0}%
              </div>
              <div className="w-full bg-gray-200 rounded-full h-4 shadow-inner">
                <div
                  className={`h-4 rounded-full transition-all duration-500 shadow-lg ${
                    status?.status === 'failed' 
                      ? 'bg-gradient-to-r from-red-500 to-pink-500' 
                      : 'bg-gradient-to-r from-indigo-500 to-purple-600'
                  }`}
                  style={{ width: `${status?.progress_percentage || 0}%` }}
                />
              </div>
            </div>
            
            <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl p-6 mb-4">
              <p className="text-xl font-semibold text-gray-800 mb-2">
                {getStatusMessage()}
              </p>
              
              {status?.current_step && (
                <p className="text-sm text-gray-600 bg-white/70 rounded-full px-4 py-2 inline-block">
                  Current step: {status.current_step}
                </p>
              )}
            </div>
          </div>
        </div>

        {/* Enhanced Error Details */}
        {status?.status === 'failed' && status?.error_message && (
          <div className="bg-white rounded-3xl shadow-2xl border border-red-200 p-8 mb-8">
            <div className="flex items-start space-x-4">
              <div className="p-3 bg-gradient-to-r from-red-500 to-pink-500 rounded-2xl">
                <AlertCircle className="h-6 w-6 text-white" />
              </div>
              <div className="flex-1">
                <h3 className="text-2xl font-bold text-red-800 mb-3">Processing Failed</h3>
                <div className="bg-gradient-to-r from-red-50 to-pink-50 rounded-xl p-4 mb-6">
                  <p className="text-red-700 text-lg">{status.error_message}</p>
                </div>
                <button
                  onClick={() => navigate('/')}
                  className="bg-gradient-to-r from-red-500 to-pink-500 hover:from-red-600 hover:to-pink-600 text-white px-8 py-3 rounded-xl font-semibold transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                >
                  Try Another File
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Enhanced Success Message */}
        {status?.status === 'completed' && (
          <div className="bg-white rounded-3xl shadow-2xl border border-green-200 p-8 mb-8">
            <div className="flex items-start space-x-4">
              <div className="p-3 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-2xl">
                <CheckCircle className="h-6 w-6 text-white" />
              </div>
              <div className="flex-1">
                <h3 className="text-2xl font-bold text-emerald-800 mb-3">Processing Complete!</h3>
                <div className="bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl p-4 mb-6">
                  <p className="text-emerald-700 text-lg">
                    Your meeting has been transcribed and summarized. You'll be redirected to the results page shortly.
                  </p>
                </div>
                <button
                  onClick={() => navigate(`/results/${meetingId}`)}
                  className="bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600 text-white px-8 py-3 rounded-xl font-semibold transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                >
                  View Results Now
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Enhanced Processing Info */}
        <div className="grid md:grid-cols-2 gap-8">
          <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-8">
            <div className="flex items-center space-x-3 mb-6">
              <div className="p-3 bg-gradient-to-r from-blue-500 to-indigo-500 rounded-xl">
                <Clock className="h-6 w-6 text-white" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900">What's Happening?</h3>
            </div>
            <div className="space-y-4">
              <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-4 border-l-4 border-blue-500">
                <div className="flex items-start space-x-3">
                  <div className="w-3 h-3 bg-blue-500 rounded-full mt-1.5 flex-shrink-0" />
                  <div>
                    <strong className="text-blue-800">Transcription:</strong>
                    <p className="text-blue-700 mt-1">Converting your audio to text using advanced speech recognition</p>
                  </div>
                </div>
              </div>
              <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-xl p-4 border-l-4 border-purple-500">
                <div className="flex items-start space-x-3">
                  <div className="w-3 h-3 bg-purple-500 rounded-full mt-1.5 flex-shrink-0" />
                  <div>
                    <strong className="text-purple-800">AI Analysis:</strong>
                    <p className="text-purple-700 mt-1">Generating summary, key points, and action items</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-8">
            <div className="flex items-center space-x-3 mb-6">
              <div className="p-3 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-xl">
                <TrendingUp className="h-6 w-6 text-white" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900">Processing Time</h3>
            </div>
            <div className="bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl p-6 border-l-4 border-emerald-500">
              <p className="text-emerald-800 font-medium mb-4">
                Processing time depends on file length and complexity. Typical times:
              </p>
              <div className="space-y-3">
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-emerald-500 rounded-full" />
                  <span className="text-emerald-700 font-medium">10-minute meeting: ~2-3 minutes</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-teal-500 rounded-full" />
                  <span className="text-teal-700 font-medium">30-minute meeting: ~5-7 minutes</span>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-cyan-500 rounded-full" />
                  <span className="text-cyan-700 font-medium">60-minute meeting: ~10-15 minutes</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default StatusPage
