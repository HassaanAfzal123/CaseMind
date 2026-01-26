import { Filter, ChevronDown, ChevronUp, X } from 'lucide-react'
import { useState } from 'react'

const COURTS = [
  { value: '', label: 'All Courts' },
  { value: 'Supreme Court of Pakistan', label: 'Supreme Court' },
  { value: 'Lahore High Court', label: 'Lahore High Court' },
  { value: 'Sindh High Court', label: 'Sindh High Court' },
  { value: 'Islamabad High Court', label: 'Islamabad High Court' },
  { value: 'Peshawar High Court', label: 'Peshawar High Court' },
  { value: 'Balochistan High Court', label: 'Balochistan High Court' },
]

const MATTERS = [
  { value: '', label: 'All Matters' },
  { value: 'Constitutional', label: 'Constitutional' },
  { value: 'Criminal', label: 'Criminal' },
  { value: 'Civil', label: 'Civil' },
  { value: 'Family', label: 'Family' },
]

function FilterPanel({ filters, onFiltersChange }) {
  const [isOpen, setIsOpen] = useState(false)

  const hasActiveFilters = filters.court || filters.matter || filters.yearFrom || filters.yearTo

  const updateFilter = (key, value) => {
    onFiltersChange({ ...filters, [key]: value })
  }

  const clearFilters = () => {
    onFiltersChange({ court: '', matter: '', yearFrom: '', yearTo: '' })
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
      {/* Header */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-3 flex items-center justify-between text-left"
      >
        <div className="flex items-center gap-2">
          <Filter className="h-5 w-5 text-primary-600 dark:text-primary-400" />
          <span className="font-medium text-gray-900 dark:text-white">Filters</span>
          {hasActiveFilters && (
            <span className="px-2 py-0.5 bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 text-xs rounded-full">
              Active
            </span>
          )}
        </div>
        {isOpen ? (
          <ChevronUp className="h-5 w-5 text-gray-400" />
        ) : (
          <ChevronDown className="h-5 w-5 text-gray-400" />
        )}
      </button>

      {/* Filter content */}
      {isOpen && (
        <div className="px-4 pb-4 border-t border-gray-200 dark:border-gray-700 pt-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Court */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Court
              </label>
              <select
                value={filters.court}
                onChange={(e) => updateFilter('court', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                {COURTS.map((court) => (
                  <option key={court.value} value={court.value}>
                    {court.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Matter */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Matter Type
              </label>
              <select
                value={filters.matter}
                onChange={(e) => updateFilter('matter', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                {MATTERS.map((matter) => (
                  <option key={matter.value} value={matter.value}>
                    {matter.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Year From */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Year From
              </label>
              <input
                type="number"
                value={filters.yearFrom}
                onChange={(e) => updateFilter('yearFrom', e.target.value)}
                placeholder="1947"
                min="1947"
                max="2030"
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>

            {/* Year To */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Year To
              </label>
              <input
                type="number"
                value={filters.yearTo}
                onChange={(e) => updateFilter('yearTo', e.target.value)}
                placeholder="2024"
                min="1947"
                max="2030"
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </div>

          {/* Clear filters */}
          {hasActiveFilters && (
            <button
              onClick={clearFilters}
              className="mt-4 flex items-center gap-1 text-sm text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300"
            >
              <X className="h-4 w-4" />
              Clear all filters
            </button>
          )}
        </div>
      )}
    </div>
  )
}

export default FilterPanel

