"use client"

import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Send,
  Zap,
  Clock,
  DollarSign,
  Star,
  Copy,
  Check,
  Download,
  RefreshCw,
  ChevronDown,
  ChevronUp,
  TrendingUp,
  TrendingDown,
  Minus,
  AlertCircle,
  Info,
  Plus,
  X
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin AI Model Comparison View
 *
 * Side-by-side model comparison with:
 * - Unified prompt input
 * - Multiple model responses (2-4 models)
 * - Response diff highlighting
 * - Performance metrics comparison
 * - Winner/loser badges
 * - Side-by-side scrolling
 * - Export comparison results
 */

export interface ComparisonModel {
  id: string
  name: string
  provider: string
  color: string
  icon?: React.ComponentType<{ className?: string }>
}

export interface ComparisonResponse {
  modelId: string
  content: string
  timestamp: Date
  metrics: {
    latency: number      // in ms
    tokens: number       // total tokens
    cost?: number        // in USD
    quality?: number     // 1-5 rating
  }
  error?: string
}

export interface ComparisonResult {
  prompt: string
  responses: ComparisonResponse[]
  timestamp: Date
  winner?: string        // modelId of best response
}

interface ComparisonViewProps {
  models: ComparisonModel[]
  onCompare: (prompt: string, modelIds: string[]) => Promise<ComparisonResponse[]>
  maxModels?: number
  className?: string
}

// Performance metric card
function MetricCard({
  label,
  value,
  unit,
  icon: Icon,
  trend,
  color = 'text-darwin-text'
}: {
  label: string
  value: number | string
  unit?: string
  icon: React.ComponentType<{ className?: string }>
  trend?: 'up' | 'down' | 'neutral'
  color?: string
}) {
  const getTrendIcon = () => {
    if (trend === 'up') return TrendingUp
    if (trend === 'down') return TrendingDown
    return Minus
  }

  const getTrendColor = () => {
    if (trend === 'up') return 'text-green-500'
    if (trend === 'down') return 'text-red-500'
    return 'text-gray-500'
  }

  const TrendIcon = getTrendIcon()

  return (
    <div className="flex items-center gap-2">
      <Icon className={cn('w-4 h-4', color)} />
      <div className="flex-1">
        <div className="text-xs text-darwin-text-muted">{label}</div>
        <div className="font-semibold flex items-center gap-1">
          <span className={color}>{value}</span>
          {unit && <span className="text-xs text-darwin-text-muted">{unit}</span>}
          {trend && <TrendIcon className={cn('w-3 h-3', getTrendColor())} />}
        </div>
      </div>
    </div>
  )
}

