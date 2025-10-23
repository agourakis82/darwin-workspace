"use client"

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  FileText,
  Database,
  MessageSquare,
  Code,
  ExternalLink,
  Copy,
  Check,
  ChevronDown,
  ChevronUp,
  Star,
  Calendar,
  User,
  Tag,
  TrendingUp,
  Hash,
  Zap,
  Filter,
  Download,
  Eye
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Sources List
 *
 * Displays RAG search results with:
 * - Relevance scores
 * - Source metadata
 * - Citations
 * - Snippets with highlighting
 * - Sorting and filtering
 * - Quick actions (view, cite, copy)
 * - Expandable details
 */

export type SourceType = 'paper' | 'code' | 'conversation' | 'document' | 'dataset'

export interface Source {
  id: string
  title: string
  content: string
  snippet?: string
  type: SourceType
  relevance: number
  domain: string
  url?: string
  author?: string
  date?: Date
  citations?: number
  tags?: string[]
  metadata?: {
    journal?: string
    doi?: string
    arxiv?: string
    github?: string
    conversationId?: string
    [key: string]: any
  }
}

interface SourcesListProps {
  sources: Source[]
  searchQuery?: string
  onSourceClick?: (source: Source) => void
  onCiteSource?: (source: Source) => void
  sortBy?: 'relevance' | 'date' | 'citations'
  onSortChange?: (sort: 'relevance' | 'date' | 'citations') => void
  filterType?: SourceType | 'all'
  onFilterChange?: (type: SourceType | 'all') => void
  loading?: boolean
  className?: string
}

// Source type configuration
const SOURCE_TYPE_CONFIG = {
  paper: {
    label: 'Paper',
    icon: FileText,
    color: 'text-blue-500',
    bg: 'bg-blue-500/10',
    border: 'border-blue-500/30'
  },
  code: {
    label: 'Code',
    icon: Code,
    color: 'text-green-500',
    bg: 'bg-green-500/10',
    border: 'border-green-500/30'
  },
  conversation: {
    label: 'Conversation',
    icon: MessageSquare,
    color: 'text-purple-500',
    bg: 'bg-purple-500/10',
    border: 'border-purple-500/30'
  },
  document: {
    label: 'Document',
    icon: FileText,
    color: 'text-orange-500',
    bg: 'bg-orange-500/10',
    border: 'border-orange-500/30'
  },
  dataset: {
    label: 'Dataset',
    icon: Database,
    color: 'text-cyan-500',
    bg: 'bg-cyan-500/10',
    border: 'border-cyan-500/30'
  }
}

// Relevance score badge
function RelevanceScore({ score }: { score: number }) {
  const percentage = Math.round(score * 100)

  const getColor = () => {
    if (percentage >= 90) return 'text-green-500 bg-green-500/10 border-green-500/30'
    if (percentage >= 70) return 'text-blue-500 bg-blue-500/10 border-blue-500/30'
    if (percentage >= 50) return 'text-yellow-500 bg-yellow-500/10 border-yellow-500/30'
    return 'text-gray-500 bg-gray-500/10 border-gray-500/30'
  }

  return (
    <div className={cn('px-3 py-1 rounded-lg border text-sm font-semibold', getColor())}>
      {percentage}%
    </div>
  )
}

// Highlight search query in text
function HighlightedText({ text, query }: { text: string; query?: string }) {
  if (!query) return <span>{text}</span>

  const parts = text.split(new RegExp(`(${query})`, 'gi'))

  return (
    <span>
      {parts.map((part, i) =>
        part.toLowerCase() === query.toLowerCase() ? (
          <mark key={i} className="bg-darwin-warning/30 font-semibold">
            {part}
          </mark>
        ) : (
          <span key={i}>{part}</span>
        )
      )}
    </span>
  )
}

