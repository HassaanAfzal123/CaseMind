import { Scale } from 'lucide-react'

function LoadingSpinner({ size = 'md', message = 'Loading...' }) {
  const sizeClasses = {
    sm: 'h-6 w-6',
    md: 'h-10 w-10',
    lg: 'h-16 w-16',
  }

  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="relative">
        <Scale className={`${sizeClasses[size]} text-primary-600 dark:text-primary-400 animate-pulse-ring`} />
      </div>
      {message && (
        <p className="mt-4 text-gray-600 dark:text-gray-400 text-sm animate-pulse">
          {message}
        </p>
      )}
    </div>
  )
}

export default LoadingSpinner

