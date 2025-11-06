import { Check, Upload, FileText, Brain, CheckCircle } from 'lucide-react'

const ProgressIndicator = ({ currentStep, status }) => {
  const steps = [
    { id: 'upload', label: 'Upload', icon: Upload },
    { id: 'transcribe', label: 'Transcribe', icon: FileText },
    { id: 'summarize', label: 'Summarize', icon: Brain },
    { id: 'done', label: 'Done', icon: CheckCircle }
  ]

  const getStepStatus = (stepId) => {
    const stepIndex = steps.findIndex(step => step.id === stepId)
    const currentIndex = steps.findIndex(step => step.id === currentStep)
    
    if (status === 'failed') {
      return stepIndex <= currentIndex ? 'error' : 'pending'
    }
    
    if (stepIndex < currentIndex) return 'completed'
    if (stepIndex === currentIndex) return 'active'
    return 'pending'
  }

  const getStepColor = (stepStatus) => {
    switch (stepStatus) {
      case 'completed':
        return 'bg-green-500 text-white'
      case 'active':
        return 'bg-primary-600 text-white'
      case 'error':
        return 'bg-red-500 text-white'
      default:
        return 'bg-gray-200 text-gray-500'
    }
  }

  const getConnectorColor = (stepIndex) => {
    const stepStatus = getStepStatus(steps[stepIndex].id)
    return stepStatus === 'completed' ? 'bg-green-500' : 'bg-gray-200'
  }

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="flex items-center justify-between">
        {steps.map((step, index) => {
          const stepStatus = getStepStatus(step.id)
          const Icon = step.icon
          
          return (
            <div key={step.id} className="flex items-center">
              {/* Step Circle */}
              <div className="flex flex-col items-center">
                <div
                  className={`w-10 h-10 rounded-full flex items-center justify-center ${getStepColor(stepStatus)} transition-colors duration-200`}
                >
                  {stepStatus === 'completed' ? (
                    <Check className="h-5 w-5" />
                  ) : (
                    <Icon className="h-5 w-5" />
                  )}
                </div>
                <span className="mt-2 text-sm font-medium text-gray-700">
                  {step.label}
                </span>
              </div>
              
              {/* Connector Line */}
              {index < steps.length - 1 && (
                <div className="flex-1 mx-4">
                  <div
                    className={`h-1 rounded-full ${getConnectorColor(index)} transition-colors duration-200`}
                  />
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default ProgressIndicator
