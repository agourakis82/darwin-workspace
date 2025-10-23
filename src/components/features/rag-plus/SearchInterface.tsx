"use client"

import React, { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Search,
  Filter,
  X,
  Calendar,
  Tag,
  FileText,
  Database,
  Zap,
  Target,
  Sparkles,
  TrendingUp,
  Hash,
  ChevronDown,
  Check,
  Sliders
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin RAG++ Search Interface
 *
 * Advanced search with:
 * - Semantic vs Keyword search modes
 * - Domain filtering
 * - Date range selection
 * - Tag filtering
 * - Source type filtering
 * - Real-time search suggestions
 * - Search history
 * - Advanced filters panel
 */

export type SearchMode = 'semantic' | 'keyword' | 'hybrid'
export type SourceType = 'paper' | 'code' | 'conversation' | 'document' | 'dataset'

export interface SearchFilters {
  domains: string[]
  tags: string[]
  sourceTypes: SourceType[]
  dateRange?: {
    start: Date
    end: Date
  }
  minRelevance?: number
}

export interface SearchQuery {
  query: string
  mode: SearchMode
  filters: SearchFilters
  topK?: number
}

export interface SearchSuggestion {
  text: string
  type: 'recent' | 'popular' | 'related'
  count?: number
}

interface SearchInterfaceProps {
  onSearch: (query: SearchQuery) => void
  suggestions?: SearchSuggestion[]
  availableDomains?: string[]
  availableTags?: string[]
  isSearching?: boolean
  placeholder?: string
  className?: string
}

// Domain options
const DEFAULT_DOMAINS = [
  'biomaterials',
  'heliobiology',
  'psychiatry',
  'physics',
  'chemistry',
  'philosophy',
  'complex_systems',
  'meta_discovery'
]

// Source type configs
const SOURCE_TYPE_CONFIG = {
  paper: {
    label: 'Papers',
    icon: FileText,
    color: 'text-blue-500',
    bg: 'bg-blue-500/10'
  },
  code: {
    label: 'Code',
    icon: Database,
    color: 'text-green-500',
    bg: 'bg-green-500/10'
  },
  conversation: {
    label: 'Conversations',
    icon: Sparkles,
    color: 'text-purple-500',
    bg: 'bg-purple-500/10'
  },
  document: {
    label: 'Documents',
    icon: FileText,
    color: 'text-orange-500',
    bg: 'bg-orange-500/10'
  },
  dataset: {
    label: 'Datasets',
    icon: Database,
    color: 'text-cyan-500',
    bg: 'bg-cyan-500/10'
  }
}

// Search mode configs
const SEARCH_MODE_CONFIG = {
  semantic: {
    label: 'Semantic',
    description: 'AI-powered meaning-based search',
    icon: Sparkles,
    color: 'text-purple-500'
  },
  keyword: {
    label: 'Keyword',
    description: 'Exact text matching',
    icon: Hash,
    color: 'text-blue-500'
  },
  hybrid: {
    label: 'Hybrid',
    description: 'Best of both worlds',
    icon: Zap,
    color: 'text-green-500'
  }
}

// Suggestion item component
function SuggestionItem({
  suggestion,
  onClick
}: {
  suggestion: SearchSuggestion
  onClick: () => void
}) {
  const icons = {
    recent: Calendar,
    popular: TrendingUp,
    related: Target
  }
  const Icon = icons[suggestion.type]

  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-3 px-4 py-2 hover:bg-darwin-surface/50 transition-colors text-left"
    >
      <Icon className="w-4 h-4 text-darwin-text-muted flex-shrink-0" />
      <span className="flex-1 text-sm">{suggestion.text}</span>
      {suggestion.count && (
        <span className="text-xs text-darwin-text-muted">
          {suggestion.count} results
        </span>
      )}
    </button>
  )
}

// Filter chip component
function FilterChip({
  label,
  onRemove,
  icon: Icon
}: {
  label: string
  onRemove: () => void
  icon?: React.ComponentType<{ className?: string }>
}) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.8 }}
      className="inline-flex items-center gap-2 px-3 py-1 bg-darwin-primary/10 text-darwin-primary rounded-lg text-sm"
    >
      {Icon && <Icon className="w-3 h-3" />}
      <span>{label}</span>
      <button
        onClick={onRemove}
        className="hover:bg-darwin-primary/20 rounded p-0.5 transition-colors"
      >
        <X className="w-3 h-3" />
      </button>
    </motion.div>
  )
}

