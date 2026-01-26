import { useState, useEffect } from 'react'
import { Search, AlertCircle, Database } from 'lucide-react'
import SearchBar from '../components/SearchBar'
import FilterPanel from '../components/FilterPanel'
import CaseCard from '../components/CaseCard'
import LoadingSpinner from '../components/LoadingSpinner'
import { searchCases, summarizeCase, getIndexStatus } from '../services/api'

function Research() {
  const [indexStatus, setIndexStatus] = useState({ loaded: false, vector_count: 0 })
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [summarizing, setSummarizing] = useState(false)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [filters, setFilters] = useState({
    court: '',
    matter: '',
    yearFrom: '',
    yearTo: '',
  })

  // Check index status on mount
  useEffect(() => {
    getIndexStatus()
      .then(setIndexStatus)
      .catch(() => setIndexStatus({ loaded: false, vector_count: 0 }))
  }, [])

  const handleSearch = async (query) => {
    setSearchQuery(query)
    setError(null)
    setLoading(true)

    try {
      // Build filters object for API
      const apiFilters = {}
      
      if (filters.court) {
        apiFilters.court = filters.court
      }
      if (filters.matter) {
        apiFilters.matter = filters.matter
      }
      if (filters.yearFrom || filters.yearTo) {
        apiFilters.year = {}
        if (filters.yearFrom) apiFilters.year.min = parseInt(filters.yearFrom)
        if (filters.yearTo) apiFilters.year.max = parseInt(filters.yearTo)
      }

      const response = await searchCases(
        query,
        10,
        Object.keys(apiFilters).length > 0 ? apiFilters : null
      )
      
      setResults(response.results || [])
    } catch (err) {
      console.error('Search error:', err)
      setError(err.response?.data?.detail || err.message || 'Search failed')
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  const handleSummarize = async (text, title) => {
    setSummarizing(true)
    try {
      const response = await summarizeCase(text, title, 'medium')
      return response.summary
    } catch (err) {
      console.error('Summarize error:', err)
      return `Error: ${err.response?.data?.detail || err.message || 'Summarization failed'}`
    } finally {
      setSummarizing(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Legal Research
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Search Pakistani case law using natural language
          </p>
          
          {/* Index status */}
          <div className="mt-4 flex justify-center">
            <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm ${
              indexStatus.loaded 
                ? 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400' 
                : 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400'
            }`}>
              <Database className="h-4 w-4" />
              {indexStatus.loaded 
                ? `${indexStatus.vector_count} cases indexed` 
                : 'Connecting to backend...'
              }
            </div>
          </div>
        </div>

        {/* Search Bar */}
        <div className="mb-6">
          <SearchBar
            onSearch={handleSearch}
            placeholder="Search for cases... e.g., 'right to fair trial', 'land dispute', 'constitutional petition'"
            loading={loading}
          />
        </div>

        {/* Filters */}
        <div className="mb-6">
          <FilterPanel filters={filters} onFiltersChange={setFilters} />
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-xl flex items-center gap-3">
            <AlertCircle className="h-5 w-5 text-red-600 dark:text-red-400" />
            <p className="text-red-700 dark:text-red-300">{error}</p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <LoadingSpinner message="Searching cases..." />
        )}

        {/* Results */}
        {!loading && results.length > 0 && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                Results ({results.length})
              </h2>
              {searchQuery && (
                <span className="text-sm text-gray-500 dark:text-gray-400">
                  for "{searchQuery}"
                </span>
              )}
            </div>
            
            {results.map((result, index) => (
              <CaseCard
                key={result.chunk_id || index}
                result={result}
                onSummarize={handleSummarize}
                summarizing={summarizing}
              />
            ))}
          </div>
        )}

        {/* Empty State */}
        {!loading && !error && results.length === 0 && searchQuery && (
          <div className="text-center py-16">
            <Search className="h-12 w-12 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
              No cases found
            </h3>
            <p className="text-gray-600 dark:text-gray-400">
              Try different keywords or adjust your filters
            </p>
          </div>
        )}

        {/* Initial State */}
        {!loading && !error && results.length === 0 && !searchQuery && (
          <div className="text-center py-16">
            <Search className="h-12 w-12 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
              Start your research
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              Enter a search query to find relevant Pakistani court cases
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              {['right to fair trial', 'constitutional petition', 'land dispute', 'termination of employment'].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => handleSearch(suggestion)}
                  className="px-3 py-1.5 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-full text-sm text-gray-700 dark:text-gray-300 hover:border-primary-300 dark:hover:border-primary-600 hover:text-primary-600 dark:hover:text-primary-400 transition-colors"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Research