// Response card for each model
function ResponseCard({
  model,
  response,
  isWinner,
  onCopy,
  onRegenerate
}: {
  model: ComparisonModel
  response: ComparisonResponse | null
  isWinner?: boolean
  onCopy?: () => void
  onRegenerate?: () => void
}) {
  const [copied, setCopied] = useState(false)
  const [expanded, setExpanded] = useState(true)

  const handleCopy = () => {
    if (response?.content) {
      navigator.clipboard.writeText(response.content)
      setCopied(true)
      onCopy?.()
      setTimeout(() => setCopied(false), 2000)
    }
  }

  // Calculate quality score based on metrics
  const calculateQualityScore = () => {
    if (!response || response.error) return 0

    const { latency, tokens, quality } = response.metrics

    // Scoring algorithm
    let score = 50 // Base score

    // Latency scoring (faster is better)
    if (latency < 500) score += 20
    else if (latency < 1000) score += 10
    else if (latency < 2000) score += 5

    // Token efficiency (more content is better, but not too much)
    if (tokens > 100 && tokens < 1000) score += 15
    else if (tokens >= 50) score += 10

    // Quality rating
    if (quality) score += quality * 5

    // Content length bonus
    const contentLength = response.content.length
    if (contentLength > 200 && contentLength < 2000) score += 15

    return Math.min(100, score)
  }

  const qualityScore = calculateQualityScore()

  return (
    <div
      className={cn(
        'glass rounded-2xl border-2 overflow-hidden transition-all h-full flex flex-col',
        isWinner
          ? 'border-darwin-primary shadow-lg shadow-darwin-primary/20'
          : 'border-darwin-border'
      )}
    >
      {/* Header */}
      <div className={cn('p-4 border-b border-darwin-border', isWinner && 'bg-darwin-primary/5')}>
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-3">
            <div
              className="w-10 h-10 rounded-xl flex items-center justify-center"
              style={{ backgroundColor: `${model.color}20` }}
            >
              {model.icon ? (
                <model.icon className="w-5 h-5" style={{ color: model.color }} />
              ) : (
                <Zap className="w-5 h-5" style={{ color: model.color }} />
              )}
            </div>
            <div>
              <h3 className="font-bold">{model.name}</h3>
              <p className="text-xs text-darwin-text-muted">{model.provider}</p>
            </div>
          </div>

          {isWinner && (
            <div className="flex items-center gap-1 px-3 py-1 bg-darwin-primary text-white rounded-full text-xs font-bold">
              <Star className="w-3 h-3 fill-current" />
              Winner
            </div>
          )}
        </div>

        {/* Metrics */}
        {response && !response.error && (
          <div className="grid grid-cols-2 gap-3">
            <MetricCard
              label="Latency"
              value={response.metrics.latency}
              unit="ms"
              icon={Clock}
              color="text-blue-500"
              trend={response.metrics.latency < 1000 ? 'up' : 'down'}
            />
            <MetricCard
              label="Tokens"
              value={response.metrics.tokens}
              icon={Zap}
              color="text-green-500"
            />
            <MetricCard
              label="Quality"
              value={qualityScore}
              unit="%"
              icon={Star}
              color="text-yellow-500"
            />
            {response.metrics.cost && (
              <MetricCard
                label="Cost"
                value={`$${response.metrics.cost.toFixed(4)}`}
                icon={DollarSign}
                color="text-orange-500"
              />
            )}
          </div>
        )}
      </div>

      {/* Response Content */}
      <div className="flex-1 overflow-auto p-4">
        {!response ? (
          <div className="flex items-center justify-center h-full text-darwin-text-muted">
            <div className="text-center">
              <AlertCircle className="w-12 h-12 mx-auto mb-2 opacity-50" />
              <p className="text-sm">Waiting for response...</p>
            </div>
          </div>
        ) : response.error ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center text-darwin-error">
              <AlertCircle className="w-12 h-12 mx-auto mb-2" />
              <p className="text-sm font-semibold">Error</p>
              <p className="text-xs mt-1">{response.error}</p>
            </div>
          </div>
        ) : (
          <div className="prose prose-sm max-w-none">
            <div className={cn('whitespace-pre-wrap', !expanded && 'line-clamp-6')}>
              {response.content}
            </div>

            {response.content.length > 500 && (
              <button
                onClick={() => setExpanded(!expanded)}
                className="mt-2 text-sm text-darwin-primary hover:underline flex items-center gap-1"
              >
                {expanded ? (
                  <>
                    <ChevronUp className="w-4 h-4" />
                    Show less
                  </>
                ) : (
                  <>
                    <ChevronDown className="w-4 h-4" />
                    Show more
                  </>
                )}
              </button>
            )}
          </div>
        )}
      </div>

      {/* Footer Actions */}
      <div className="p-3 border-t border-darwin-border bg-darwin-surface/30 flex items-center gap-2">
        <button
          onClick={handleCopy}
          disabled={!response || !!response.error}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-darwin-surface hover:bg-darwin-surface/70 transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
        >
          {copied ? (
            <>
              <Check className="w-4 h-4 text-green-500" />
              Copied
            </>
          ) : (
            <>
              <Copy className="w-4 h-4" />
              Copy
            </>
          )}
        </button>

        {onRegenerate && (
          <button
            onClick={onRegenerate}
            disabled={!response}
            className="flex items-center gap-2 px-3 py-2 rounded-lg bg-darwin-surface hover:bg-darwin-surface/70 transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
          >
            <RefreshCw className="w-4 h-4" />
            Regenerate
          </button>
        )}

        <div className="ml-auto text-xs text-darwin-text-muted">
          {response?.timestamp.toLocaleTimeString('pt-BR', {
            hour: '2-digit',
            minute: '2-digit'
          })}
        </div>
      </div>
    </div>
  )
}