// Advanced filters panel
function AdvancedFiltersPanel({
  filters,
  onFiltersChange,
  availableDomains,
  availableTags
}: {
  filters: SearchFilters
  onFiltersChange: (filters: SearchFilters) => void
  availableDomains: string[]
  availableTags: string[]
}) {
  const toggleDomain = (domain: string) => {
    const domains = filters.domains.includes(domain)
      ? filters.domains.filter(d => d !== domain)
      : [...filters.domains, domain]
    onFiltersChange({ ...filters, domains })
  }

  const toggleSourceType = (type: SourceType) => {
    const sourceTypes = filters.sourceTypes.includes(type)
      ? filters.sourceTypes.filter(t => t !== type)
      : [...filters.sourceTypes, type]
    onFiltersChange({ ...filters, sourceTypes })
  }

  return (
    <motion.div
      initial={{ opacity: 0, height: 0 }}
      animate={{ opacity: 1, height: 'auto' }}
      exit={{ opacity: 0, height: 0 }}
      className="border-t border-darwin-border p-4 space-y-4"
    >
      {/* Domains */}
      <div>
        <div className="text-sm font-semibold mb-2">Domains</div>
        <div className="flex flex-wrap gap-2">
          {availableDomains.map(domain => (
            <button
              key={domain}
              onClick={() => toggleDomain(domain)}
              className={cn(
                'px-3 py-1.5 rounded-lg text-sm transition-colors',
                filters.domains.includes(domain)
                  ? 'bg-darwin-primary text-white'
                  : 'bg-darwin-surface hover:bg-darwin-surface/70'
              )}
            >
              {domain}
            </button>
          ))}
        </div>
      </div>

      {/* Source Types */}
      <div>
        <div className="text-sm font-semibold mb-2">Source Types</div>
        <div className="flex flex-wrap gap-2">
          {(Object.keys(SOURCE_TYPE_CONFIG) as SourceType[]).map(type => {
            const config = SOURCE_TYPE_CONFIG[type]
            const Icon = config.icon
            const isSelected = filters.sourceTypes.includes(type)

            return (
              <button
                key={type}
                onClick={() => toggleSourceType(type)}
                className={cn(
                  'px-3 py-1.5 rounded-lg text-sm transition-colors flex items-center gap-2',
                  isSelected
                    ? 'bg-darwin-primary text-white'
                    : 'bg-darwin-surface hover:bg-darwin-surface/70'
                )}
              >
                <Icon className="w-4 h-4" />
                {config.label}
              </button>
            )
          })}
        </div>
      </div>

      {/* Relevance Threshold */}
      <div>
        <div className="text-sm font-semibold mb-2">
          Minimum Relevance: {filters.minRelevance || 0}%
        </div>
        <input
          type="range"
          min="0"
          max="100"
          value={filters.minRelevance || 0}
          onChange={(e) => onFiltersChange({
            ...filters,
            minRelevance: parseInt(e.target.value)
          })}
          className="w-full"
        />
      </div>

      {/* Top K Results */}
      <div>
        <div className="text-sm font-semibold mb-2">Max Results</div>
        <select
          className="w-full px-3 py-2 bg-darwin-surface rounded-lg outline-none"
          defaultValue="10"
        >
          <option value="5">5 results</option>
          <option value="10">10 results</option>
          <option value="20">20 results</option>
          <option value="50">50 results</option>
        </select>
      </div>
    </motion.div>
  )
}

