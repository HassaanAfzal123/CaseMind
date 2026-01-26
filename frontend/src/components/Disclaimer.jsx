import { AlertTriangle } from 'lucide-react'

function Disclaimer({ compact = false }) {
  if (compact) {
    return (
      <div className="flex items-center gap-2 text-xs text-amber-700 dark:text-amber-400 bg-amber-50 dark:bg-amber-900/30 px-3 py-2 rounded-lg">
        <AlertTriangle className="h-4 w-4 flex-shrink-0" />
        <span>This is a first draft only. Not legal advice. Review by a qualified lawyer required.</span>
      </div>
    )
  }

  return (
    <div className="bg-amber-50 dark:bg-amber-900/30 border border-amber-200 dark:border-amber-800 rounded-lg p-4">
      <div className="flex items-start gap-3">
        <AlertTriangle className="h-5 w-5 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
        <div>
          <h4 className="font-semibold text-amber-800 dark:text-amber-300">
            Important Disclaimer
          </h4>
          <p className="text-sm text-amber-700 dark:text-amber-400 mt-1">
            This system generates <strong>first drafts</strong> for educational/preliminary purposes only. 
            It does <strong>NOT</strong> constitute legal advice. All outputs must be reviewed by a 
            qualified legal professional before use. The system and its creators bear no responsibility 
            for the use of generated content.
          </p>
        </div>
      </div>
    </div>
  )
}

export default Disclaimer

