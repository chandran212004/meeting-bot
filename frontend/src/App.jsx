import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { FileAudio, Home, List, Settings } from 'lucide-react'
import UploadPage from './pages/UploadPage'
import StatusPage from './pages/StatusPage'
import ResultsPage from './pages/ResultsPage'
import MeetingsListPage from './pages/MeetingsListPage'

function App() {
  const location = useLocation()

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation Header */}
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <FileAudio className="h-8 w-8 text-primary-600" />
              <span className="ml-2 text-xl font-bold text-gray-900">
                AI Meeting Assistant
              </span>
            </div>
            
            <div className="flex items-center space-x-8">
              <Link
                to="/"
                className={`flex items-center px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === '/'
                    ? 'text-primary-600 bg-primary-50'
                    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                }`}
              >
                <Home className="h-4 w-4 mr-2" />
                Upload
              </Link>
              
              <Link
                to="/meetings"
                className={`flex items-center px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === '/meetings'
                    ? 'text-primary-600 bg-primary-50'
                    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                }`}
              >
                <List className="h-4 w-4 mr-2" />
                Meetings
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/status/:meetingId" element={<StatusPage />} />
          <Route path="/results/:meetingId" element={<ResultsPage />} />
          <Route path="/meetings" element={<MeetingsListPage />} />
        </Routes>
      </main>
    </div>
  )
}

export default App