import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Search, FileAudio, Clock, CheckCircle, AlertCircle, Loader2, Eye } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import { getMeetings } from '../utils/api'

const MeetingsListPage = () => {
  const [meetings, setMeetings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchTerm, setSearchTerm] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [totalCount, setTotalCount] = useState(0)

  const itemsPerPage = 10

  useEffect(() => {
    fetchMeetings()
  }, [currentPage, searchTerm])

  const fetchMeetings = async () => {
    try {
      setLoading(true)
      const data = await getMeetings(currentPage, itemsPerPage, searchTerm)
      setMeetings(data.meetings)
      setTotalPages(data.total_pages)
      setTotalCount(data.total_count)
    } catch (err) {
      setError(err.message || 'Failed to load meetings')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e) => {
    e.preventDefault()
    setCurrentPage(1)
    fetchMeetings()
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case 'failed':
        return <AlertCircle className="h-5 w-5 text-red-500" />
      case 'pending':
      case 'transcribing':
      case 'summarizing':
        return <Loader2 className="h-5 w-5 text-primary-600 animate-spin" />
      default:
        return <Clock className="h-5 w-5 text-gray-400" />
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'pending':
        return 'Pending'
      case 'transcribing':
        return 'Transcribing'
      case 'summarizing':
        return 'Summarizing'
      case 'completed':
        return 'Completed'
      case 'failed':
        return 'Failed'
      default:
        return 'Unknown'
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'text-green-700 bg-green-100'
      case 'failed':
        return 'text-red-700 bg-red-100'
      case 'pending':
      case 'transcribing':
      case 'summarizing':
        return 'text-primary-700 bg-primary-100'
      default:
        return 'text-gray-700 bg-gray-100'
    }
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  if (loading && meetings.length === 0) {
    return (
      <div className="max-w-6xl mx-auto text-center py-12">
        <LoadingSpinner size="xl" text="Loading meetings..." />
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Meeting History</h1>
          <p className="text-gray-600 mt-1">
            {totalCount} meeting{totalCount !== 1 ? 's' : ''} processed
          </p>
        </div>
        
        <Link to="/" className="btn-primary">
          Upload New Meeting
        </Link>
      </div>

      {/* Search */}
      <div className="card p-4 mb-6">
        <form onSubmit={handleSearch} className="flex items-center space-x-4">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search by filename..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-field pl-10"
            />
          </div>
          <button type="submit" className="btn-primary">
            Search
          </button>
        </form>
      </div>

      {/* Error Message */}
      {error && (
        <div className="card p-4 mb-6 border-red-200 bg-red-50">
          <div className="flex items-center">
            <AlertCircle className="h-5 w-5 text-red-500 mr-2" />
            <p className="text-red-700">{error}</p>
          </div>
        </div>
      )}

      {/* Meetings List */}
      {meetings.length === 0 && !loading ? (
        <div className="card p-12 text-center">
          <FileAudio className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No meetings found</h3>
          <p className="text-gray-600 mb-6">
            {searchTerm ? 'No meetings match your search criteria.' : 'Upload your first meeting to get started.'}
          </p>
          <Link to="/" className="btn-primary">
            Upload Meeting
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {meetings.map((meeting) => (
            <div key={meeting.id} className="card p-6 hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4 flex-1">
                  <div className="flex-shrink-0">
                    <FileAudio className="h-8 w-8 text-primary-600" />
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <h3 className="text-lg font-medium text-gray-900 truncate">
                      {meeting.filename}
                    </h3>
                    <div className="flex items-center space-x-4 mt-1">
                      <span className="text-sm text-gray-500">
                        {formatDate(meeting.upload_date)}
                      </span>
                      <div className="flex items-center space-x-1">
                        {getStatusIcon(meeting.status)}
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(meeting.status)}`}>
                          {getStatusText(meeting.status)}
                        </span>
                      </div>
                    </div>
                    
                    {meeting.error_message && (
                      <p className="text-sm text-red-600 mt-1">
                        Error: {meeting.error_message}
                      </p>
                    )}
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  {meeting.status === 'completed' && (
                    <Link
                      to={`/results/${meeting.id}`}
                      className="btn-secondary flex items-center space-x-1"
                    >
                      <Eye className="h-4 w-4" />
                      <span>View Results</span>
                    </Link>
                  )}
                  
                  {(meeting.status === 'pending' || meeting.status === 'transcribing' || meeting.status === 'summarizing') && (
                    <Link
                      to={`/status/${meeting.id}`}
                      className="btn-secondary flex items-center space-x-1"
                    >
                      <Clock className="h-4 w-4" />
                      <span>View Status</span>
                    </Link>
                  )}
                  
                  {meeting.status === 'failed' && (
                    <Link
                      to="/"
                      className="btn-secondary"
                    >
                      Try Again
                    </Link>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-8">
          <div className="text-sm text-gray-700">
            Showing {((currentPage - 1) * itemsPerPage) + 1} to {Math.min(currentPage * itemsPerPage, totalCount)} of {totalCount} results
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              disabled={currentPage === 1}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Previous
            </button>
            
            <div className="flex items-center space-x-1">
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                const page = i + 1
                return (
                  <button
                    key={page}
                    onClick={() => setCurrentPage(page)}
                    className={`px-3 py-2 text-sm font-medium rounded-md ${
                      currentPage === page
                        ? 'bg-primary-600 text-white'
                        : 'text-gray-700 hover:bg-gray-100'
                    }`}
                  >
                    {page}
                  </button>
                )
              })}
            </div>
            
            <button
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              disabled={currentPage === totalPages}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default MeetingsListPage
