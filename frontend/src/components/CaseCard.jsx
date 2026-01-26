import { ChevronDown, ChevronUp, FileText, Building, Calendar, Tag } from 'lucide-react'
import { useState } from 'react'

function CaseCard({ result, onSummarize, summarizing }) {
  const [expanded, setExpanded] = useState(false)
  const [summary, setSummary] = useState(null)

  const scorePercent = Math.round(result.score * 100)

  const handleSummarize = async () => {
    if (summary) return // Already summarized
    const summaryText = await onSummarize(result.full_text, result.title)
    setSummary(summaryText)
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden hover:shadow-md transition-shadow">
      {/* Header */}
      <div 
        className="p-4 cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-gray-900 dark:text-white text-lg leading-tight">
              {result.title}
            </h3>
            
            {/* Metadata badges */}
            <div className="flex flex-wrap gap-2 mt-2">
              {result.court && (
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-primary-100 dark:bg-primary-900/50 text-primary-700 dark:text-primary-300 text-xs rounded-full">
                  <Building className="h-3 w-3" />
                  {result.court}
                </span>
              )}
              {result.year && (
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-xs rounded-full">
                  <Calendar className="h-3 w-3" />
                  {result.year}
                </span>
              )}
              {result.matter && (
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-gold-100 dark:bg-gold-900/30 text-gold-700 dark:text-gold-400 text-xs rounded-full">
                  <Tag className="h-3 w-3" />
                  {result.matter}
                </span>
              )}
            </div>

            {/* Snippet */}
            <p className="mt-3 text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
              {result.snippet}
            </p>
          </div>

          {/* Score and expand */}
          <div className="flex flex-col items-end gap-2">
            <div className="text-right">
              <div className="text-sm font-medium text-gray-500 dark:text-gray-400">Match</div>
              <div className="text-lg font-bold text-primary-600 dark:text-primary-400">{scorePercent}%</div>
            </div>
            {expanded ? (
              <ChevronUp className="h-5 w-5 text-gray-400" />
            ) : (
              <ChevronDown className="h-5 w-5 text-gray-400" />
            )}
          </div>
        </div>

        {/* Score bar */}
        <div className="mt-3 h-1.5 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-primary-500 to-primary-400 score-bar"
            style={{ width: `${scorePercent}%` }}
          />
        </div>
      </div>

      {/* Expanded content */}
      {expanded && (
        <div className="border-t border-gray-200 dark:border-gray-700 p-4 bg-gray-50 dark:bg-gray-900/50">
          {/* Citation */}
          {result.citation && (
            <div className="mb-3 text-sm">
              <span className="font-medium text-gray-700 dark:text-gray-300">Citation: </span>
              <span className="text-gray-600 dark:text-gray-400">{result.citation}</span>
            </div>
          )}

          {/* Full text */}
          <div className="mb-4">
            <h4 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
              <FileText className="h-4 w-4" />
              Case Text
            </h4>
            <div className="max-h-64 overflow-y-auto bg-white dark:bg-gray-800 rounded-lg p-3 text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap border border-gray-200 dark:border-gray-700">
              {result.full_text}
            </div>
          </div>

          {/* Summarize button and summary */}
          <div className="space-y-3">
            <button
              onClick={(e) => {
                e.stopPropagation()
                handleSummarize()
              }}
              disabled={summarizing || summary}
              className="px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400 text-white text-sm font-medium rounded-lg transition-colors disabled:cursor-not-allowed"
            >
              {summarizing ? 'Summarizing...' : summary ? 'Summarized ✓' : 'Summarize Case'}
            </button>

            {summary && (
              <div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-primary-200 dark:border-primary-800">
                <h4 className="text-sm font-semibold text-primary-700 dark:text-primary-300 mb-2">
                  AI Summary
                </h4>
                <div className="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap">
                  {summary}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default CaseCard