export default function SearchInterface({
  onSearch,
  suggestions = [],
  availableDomains = DEFAULT_DOMAINS,
  availableTags = [],
  isSearching = false,
  placeholder = 'Search Darwin knowledge base...',
  className
}: SearchInterfaceProps) {
  const [query, setQuery] = useState('')
  const [mode, setMode] = useState<SearchMode>('hybrid')
  const [filters, setFilters] = useState<SearchFilters>({
    domains: [],
    tags: [],
    sourceTypes: [],
    minRelevance: 0
  })
  const [showSuggestions, setShowSuggestions] = useState(false)
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false)
  const [showModeSelector, setShowModeSelector] = useState(false)

  const inputRef = useRef<HTMLInputElement>(null)

  const activeFilterCount =
    filters.domains.length +
    filters.tags.length +
    filters.sourceTypes.length

  const handleSearch = () => {
    if (query.trim()) {
      onSearch({
        query: query.trim(),
        mode,
        filters,
        topK: 10
      })
      setShowSuggestions(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch()
    } else if (e.key === 'Escape') {
      setShowSuggestions(false)
    }
  }

  const removeDomain = (domain: string) => {
    setFilters({
      ...filters,
      domains: filters.domains.filter(d => d !== domain)
    })
  }

  const removeSourceType = (type: SourceType) => {
    setFilters({
      ...filters,
      sourceTypes: filters.sourceTypes.filter(t => t !== type)
    })
  }

  const clearAllFilters = () => {
    setFilters({
      domains: [],
      tags: [],
      sourceTypes: [],
      minRelevance: 0
    })
  }

  return (
    <div className={cn('relative', className)}>
      {/* Main Search Bar */}
      <div className="glass rounded-2xl border border-darwin-border overflow-hidden">
        {/* Search Input Row */}
        <div className="flex items-center gap-3 p-4">
          {/* Mode Selector */}
          <div className="relative">
            <button
              onClick={() => setShowModeSelector(!showModeSelector)}
              className="flex items-center gap-2 px-3 py-2 bg-darwin-surface rounded-xl hover:bg-darwin-surface/70 transition-colors"
            >
              {React.createElement(SEARCH_MODE_CONFIG[mode].icon, {
                className: cn('w-4 h-4', SEARCH_MODE_CONFIG[mode].color)
              })}
              <span className="text-sm font-medium">{SEARCH_MODE_CONFIG[mode].label}</span>
              <ChevronDown className="w-4 h-4 text-darwin-text-muted" />
            </button>

            {/* Mode Dropdown */}
            <AnimatePresence>
              {showModeSelector && (
                <>
                  <div
                    className="fixed inset-0 z-40"
                    onClick={() => setShowModeSelector(false)}
                  />
                  <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    className="absolute top-full mt-2 left-0 glass rounded-xl border border-darwin-border shadow-2xl z-50 overflow-hidden min-w-[280px]"
                  >
                    {(Object.entries(SEARCH_MODE_CONFIG) as [SearchMode, typeof SEARCH_MODE_CONFIG[SearchMode]][]).map(([key, config]) => {
                      const Icon = config.icon
                      const isSelected = mode === key

                      return (
                        <button
                          key={key}
                          onClick={() => {
                            setMode(key)
                            setShowModeSelector(false)
                          }}
                          className={cn(
                            'w-full flex items-center gap-3 px-4 py-3 hover:bg-darwin-surface/50 transition-colors',
                            isSelected && 'bg-darwin-primary/10'
                          )}
                        >
                          <Icon className={cn('w-5 h-5', config.color)} />
                          <div className="flex-1 text-left">
                            <div className="font-semibold text-sm">{config.label}</div>
                            <div className="text-xs text-darwin-text-muted">
                              {config.description}
                            </div>
                          </div>
                          {isSelected && (
                            <Check className="w-4 h-4 text-darwin-primary" />
                          )}
                        </button>
                      )
                    })}
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>

          {/* Search Input */}
          <div className="flex-1 relative">
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value)
                setShowSuggestions(e.target.value.length > 0)
              }}
              onKeyDown={handleKeyDown}
              onFocus={() => setShowSuggestions(query.length > 0)}
              placeholder={placeholder}
              className="w-full bg-transparent outline-none text-lg"
            />

            {/* Suggestions Dropdown */}
            <AnimatePresence>
              {showSuggestions && suggestions.length > 0 && (
                <>
                  <div
                    className="fixed inset-0 z-30"
                    onClick={() => setShowSuggestions(false)}
                  />
                  <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    className="absolute top-full mt-2 left-0 right-0 glass rounded-xl border border-darwin-border shadow-2xl z-40 overflow-hidden"
                  >
                    <div className="max-h-80 overflow-y-auto">
                      {suggestions.map((suggestion, i) => (
                        <SuggestionItem
                          key={i}
                          suggestion={suggestion}
                          onClick={() => {
                            setQuery(suggestion.text)
                            setShowSuggestions(false)
                            inputRef.current?.focus()
                          }}
                        />
                      ))}
                    </div>
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2">
            {/* Advanced Filters Toggle */}
            <button
              onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
              className={cn(
                'p-2 rounded-xl transition-colors relative',
                showAdvancedFilters
                  ? 'bg-darwin-primary text-white'
                  : 'hover:bg-darwin-surface'
              )}
              title="Advanced filters"
            >
              <Sliders className="w-5 h-5" />
              {activeFilterCount > 0 && (
                <div className="absolute -top-1 -right-1 w-5 h-5 bg-darwin-accent rounded-full flex items-center justify-center text-xs font-bold text-white">
                  {activeFilterCount}
                </div>
              )}
            </button>

            {/* Clear Query */}
            {query && (
              <button
                onClick={() => {
                  setQuery('')
                  inputRef.current?.focus()
                }}
                className="p-2 hover:bg-darwin-surface rounded-xl transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            )}

            {/* Search Button */}
            <button
              onClick={handleSearch}
              disabled={!query.trim() || isSearching}
              className={cn(
                'px-6 py-2 rounded-xl font-semibold transition-all flex items-center gap-2',
                query.trim() && !isSearching
                  ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white hover:scale-105'
                  : 'bg-darwin-surface text-darwin-text-muted cursor-not-allowed'
              )}
            >
              <Search className="w-5 h-5" />
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>

        {/* Active Filters */}
        {activeFilterCount > 0 && (
          <div className="px-4 pb-4 flex flex-wrap items-center gap-2">
            <span className="text-sm text-darwin-text-muted">Filters:</span>

            <AnimatePresence mode="popLayout">
              {filters.domains.map(domain => (
                <FilterChip
                  key={domain}
                  label={domain}
                  onRemove={() => removeDomain(domain)}
                  icon={Tag}
                />
              ))}

              {filters.sourceTypes.map(type => (
                <FilterChip
                  key={type}
                  label={SOURCE_TYPE_CONFIG[type].label}
                  onRemove={() => removeSourceType(type)}
                  icon={SOURCE_TYPE_CONFIG[type].icon}
                />
              ))}
            </AnimatePresence>

            <button
              onClick={clearAllFilters}
              className="text-sm text-darwin-error hover:underline ml-2"
            >
              Clear all
            </button>
          </div>
        )}

        {/* Advanced Filters Panel */}
        <AnimatePresence>
          {showAdvancedFilters && (
            <AdvancedFiltersPanel
              filters={filters}
              onFiltersChange={setFilters}
              availableDomains={availableDomains}
              availableTags={availableTags}
            />
          )}
        </AnimatePresence>
      </div>

      {/* Search Tips */}
      {!query && !isSearching && (
        <div className="mt-4 text-sm text-darwin-text-muted">
          <span className="font-semibold">Tips:</span> Use semantic search for concepts,
          keyword for exact matches, or hybrid for comprehensive results.
        </div>
      )}
    </div>
  )
}

// Hook for search management
export function useSearchInterface() {
  const [results, setResults] = useState<any[]>([])
  const [isSearching, setIsSearching] = useState(false)
  const [lastQuery, setLastQuery] = useState<SearchQuery | null>(null)
  const [searchHistory, setSearchHistory] = useState<string[]>([])

  const performSearch = async (query: SearchQuery) => {
    setIsSearching(true)
    setLastQuery(query)

    // Add to history
    if (!searchHistory.includes(query.query)) {
      setSearchHistory(prev => [query.query, ...prev.slice(0, 9)])
    }

    // Simulate API call (replace with actual backend integration)
    setTimeout(() => {
      // Mock results
      setResults([
        {
          id: '1',
          title: 'Sample Result',
          content: 'This is a demo search result',
          relevance: 0.95,
          source: 'paper',
          domain: 'biomaterials'
        }
      ])
      setIsSearching(false)
    }, 1000)
  }

  const clearResults = () => {
    setResults([])
    setLastQuery(null)
  }

  return {
    results,
    isSearching,
    lastQuery,
    searchHistory,
    performSearch,
    clearResults
  }
}