// Source card component
function SourceCard({
  source,
  searchQuery,
  onSourceClick,
  onCiteSource
}: {
  source: Source
  searchQuery?: string
  onSourceClick?: (source: Source) => void
  onCiteSource?: (source: Source) => void
}) {
  const [expanded, setExpanded] = useState(false)
  const [copied, setCopied] = useState(false)

  const config = SOURCE_TYPE_CONFIG[source.type]
  const Icon = config.icon

  const handleCopy = () => {
    navigator.clipboard.writeText(source.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const formatDate = (date?: Date) => {
    if (!date) return null
    return new Date(date).toLocaleDateString('pt-BR', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  const getCitationText = () => {
    // Generate citation in APA format
    const author = source.author || 'Unknown Author'
    const year = source.date ? new Date(source.date).getFullYear() : 'n.d.'
    const title = source.title

    let citation = `${author} (${year}). ${title}.`

    if (source.metadata?.journal) {
      citation += ` ${source.metadata.journal}.`
    }

    if (source.metadata?.doi) {
      citation += ` https://doi.org/${source.metadata.doi}`
    } else if (source.url) {
      citation += ` Retrieved from ${source.url}`
    }

    return citation
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'glass rounded-xl border-2 overflow-hidden group hover:border-darwin-primary/30 transition-colors',
        config.border
      )}
    >
      {/* Header */}
      <div className="p-4">
        <div className="flex items-start gap-3 mb-3">
          {/* Icon */}
          <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', config.bg)}>
            <Icon className={cn('w-5 h-5', config.color)} />
          </div>

          {/* Title & Metadata */}
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-3 mb-2">
              <h3 className="font-bold text-lg leading-tight">
                <HighlightedText text={source.title} query={searchQuery} />
              </h3>
              <RelevanceScore score={source.relevance} />
            </div>

            <div className="flex flex-wrap items-center gap-2 text-sm text-darwin-text-muted">
              {/* Type */}
              <span className={cn('px-2 py-0.5 rounded font-medium', config.bg, config.color)}>
                {config.label}
              </span>

              {/* Domain */}
              <span className="flex items-center gap-1">
                <Tag className="w-3 h-3" />
                {source.domain}
              </span>

              {/* Date */}
              {source.date && (
                <>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3 h-3" />
                    {formatDate(source.date)}
                  </span>
                </>
              )}

              {/* Author */}
              {source.author && (
                <>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <User className="w-3 h-3" />
                    {source.author}
                  </span>
                </>
              )}

              {/* Citations */}
              {source.citations !== undefined && (
                <>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <Star className="w-3 h-3" />
                    {source.citations} citations
                  </span>
                </>
              )}
            </div>
          </div>
        </div>

        {/* Snippet */}
        <div className="mb-3">
          <p className="text-darwin-text-muted leading-relaxed line-clamp-3">
            <HighlightedText
              text={source.snippet || source.content}
              query={searchQuery}
            />
          </p>
        </div>

        {/* Tags */}
        {source.tags && source.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-3">
            {source.tags.slice(0, 5).map((tag, i) => (
              <span
                key={i}
                className="px-2 py-0.5 bg-darwin-surface rounded text-xs text-darwin-text-muted"
              >
                #{tag}
              </span>
            ))}
            {source.tags.length > 5 && (
              <span className="text-xs text-darwin-text-muted">
                +{source.tags.length - 5} more
              </span>
            )}
          </div>
        )}

        {/* Actions */}
        <div className="flex items-center gap-2">
          {onSourceClick && (
            <button
              onClick={() => onSourceClick(source)}
              className="flex items-center gap-2 px-4 py-2 bg-darwin-primary text-white rounded-lg hover:scale-105 transition-transform text-sm font-medium"
            >
              <Eye className="w-4 h-4" />
              View Full
            </button>
          )}

          {onCiteSource && (
            <button
              onClick={() => onCiteSource(source)}
              className="flex items-center gap-2 px-4 py-2 bg-darwin-surface hover:bg-darwin-surface/70 rounded-lg transition-colors text-sm font-medium"
            >
              <FileText className="w-4 h-4" />
              Cite
            </button>
          )}

          <button
            onClick={handleCopy}
            className="p-2 hover:bg-darwin-surface rounded-lg transition-colors"
            title="Copy content"
          >
            {copied ? (
              <Check className="w-4 h-4 text-green-500" />
            ) : (
              <Copy className="w-4 h-4" />
            )}
          </button>

          {source.url && (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="p-2 hover:bg-darwin-surface rounded-lg transition-colors"
              title="Open source"
            >
              <ExternalLink className="w-4 h-4" />
            </a>
          )}

          {source.metadata?.doi && (
            <a
              href={`https://doi.org/${source.metadata.doi}`}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-darwin-primary hover:underline ml-auto"
            >
              DOI
            </a>
          )}

          <button
            onClick={() => setExpanded(!expanded)}
            className="p-2 hover:bg-darwin-surface rounded-lg transition-colors ml-auto"
          >
            {expanded ? (
              <ChevronUp className="w-4 h-4" />
            ) : (
              <ChevronDown className="w-4 h-4" />
            )}
          </button>
        </div>
      </div>

      {/* Expanded Details */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-darwin-border overflow-hidden"
          >
            <div className="p-4 bg-darwin-surface/30 space-y-4">
              {/* Full Content */}
              <div>
                <h4 className="text-sm font-semibold mb-2">Full Content</h4>
                <p className="text-sm text-darwin-text-muted leading-relaxed whitespace-pre-wrap">
                  {source.content}
                </p>
              </div>

              {/* Citation */}
              <div>
                <h4 className="text-sm font-semibold mb-2">Citation (APA)</h4>
                <div className="flex items-start gap-2">
                  <p className="flex-1 text-sm text-darwin-text-muted font-mono bg-darwin-surface p-3 rounded-lg">
                    {getCitationText()}
                  </p>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(getCitationText())
                    }}
                    className="p-2 hover:bg-darwin-surface rounded-lg transition-colors"
                    title="Copy citation"
                  >
                    <Copy className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* Metadata */}
              {source.metadata && Object.keys(source.metadata).length > 0 && (
                <div>
                  <h4 className="text-sm font-semibold mb-2">Metadata</h4>
                  <div className="space-y-1 text-sm">
                    {Object.entries(source.metadata).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="text-darwin-text-muted capitalize">
                          {key.replace(/_/g, ' ')}:
                        </span>
                        <span className="font-semibold">{String(value)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function SourcesList({
  sources,
  searchQuery,
  onSourceClick,
  onCiteSource,
  sortBy = 'relevance',
  onSortChange,
  filterType = 'all',
  onFilterChange,
  loading = false,
  className
}: SourcesListProps) {
  const [localSortBy, setLocalSortBy] = useState(sortBy)
  const [localFilterType, setLocalFilterType] = useState(filterType)

  const handleSortChange = (sort: typeof sortBy) => {
    setLocalSortBy(sort)
    onSortChange?.(sort)
  }

  const handleFilterChange = (type: typeof filterType) => {
    setLocalFilterType(type)
    onFilterChange?.(type)
  }

  // Filter sources
  const filteredSources = localFilterType === 'all'
    ? sources
    : sources.filter(s => s.type === localFilterType)

  // Sort sources
  const sortedSources = [...filteredSources].sort((a, b) => {
    switch (localSortBy) {
      case 'relevance':
        return b.relevance - a.relevance
      case 'date':
        return (b.date?.getTime() || 0) - (a.date?.getTime() || 0)
      case 'citations':
        return (b.citations || 0) - (a.citations || 0)
      default:
        return 0
    }
  })

  if (loading) {
    return (
      <div className={cn('flex items-center justify-center h-64', className)}>
        <div className="text-center">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
            className="w-12 h-12 border-4 border-darwin-primary border-t-transparent rounded-full mx-auto mb-4"
          />
          <p className="text-darwin-text-muted">Loading sources...</p>
        </div>
      </div>
    )
  }

  if (sources.length === 0) {
    return (
      <div className={cn('flex items-center justify-center h-64', className)}>
        <div className="text-center">
          <Database className="w-16 h-16 text-darwin-text-muted mx-auto mb-4" />
          <h3 className="text-xl font-bold mb-2">No Sources Found</h3>
          <p className="text-darwin-text-muted">
            Try adjusting your search query or filters
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className={cn('space-y-4', className)}>
      {/* Toolbar */}
      <div className="flex items-center justify-between gap-4 flex-wrap">
        {/* Results Count */}
        <div className="text-sm text-darwin-text-muted">
          <span className="font-semibold">{sortedSources.length}</span> sources found
          {localFilterType !== 'all' && (
            <span> • Filtered by {SOURCE_TYPE_CONFIG[localFilterType].label}</span>
          )}
        </div>

        <div className="flex items-center gap-3">
          {/* Filter by Type */}
          <select
            value={localFilterType}
            onChange={(e) => handleFilterChange(e.target.value as typeof filterType)}
            className="px-3 py-2 bg-darwin-surface rounded-lg outline-none text-sm"
          >
            <option value="all">All Types</option>
            {(Object.keys(SOURCE_TYPE_CONFIG) as SourceType[]).map(type => (
              <option key={type} value={type}>
                {SOURCE_TYPE_CONFIG[type].label}
              </option>
            ))}
          </select>

          {/* Sort By */}
          <select
            value={localSortBy}
            onChange={(e) => handleSortChange(e.target.value as typeof sortBy)}
            className="px-3 py-2 bg-darwin-surface rounded-lg outline-none text-sm"
          >
            <option value="relevance">Sort by Relevance</option>
            <option value="date">Sort by Date</option>
            <option value="citations">Sort by Citations</option>
          </select>
        </div>
      </div>

      {/* Sources List */}
      <div className="space-y-4">
        {sortedSources.map((source) => (
          <SourceCard
            key={source.id}
            source={source}
            searchQuery={searchQuery}
            onSourceClick={onSourceClick}
            onCiteSource={onCiteSource}
          />
        ))}
      </div>

      {/* Load More (if needed) */}
      {sortedSources.length > 10 && (
        <div className="flex justify-center pt-4">
          <button className="px-6 py-3 bg-darwin-surface hover:bg-darwin-surface/70 rounded-xl transition-colors font-medium">
            Load More Results
          </button>
        </div>
      )}
    </div>
  )
}

// Hook for sources list management
export function useSourcesList() {
  const [sources, setSources] = useState<Source[]>([])
  const [loading, setLoading] = useState(false)
  const [sortBy, setSortBy] = useState<'relevance' | 'date' | 'citations'>('relevance')
  const [filterType, setFilterType] = useState<SourceType | 'all'>('all')

  const loadSources = async (query: string) => {
    setLoading(true)
    // Simulate API call
    setTimeout(() => {
      // Mock data
      setSources([
        {
          id: '1',
          title: 'Sample Research Paper',
          content: 'This is the full content of the research paper...',
          snippet: 'Key findings from the study...',
          type: 'paper',
          relevance: 0.95,
          domain: 'biomaterials',
          author: 'John Doe',
          date: new Date('2024-01-15'),
          citations: 42,
          tags: ['biomaterials', 'scaffolds', 'tissue-engineering'],
          metadata: {
            journal: 'Nature Materials',
            doi: '10.1038/nmat.2024.001'
          }
        }
      ])
      setLoading(false)
    }, 1000)
  }

  return {
    sources,
    loading,
    sortBy,
    filterType,
    setSortBy,
    setFilterType,
    loadSources
  }
}