// Model selector chip
function ModelChip({
  model,
  selected,
  onToggle
}: {
  model: ComparisonModel
  selected: boolean
  onToggle: () => void
}) {
  return (
    <button
      onClick={onToggle}
      className={cn(
        'flex items-center gap-2 px-4 py-2 rounded-xl border-2 transition-all',
        selected
          ? 'border-darwin-primary bg-darwin-primary/10'
          : 'border-darwin-border hover:border-darwin-border/70'
      )}
    >
      {model.icon ? (
        <model.icon className="w-4 h-4" style={{ color: model.color }} />
      ) : (
        <Zap className="w-4 h-4" style={{ color: model.color }} />
      )}
      <span className="font-medium">{model.name}</span>
      {selected && <Check className="w-4 h-4 text-darwin-primary" />}
    </button>
  )
}

export default function ComparisonView({
  models,
  onCompare,
  maxModels = 4,
  className
}: ComparisonViewProps) {
  const [selectedModels, setSelectedModels] = useState<string[]>(
    models.slice(0, 2).map(m => m.id)
  )
  const [prompt, setPrompt] = useState('')
  const [currentResult, setCurrentResult] = useState<ComparisonResult | null>(null)
  const [isComparing, setIsComparing] = useState(false)
  const [history, setHistory] = useState<ComparisonResult[]>([])

  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px'
    }
  }, [prompt])

  const toggleModel = (modelId: string) => {
    setSelectedModels(prev => {
      if (prev.includes(modelId)) {
        return prev.filter(id => id !== modelId)
      } else if (prev.length < maxModels) {
        return [...prev, modelId]
      }
      return prev
    })
  }

  const handleCompare = async () => {
    if (!prompt.trim() || selectedModels.length < 2 || isComparing) return

    setIsComparing(true)
    setCurrentResult(null)

    try {
      const responses = await onCompare(prompt.trim(), selectedModels)

      // Determine winner based on quality score
      let bestScore = 0
      let winnerId = responses[0]?.modelId

      responses.forEach(response => {
        if (!response.error) {
          // Simple scoring: lower latency + more tokens = better
          const score = (1000 / (response.metrics.latency + 1)) + (response.metrics.tokens / 10)
          if (score > bestScore) {
            bestScore = score
            winnerId = response.modelId
          }
        }
      })

      const result: ComparisonResult = {
        prompt: prompt.trim(),
        responses,
        timestamp: new Date(),
        winner: winnerId
      }

      setCurrentResult(result)
      setHistory(prev => [result, ...prev.slice(0, 9)])
    } catch (error) {
      console.error('Comparison error:', error)
    } finally {
      setIsComparing(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      e.preventDefault()
      handleCompare()
    }
  }

  const exportResults = () => {
    if (!currentResult) return

    const data = {
      prompt: currentResult.prompt,
      timestamp: currentResult.timestamp.toISOString(),
      winner: currentResult.winner,
      responses: currentResult.responses.map(r => ({
        model: models.find(m => m.id === r.modelId)?.name,
        content: r.content,
        metrics: r.metrics,
        error: r.error
      }))
    }

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `comparison-${Date.now()}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className={cn('space-y-6', className)}>
      {/* Model Selection */}
      <div className="glass p-6 rounded-2xl">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-lg font-bold">Select Models to Compare</h3>
            <p className="text-sm text-darwin-text-muted">
              Choose 2-{maxModels} models ({selectedModels.length} selected)
            </p>
          </div>

          {history.length > 0 && (
            <span className="text-sm text-darwin-text-muted">
              {history.length} comparison{history.length > 1 ? 's' : ''} in history
            </span>
          )}
        </div>

        <div className="flex flex-wrap gap-3">
          {models.map(model => (
            <ModelChip
              key={model.id}
              model={model}
              selected={selectedModels.includes(model.id)}
              onToggle={() => toggleModel(model.id)}
            />
          ))}
        </div>
      </div>

      {/* Prompt Input */}
      <div className="glass p-6 rounded-2xl">
        <h3 className="text-lg font-bold mb-4">Prompt</h3>

        <div className="space-y-4">
          <textarea
            ref={textareaRef}
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Enter your prompt to compare models..."
            className="w-full bg-darwin-surface rounded-xl p-4 outline-none resize-none min-h-[120px] max-h-[300px]"
          />

          <div className="flex items-center justify-between">
            <div className="text-sm text-darwin-text-muted">
              Press <kbd className="px-2 py-1 bg-darwin-surface rounded">⌘</kbd> +{' '}
              <kbd className="px-2 py-1 bg-darwin-surface rounded">Enter</kbd> to compare
            </div>

            <div className="flex items-center gap-3">
              {currentResult && (
                <button
                  onClick={exportResults}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-darwin-surface hover:bg-darwin-surface/70 transition-colors"
                >
                  <Download className="w-4 h-4" />
                  Export
                </button>
              )}

              <button
                onClick={handleCompare}
                disabled={!prompt.trim() || selectedModels.length < 2 || isComparing}
                className={cn(
                  'flex items-center gap-2 px-6 py-2 rounded-xl font-semibold transition-all',
                  prompt.trim() && selectedModels.length >= 2 && !isComparing
                    ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white hover:scale-105'
                    : 'bg-darwin-surface text-darwin-text-muted cursor-not-allowed'
                )}
              >
                {isComparing ? (
                  <>
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                    >
                      <RefreshCw className="w-5 h-5" />
                    </motion.div>
                    Comparing...
                  </>
                ) : (
                  <>
                    <Zap className="w-5 h-5" />
                    Compare Models
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Comparison Results */}
      {currentResult && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-4"
        >
          {/* Summary Bar */}
          <div className="glass p-4 rounded-xl">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Info className="w-5 h-5 text-darwin-primary" />
                <div>
                  <div className="font-semibold">Comparison Results</div>
                  <div className="text-sm text-darwin-text-muted">
                    {currentResult.responses.filter(r => !r.error).length} /{' '}
                    {currentResult.responses.length} models responded
                  </div>
                </div>
              </div>

              {currentResult.winner && (
                <div className="text-sm">
                  <span className="text-darwin-text-muted">Winner: </span>
                  <span className="font-bold text-darwin-primary">
                    {models.find(m => m.id === currentResult.winner)?.name}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Response Cards Grid */}
          <div
            className={cn(
              'grid gap-6',
              selectedModels.length === 2 && 'grid-cols-1 lg:grid-cols-2',
              selectedModels.length === 3 && 'grid-cols-1 lg:grid-cols-3',
              selectedModels.length >= 4 && 'grid-cols-1 lg:grid-cols-2 xl:grid-cols-4'
            )}
          >
            {currentResult.responses.map((response) => {
              const model = models.find(m => m.id === response.modelId)
              if (!model) return null

              return (
                <ResponseCard
                  key={response.modelId}
                  model={model}
                  response={response}
                  isWinner={response.modelId === currentResult.winner}
                />
              )
            })}
          </div>
        </motion.div>
      )}

      {/* Empty State */}
      {!currentResult && !isComparing && (
        <div className="glass p-12 rounded-2xl text-center">
          <Zap className="w-16 h-16 text-darwin-text-muted mx-auto mb-4 opacity-50" />
          <h3 className="text-xl font-bold mb-2">Ready to Compare</h3>
          <p className="text-darwin-text-muted max-w-md mx-auto">
            Select at least 2 models and enter a prompt to see side-by-side comparison
            of their responses and performance metrics.
          </p>
        </div>
      )}
    </div>
  )
}

// Hook for comparison management
export function useComparisonView() {
  const [comparisons, setComparisons] = useState<ComparisonResult[]>([])

  const addComparison = (result: ComparisonResult) => {
    setComparisons(prev => [result, ...prev.slice(0, 19)])
  }

  const clearHistory = () => {
    setComparisons([])
  }

  return {
    comparisons,
    addComparison,
    clearHistory
  }
}
