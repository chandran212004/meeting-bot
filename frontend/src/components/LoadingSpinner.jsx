import { Loader2, Sparkles } from 'lucide-react'

const LoadingSpinner = ({ size = 'md', text = 'Loading...', variant = 'default' }) => {
  const sizeClasses = {
    sm: 'h-4 w-4',
    md: 'h-6 w-6',
    lg: 'h-8 w-8',
    xl: 'h-16 w-16'
  }

  const textSizeClasses = {
    sm: 'text-sm',
    md: 'text-base',
    lg: 'text-lg',
    xl: 'text-xl'
  }

  if (variant === 'modern') {
    return (
      <div className="flex flex-col items-center justify-center space-y-6 p-8">
        <div className="relative">
          {/* Outer spinning ring */}
          <div className="absolute inset-0 rounded-full border-4 border-transparent border-t-indigo-500 border-r-purple-500 animate-spin"></div>
          <div className="absolute inset-2 rounded-full border-4 border-transparent border-b-emerald-500 border-l-blue-500 animate-spin" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }}></div>
          
          {/* Center icon */}
          <div className={`relative ${sizeClasses[size]} flex items-center justify-center`}>
            <div className="p-4 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-full">
              <Sparkles className="h-8 w-8 text-white animate-pulse" />
            </div>
          </div>
        </div>
        
        {text && (
          <div className="text-center space-y-2">
            <p className={`font-semibold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent ${textSizeClasses[size]}`}>
              {text}
            </p>
            <div className="flex space-x-1 justify-center">
              <div className="w-2 h-2 bg-indigo-500 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
              <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
            </div>
          </div>
        )}
      </div>
    )
  }

  // Default variant
  return (
    <div className="flex items-center justify-center space-x-3">
      <div className="relative">
        <Loader2 className={`${sizeClasses[size]} animate-spin text-indigo-600`} />
        <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-purple-500 animate-spin" style={{ animationDuration: '2s' }}></div>
      </div>
      {text && <span className={`text-gray-700 font-medium ${textSizeClasses[size]}`}>{text}</span>}
    </div>
  )
}

export default LoadingSpinner