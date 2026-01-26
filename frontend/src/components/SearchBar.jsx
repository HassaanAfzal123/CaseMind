import { Search } from 'lucide-react'
import { useState } from 'react'

function SearchBar({ onSearch, placeholder = 'Search cases...', loading = false }) {
  const [query, setQuery] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query.trim())
    }
  }

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className="relative">
        <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={placeholder}
          disabled={loading}
          className="w-full pl-12 pr-24 py-4 text-lg border-2 border-gray-200 dark:border-gray-700 rounded-xl 
                     bg-white dark:bg-gray-800 text-gray-900 dark:text-white
                     focus:border-primary-500 focus:ring-2 focus:ring-primary-200 dark:focus:ring-primary-800
                     disabled:opacity-50 disabled:cursor-not-allowed
                     transition-all outline-none"
        />
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="absolute right-2 top-1/2 transform -translate-y-1/2
                     px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400
                     text-white font-medium rounded-lg transition-colors
                     disabled:cursor-not-allowed"
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>
    </form>
  )
}

export default SearchBar

