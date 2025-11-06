import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { FileText, Download, ArrowLeft, Clock, Users, CheckSquare, AlertTriangle, Star, Target, TrendingUp, MessageSquare, Calendar, Zap } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import { getTranscript, getSummary, downloadTranscript } from '../utils/api'

const ResultsPage = () => {
  const { meetingId } = useParams()
  const [activeTab, setActiveTab] = useState('summary')
  const [transcript, setTranscript] = useState(null)
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showSpeakers, setShowSpeakers] = useState(true)

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true)
        const [transcriptData, summaryData] = await Promise.all([
          getTranscript(meetingId),
          getSummary(meetingId)
        ])
        
        setTranscript(transcriptData)
        setSummary(summaryData)
      } catch (err) {
        setError(err.message || 'Failed to load results')
      } finally {
        setLoading(false)
      }
    }

    if (meetingId) {
      fetchData()
    }
  }, [meetingId])

  const handleDownloadTranscript = async () => {
    try {
      await downloadTranscript(meetingId)
    } catch (err) {
      console.error('Download failed:', err)
    }
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getPriorityColor = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'low':
        return 'bg-green-100 text-green-800 border-green-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 flex items-center justify-center">
        <div className="bg-white rounded-3xl shadow-2xl border border-gray-100 p-12">
          <LoadingSpinner size="xl" text="Analyzing your meeting insights..." variant="modern" />
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-6xl mx-auto text-center py-12">
        <AlertTriangle className="h-12 w-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Error Loading Results</h2>
        <p className="text-gray-600 mb-6">{error}</p>
        <Link to="/" className="btn-primary">
          Back to Upload
        </Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Enhanced Header */}
        <div className="bg-white rounded-2xl shadow-xl border border-gray-100 p-8 mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-6">
              <Link 
                to="/meetings"
                className="flex items-center text-indigo-600 hover:text-indigo-800 transition-colors duration-200 bg-indigo-50 hover:bg-indigo-100 px-4 py-2 rounded-full"
              >
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Meetings
              </Link>
              <div>
                <div className="flex items-center space-x-3 mb-2">
                  <div className="p-3 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl">
                    <MessageSquare className="h-6 w-6 text-white" />
                  </div>
                  <h1 className="text-4xl font-bold bg-gradient-to-r from-gray-900 to-gray-600 bg-clip-text text-transparent">
                    Meeting Insights
                  </h1>
                </div>
                <p className="text-gray-600 text-lg font-medium">
                  {summary?.filename || transcript?.filename}
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <button
                onClick={handleDownloadTranscript}
                className="bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-6 py-3 rounded-xl font-semibold flex items-center space-x-2 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
              >
                <Download className="h-5 w-5" />
                <span>Download Transcript</span>
              </button>
            </div>
          </div>
        </div>

        {/* Enhanced Stats Cards */}
        {(transcript || summary) && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Processed</p>
                  <p className="text-lg font-bold text-gray-900">
                    {formatDate(summary?.created_at || transcript?.created_at)}
                  </p>
                </div>
                <div className="p-3 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl">
                  <Calendar className="h-6 w-6 text-white" />
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Word Count</p>
                  <p className="text-2xl font-bold text-gray-900">{transcript?.word_count?.toLocaleString() || 0}</p>
                </div>
                <div className="p-3 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-xl">
                  <FileText className="h-6 w-6 text-white" />
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Speakers</p>
                  <p className="text-2xl font-bold text-gray-900">{transcript?.num_speakers || 1}</p>
                </div>
                <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl">
                  <Users className="h-6 w-6 text-white" />
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Action Items</p>
                  <p className="text-2xl font-bold text-gray-900">{summary?.action_items?.length || 0}</p>
                </div>
                <div className="p-3 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl">
                  <Target className="h-6 w-6 text-white" />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Enhanced Tabs */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-2 mb-8">
          <nav className="flex space-x-2">
            <button
              onClick={() => setActiveTab('summary')}
              className={`flex-1 flex items-center justify-center space-x-2 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-200 ${
                activeTab === 'summary'
                  ? 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
              }`}
            >
              <Star className="h-5 w-5" />
              <span>Executive Summary</span>
            </button>
            <button
              onClick={() => setActiveTab('transcript')}
              className={`flex-1 flex items-center justify-center space-x-2 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-200 ${
                activeTab === 'transcript'
                  ? 'bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
              }`}
            >
              <FileText className="h-5 w-5" />
              <span>Full Transcript</span>
            </button>
          </nav>
        </div>

        {/* Enhanced Content */}
        {activeTab === 'summary' && summary && (
          <div className="space-y-8">
            {/* Executive Summary */}
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-3 bg-gradient-to-r from-blue-500 to-indigo-600 rounded-xl">
                  <MessageSquare className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">Executive Summary</h2>
              </div>
              <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-6 border-l-4 border-indigo-500">
                <p className="text-gray-800 leading-relaxed text-lg whitespace-pre-wrap">
                  {summary.summary_text}
                </p>
              </div>
            </div>

            {/* Key Discussion Points */}
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-3 bg-gradient-to-r from-emerald-500 to-teal-600 rounded-xl">
                  <TrendingUp className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">Key Discussion Points</h2>
              </div>
              <div className="grid gap-4">
                {summary.key_points?.map((point, index) => (
                  <div key={index} className="bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl p-6 border-l-4 border-emerald-500">
                    <div className="flex items-start space-x-4">
                      <div className="flex-shrink-0 w-8 h-8 bg-emerald-500 text-white rounded-full flex items-center justify-center font-bold text-sm">
                        {index + 1}
                      </div>
                      <p className="text-gray-800 leading-relaxed flex-1">{point}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Action Items */}
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="p-3 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl">
                  <Target className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">Action Items</h2>
              </div>
              <div className="grid gap-6">
                {summary.action_items?.map((item, index) => (
                  <div key={index} className="bg-gradient-to-r from-orange-50 to-red-50 rounded-xl p-6 border-l-4 border-orange-500">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex-1">
                        <div className="flex items-start space-x-4 mb-3">
                          <div className="flex-shrink-0 w-8 h-8 bg-orange-500 text-white rounded-full flex items-center justify-center font-bold text-sm">
                            {index + 1}
                          </div>
                          <h3 className="font-bold text-gray-900 text-lg flex-1">{item.task}</h3>
                        </div>
                        {item.context && (
                          <div className="ml-12 mb-3">
                            <p className="text-gray-700 italic bg-white/50 rounded-lg p-3">{item.context}</p>
                          </div>
                        )}
                        <div className="ml-12 flex items-center space-x-4">
                          <div className="flex items-center space-x-2 bg-white/70 rounded-full px-3 py-1">
                            <Users className="h-4 w-4 text-gray-600" />
                            <span className="text-sm font-medium text-gray-700">{item.assignee || 'Unassigned'}</span>
                          </div>
                        </div>
                      </div>
                      <span className={`px-4 py-2 text-sm font-bold rounded-full ${getPriorityColor(item.priority)} shadow-sm`}>
                        {item.priority || 'Medium'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Next Steps */}
            {summary.next_steps && summary.next_steps.length > 0 && (
              <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
                <div className="flex items-center space-x-3 mb-6">
                  <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl">
                    <Zap className="h-6 w-6 text-white" />
                  </div>
                  <h2 className="text-2xl font-bold text-gray-900">Next Steps</h2>
                </div>
                <div className="grid gap-4">
                  {summary.next_steps.map((step, index) => (
                    <div key={index} className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-xl p-6 border-l-4 border-purple-500">
                      <div className="flex items-start space-x-4">
                        <div className="flex-shrink-0 w-8 h-8 bg-purple-500 text-white rounded-full flex items-center justify-center font-bold text-sm">
                          {index + 1}
                        </div>
                        <p className="text-gray-800 leading-relaxed flex-1">{step}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'transcript' && transcript && (
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-8">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                <div className="p-3 bg-gradient-to-r from-slate-500 to-gray-600 rounded-xl">
                  <FileText className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">Full Transcript</h2>
              </div>
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-4 text-sm bg-gray-50 rounded-full px-4 py-2">
                  <span className="font-medium text-gray-700">{transcript.word_count?.toLocaleString()} words</span>
                  {transcript.num_speakers > 1 && (
                    <span className="flex items-center text-gray-700">
                      <Users className="h-4 w-4 mr-1" />
                      {transcript.num_speakers} speakers
                      {transcript.detected_names && transcript.detected_names.length > 0 && (
                        <span className="ml-2 text-xs bg-indigo-100 text-indigo-800 px-2 py-1 rounded-full font-medium">
                          {transcript.detected_names.join(", ")}
                        </span>
                      )}
                    </span>
                  )}  
                </div>
                {transcript.speaker_segments && transcript.speaker_segments.length > 0 && (
                  <button
                    onClick={() => setShowSpeakers(!showSpeakers)}
                    className="bg-indigo-100 hover:bg-indigo-200 text-indigo-700 px-4 py-2 rounded-full font-medium text-sm transition-colors duration-200"
                  >
                    {showSpeakers ? 'Plain Text' : 'Show Speakers'}
                  </button>
                )}
              </div>
            </div>
            
            {/* Speaker-separated transcript */}
            {transcript.speaker_segments && transcript.speaker_segments.length > 0 && showSpeakers ? (
              <div className="space-y-6">
                {(() => {
                  // Group consecutive segments from the same speaker
                  const groupedSegments = [];
                  let currentGroup = null;
                  
                  transcript.speaker_segments.forEach((segment, index) => {
                    if (!currentGroup || currentGroup.speaker !== segment.speaker) {
                      // Start new group
                      currentGroup = {
                        speaker: segment.speaker,
                        start: segment.start,
                        end: segment.end,
                        texts: [segment.text]
                      };
                      groupedSegments.push(currentGroup);
                    } else {
                      // Add to current group
                      currentGroup.texts.push(segment.text);
                      currentGroup.end = segment.end;
                    }
                  });
                  
                  return groupedSegments.map((group, index) => (
                    <div key={index} className="bg-gradient-to-r from-slate-50 to-gray-50 rounded-xl p-6 border-l-4 border-indigo-500">
                      <div className="flex items-center justify-between mb-4">
                        <h3 className="font-bold text-indigo-700 text-lg bg-indigo-100 px-4 py-2 rounded-full">
                          {group.speaker}
                        </h3>
                        {group.start !== undefined && (
                          <span className="text-sm text-gray-600 bg-white px-3 py-1 rounded-full font-medium">
                            {Math.floor(group.start / 60)}:{(group.start % 60).toFixed(0).padStart(2, '0')}
                            {group.end !== group.start && (
                              ` - ${Math.floor(group.end / 60)}:${(group.end % 60).toFixed(0).padStart(2, '0')}`
                            )}
                          </span>
                        )}
                      </div>
                      <div className="text-gray-800 leading-relaxed space-y-3">
                        {group.texts.map((text, textIndex) => (
                          <p key={textIndex} className="text-base">
                            {text}
                          </p>
                        ))}
                      </div>
                    </div>
                  ));
                })()}
              </div>
            ) : (
              /* Plain transcript view */
              <div className="bg-gradient-to-r from-slate-50 to-gray-50 rounded-xl p-8 border border-gray-200">
                <div className="font-mono text-sm leading-relaxed whitespace-pre-wrap text-gray-800">
                  {transcript.transcript_text}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default ResultsPage
