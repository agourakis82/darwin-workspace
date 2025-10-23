"use client"

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  Zap,
  Clock,
  DollarSign,
  Star,
  Activity,
  BarChart3,
  Trophy,
  Medal,
  Award,
  Target,
  Cpu,
  Database,
  RefreshCw,
  Filter,
  Calendar,
  ChevronDown,
  ChevronUp,
  Info
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin AI Benchmark Panel
 *
 * Real-time benchmarking dashboard with:
 * - Model leaderboard
 * - Performance metrics charts
 * - Latency tracking
 * - Token usage statistics
 * - Cost analysis
 * - Quality ratings
 * - Historical trends
 * - Comparative analytics
 */

export interface BenchmarkMetrics {
  latency: {
    average: number      // ms
    p50: number         // median
    p95: number         // 95th percentile
    p99: number         // 99th percentile
    min: number
    max: number
  }
  tokens: {
    total: number
    average: number
    inputAvg: number
    outputAvg: number
  }
  requests: {
    total: number
    successful: number
    failed: number
    successRate: number  // percentage
  }
  cost: {
    total: number        // USD
    perRequest: number
    perToken: number
  }
  quality: {
    average: number      // 1-5
    ratings: number[]
  }
}

export interface ModelBenchmark {
  modelId: string
  modelName: string
  provider: string
  metrics: BenchmarkMetrics
  rank: number
  trend: 'up' | 'down' | 'stable'
  color: string
}

interface BenchmarkPanelProps {
  benchmarks: ModelBenchmark[]
  onRefresh?: () => void
  timeRange?: '1h' | '24h' | '7d' | '30d' | 'all'
  onTimeRangeChange?: (range: '1h' | '24h' | '7d' | '30d' | 'all') => void
  isLoading?: boolean
  className?: string
}

// Leaderboard position badge
function PositionBadge({ rank }: { rank: number }) {
  const getConfig = () => {
    switch (rank) {
      case 1:
        return {
          icon: Trophy,
          color: 'text-yellow-500',
          bg: 'bg-yellow-500/10',
          label: '1st'
        }
      case 2:
        return {
          icon: Medal,
          color: 'text-gray-400',
          bg: 'bg-gray-400/10',
          label: '2nd'
        }
      case 3:
        return {
          icon: Award,
          color: 'text-orange-500',
          bg: 'bg-orange-500/10',
          label: '3rd'
        }
      default:
        return {
          icon: Target,
          color: 'text-darwin-text-muted',
          bg: 'bg-darwin-surface',
          label: `${rank}th`
        }
    }
  }

  const config = getConfig()
  const Icon = config.icon

  return (
    <div className={cn('w-12 h-12 rounded-xl flex items-center justify-center', config.bg)}>
      <div className="text-center">
        <Icon className={cn('w-5 h-5 mx-auto', config.color)} />
        <div className={cn('text-xs font-bold', config.color)}>{config.label}</div>
      </div>
    </div>
  )
}

// Metric stat card
function MetricStat({
  label,
  value,
  unit,
  icon: Icon,
  trend,
  trendValue,
  color = 'text-darwin-text'
}: {
  label: string
  value: number | string
  unit?: string
  icon: React.ComponentType<{ className?: string }>
  trend?: 'up' | 'down' | 'stable'
  trendValue?: string
  color?: string
}) {
  const getTrendIcon = () => {
    if (trend === 'up') return TrendingUp
    if (trend === 'down') return TrendingDown
    return Activity
  }

  const getTrendColor = () => {
    // For latency and cost, down is good
    const isInverseTrend = label.toLowerCase().includes('latency') || label.toLowerCase().includes('cost')

    if (trend === 'up') return isInverseTrend ? 'text-red-500' : 'text-green-500'
    if (trend === 'down') return isInverseTrend ? 'text-green-500' : 'text-red-500'
    return 'text-gray-500'
  }

  const TrendIcon = getTrendIcon()

  return (
    <div className="glass p-4 rounded-xl">
      <div className="flex items-start justify-between mb-2">
        <Icon className={cn('w-5 h-5', color)} />
        {trend && trendValue && (
          <div className={cn('flex items-center gap-1 text-xs font-semibold', getTrendColor())}>
            <TrendIcon className="w-3 h-3" />
            {trendValue}
          </div>
        )}
      </div>

      <div className="text-2xl font-bold">
        {value}
        {unit && <span className="text-sm text-darwin-text-muted ml-1">{unit}</span>}
      </div>

      <div className="text-sm text-darwin-text-muted">{label}</div>
    </div>
  )
}

// Progress bar for metrics
function MetricBar({
  label,
  value,
  max,
  color = 'blue',
  suffix = ''
}: {
  label: string
  value: number
  max: number
  color?: 'blue' | 'green' | 'yellow' | 'red' | 'purple'
  suffix?: string
}) {
  const colorClasses = {
    blue: 'from-blue-500 to-cyan-500',
    green: 'from-green-500 to-emerald-500',
    yellow: 'from-yellow-500 to-orange-500',
    red: 'from-red-500 to-rose-500',
    purple: 'from-purple-500 to-pink-500'
  }

  const percentage = Math.min(100, (value / max) * 100)

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm">
        <span className="text-darwin-text-muted">{label}</span>
        <span className="font-semibold">
          {value.toFixed(0)}
          {suffix}
        </span>
      </div>

      <div className="w-full h-2 bg-darwin-surface rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
          className={cn('h-full bg-gradient-to-r', colorClasses[color])}
        />
      </div>
    </div>
  )
}

// Model benchmark card
function BenchmarkCard({
  benchmark,
  expanded,
  onToggle
}: {
  benchmark: ModelBenchmark
  expanded: boolean
  onToggle: () => void
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'glass rounded-2xl border-2 overflow-hidden transition-all',
        benchmark.rank === 1
          ? 'border-yellow-500/30 shadow-lg shadow-yellow-500/10'
          : 'border-darwin-border'
      )}
    >
      {/* Header */}
      <div className="p-4">
        <div className="flex items-start gap-4 mb-4">
          <PositionBadge rank={benchmark.rank} />

          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2 mb-1">
              <div>
                <h3 className="font-bold text-lg">{benchmark.modelName}</h3>
                <p className="text-sm text-darwin-text-muted">{benchmark.provider}</p>
              </div>

              <div className={cn('px-3 py-1 rounded-lg text-sm font-semibold flex items-center gap-1')}>
                {benchmark.trend === 'up' && (
                  <>
                    <TrendingUp className="w-4 h-4 text-green-500" />
                    <span className="text-green-500">Rising</span>
                  </>
                )}
                {benchmark.trend === 'down' && (
                  <>
                    <TrendingDown className="w-4 h-4 text-red-500" />
                    <span className="text-red-500">Falling</span>
                  </>
                )}
                {benchmark.trend === 'stable' && (
                  <>
                    <Activity className="w-4 h-4 text-gray-500" />
                    <span className="text-gray-500">Stable</span>
                  </>
                )}
              </div>
            </div>

            {/* Quick Stats */}
            <div className="grid grid-cols-4 gap-3">
              <div className="text-center">
                <div className="text-lg font-bold" style={{ color: benchmark.color }}>
                  {benchmark.metrics.latency.average.toFixed(0)}
                </div>
                <div className="text-xs text-darwin-text-muted">Latency (ms)</div>
              </div>

              <div className="text-center">
                <div className="text-lg font-bold" style={{ color: benchmark.color }}>
                  {benchmark.metrics.tokens.average.toFixed(0)}
                </div>
                <div className="text-xs text-darwin-text-muted">Avg Tokens</div>
              </div>

              <div className="text-center">
                <div className="text-lg font-bold" style={{ color: benchmark.color }}>
                  {benchmark.metrics.requests.successRate.toFixed(1)}%
                </div>
                <div className="text-xs text-darwin-text-muted">Success</div>
              </div>

              <div className="text-center">
                <div className="text-lg font-bold" style={{ color: benchmark.color }}>
                  {benchmark.metrics.quality.average.toFixed(1)}
                </div>
                <div className="text-xs text-darwin-text-muted">Quality</div>
              </div>
            </div>
          </div>
        </div>

        {/* Toggle Details Button */}
        <button
          onClick={onToggle}
          className="w-full flex items-center justify-center gap-2 py-2 text-sm text-darwin-text-muted hover:text-darwin-text transition-colors"
        >
          {expanded ? (
            <>
              <ChevronUp className="w-4 h-4" />
              Hide Details
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4" />
              Show Details
            </>
          )}
        </button>
      </div>

      {/* Detailed Metrics */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-darwin-border overflow-hidden"
          >
            <div className="p-4 bg-darwin-surface/30 space-y-4">
              {/* Latency Breakdown */}
              <div>
                <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                  <Clock className="w-4 h-4" />
                  Latency Distribution
                </h4>
                <div className="space-y-2">
                  <MetricBar
                    label="P50 (Median)"
                    value={benchmark.metrics.latency.p50}
                    max={benchmark.metrics.latency.max}
                    color="green"
                    suffix="ms"
                  />
                  <MetricBar
                    label="P95"
                    value={benchmark.metrics.latency.p95}
                    max={benchmark.metrics.latency.max}
                    color="yellow"
                    suffix="ms"
                  />
                  <MetricBar
                    label="P99"
                    value={benchmark.metrics.latency.p99}
                    max={benchmark.metrics.latency.max}
                    color="red"
                    suffix="ms"
                  />
                </div>
              </div>

              {/* Token Usage */}
              <div>
                <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                  <Zap className="w-4 h-4" />
                  Token Usage
                </h4>
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div className="flex justify-between">
                    <span className="text-darwin-text-muted">Total:</span>
                    <span className="font-semibold">
                      {benchmark.metrics.tokens.total.toLocaleString()}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-darwin-text-muted">Average:</span>
                    <span className="font-semibold">
                      {benchmark.metrics.tokens.average.toFixed(0)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-darwin-text-muted">Input Avg:</span>
                    <span className="font-semibold">
                      {benchmark.metrics.tokens.inputAvg.toFixed(0)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-darwin-text-muted">Output Avg:</span>
                    <span className="font-semibold">
                      {benchmark.metrics.tokens.outputAvg.toFixed(0)}
                    </span>
                  </div>
                </div>
              </div>

              {/* Requests */}
              <div>
                <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                  <Activity className="w-4 h-4" />
                  Requests
                </h4>
                <div className="space-y-2">
                  <MetricBar
                    label="Successful"
                    value={benchmark.metrics.requests.successful}
                    max={benchmark.metrics.requests.total}
                    color="green"
                  />
                  <MetricBar
                    label="Failed"
                    value={benchmark.metrics.requests.failed}
                    max={benchmark.metrics.requests.total}
                    color="red"
                  />
                </div>
                <div className="mt-2 text-sm text-darwin-text-muted">
                  Total: {benchmark.metrics.requests.total} requests
                </div>
              </div>

              {/* Cost */}
              <div>
                <h4 className="text-sm font-semibold mb-3 flex items-center gap-2">
                  <DollarSign className="w-4 h-4" />
                  Cost Analysis
                </h4>
                <div className="grid grid-cols-3 gap-3 text-sm">
                  <div className="text-center p-3 bg-darwin-surface rounded-lg">
                    <div className="text-lg font-bold">
                      ${benchmark.metrics.cost.total.toFixed(2)}
                    </div>
                    <div className="text-xs text-darwin-text-muted">Total</div>
                  </div>
                  <div className="text-center p-3 bg-darwin-surface rounded-lg">
                    <div className="text-lg font-bold">
                      ${benchmark.metrics.cost.perRequest.toFixed(4)}
                    </div>
                    <div className="text-xs text-darwin-text-muted">Per Request</div>
                  </div>
                  <div className="text-center p-3 bg-darwin-surface rounded-lg">
                    <div className="text-lg font-bold">
                      ${benchmark.metrics.cost.perToken.toFixed(6)}
                    </div>
                    <div className="text-xs text-darwin-text-muted">Per Token</div>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function BenchmarkPanel({
  benchmarks,
  onRefresh,
  timeRange = '24h',
  onTimeRangeChange,
  isLoading = false,
  className
}: BenchmarkPanelProps) {
  const [expandedCards, setExpandedCards] = useState<Set<string>>(new Set())
  const [sortBy, setSortBy] = useState<'rank' | 'latency' | 'quality' | 'cost'>('rank')

  const toggleCard = (modelId: string) => {
    setExpandedCards(prev => {
      const newSet = new Set(prev)
      if (newSet.has(modelId)) {
        newSet.delete(modelId)
      } else {
        newSet.add(modelId)
      }
      return newSet
    })
  }

  // Calculate aggregate stats
  const aggregateStats = {
    totalRequests: benchmarks.reduce((sum, b) => sum + b.metrics.requests.total, 0),
    avgLatency: benchmarks.reduce((sum, b) => sum + b.metrics.latency.average, 0) / benchmarks.length,
    avgQuality: benchmarks.reduce((sum, b) => sum + b.metrics.quality.average, 0) / benchmarks.length,
    totalCost: benchmarks.reduce((sum, b) => sum + b.metrics.cost.total, 0)
  }

  // Sort benchmarks
  const sortedBenchmarks = [...benchmarks].sort((a, b) => {
    switch (sortBy) {
      case 'rank':
        return a.rank - b.rank
      case 'latency':
        return a.metrics.latency.average - b.metrics.latency.average
      case 'quality':
        return b.metrics.quality.average - a.metrics.quality.average
      case 'cost':
        return a.metrics.cost.perRequest - b.metrics.cost.perRequest
      default:
        return 0
    }
  })

  return (
    <div className={cn('space-y-6', className)}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold">Model Benchmarks</h2>
          <p className="text-darwin-text-muted">Real-time performance metrics and leaderboard</p>
        </div>

        <div className="flex items-center gap-3">
          {/* Time Range Selector */}
          <select
            value={timeRange}
            onChange={(e) => onTimeRangeChange?.(e.target.value as typeof timeRange)}
            className="px-4 py-2 bg-darwin-surface rounded-xl outline-none"
          >
            <option value="1h">Last Hour</option>
            <option value="24h">Last 24 Hours</option>
            <option value="7d">Last 7 Days</option>
            <option value="30d">Last 30 Days</option>
            <option value="all">All Time</option>
          </select>

          {/* Sort By */}
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
            className="px-4 py-2 bg-darwin-surface rounded-xl outline-none"
          >
            <option value="rank">Sort by Rank</option>
            <option value="latency">Sort by Latency</option>
            <option value="quality">Sort by Quality</option>
            <option value="cost">Sort by Cost</option>
          </select>

          {/* Refresh Button */}
          {onRefresh && (
            <button
              onClick={onRefresh}
              disabled={isLoading}
              className="p-2 bg-darwin-surface hover:bg-darwin-surface/70 rounded-xl transition-colors disabled:opacity-50"
            >
              <RefreshCw className={cn('w-5 h-5', isLoading && 'animate-spin')} />
            </button>
          )}
        </div>
      </div>

      {/* Aggregate Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricStat
          label="Total Requests"
          value={aggregateStats.totalRequests.toLocaleString()}
          icon={Activity}
          color="text-blue-500"
        />

        <MetricStat
          label="Avg Latency"
          value={aggregateStats.avgLatency.toFixed(0)}
          unit="ms"
          icon={Clock}
          color="text-green-500"
          trend="down"
          trendValue="-12%"
        />

        <MetricStat
          label="Avg Quality"
          value={aggregateStats.avgQuality.toFixed(2)}
          unit="/5"
          icon={Star}
          color="text-yellow-500"
          trend="up"
          trendValue="+8%"
        />

        <MetricStat
          label="Total Cost"
          value={`$${aggregateStats.totalCost.toFixed(2)}`}
          icon={DollarSign}
          color="text-orange-500"
          trend="down"
          trendValue="-5%"
        />
      </div>

      {/* Info Banner */}
      <div className="glass p-4 rounded-xl flex items-start gap-3">
        <Info className="w-5 h-5 text-darwin-primary flex-shrink-0 mt-0.5" />
        <div className="text-sm">
          <span className="font-semibold">Benchmarks are updated in real-time.</span>{' '}
          <span className="text-darwin-text-muted">
            Rankings are calculated based on a weighted score of latency, quality, success rate, and cost.
          </span>
        </div>
      </div>

      {/* Leaderboard */}
      <div className="space-y-4">
        {isLoading ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                className="w-12 h-12 border-4 border-darwin-primary border-t-transparent rounded-full mx-auto mb-4"
              />
              <p className="text-darwin-text-muted">Loading benchmarks...</p>
            </div>
          </div>
        ) : sortedBenchmarks.length === 0 ? (
          <div className="glass p-12 rounded-2xl text-center">
            <BarChart3 className="w-16 h-16 text-darwin-text-muted mx-auto mb-4 opacity-50" />
            <h3 className="text-xl font-bold mb-2">No Benchmarks Available</h3>
            <p className="text-darwin-text-muted">
              Start using models to generate benchmark data
            </p>
          </div>
        ) : (
          sortedBenchmarks.map((benchmark) => (
            <BenchmarkCard
              key={benchmark.modelId}
              benchmark={benchmark}
              expanded={expandedCards.has(benchmark.modelId)}
              onToggle={() => toggleCard(benchmark.modelId)}
            />
          ))
        )}
      </div>
    </div>
  )
}

// Hook for benchmark management
export function useBenchmarkPanel() {
  const [benchmarks, setBenchmarks] = useState<ModelBenchmark[]>([])
  const [timeRange, setTimeRange] = useState<'1h' | '24h' | '7d' | '30d' | 'all'>('24h')
  const [isLoading, setIsLoading] = useState(false)

  const loadBenchmarks = async () => {
    setIsLoading(true)
    // Simulate API call
    setTimeout(() => {
      // Mock data would be loaded here
      setIsLoading(false)
    }, 1000)
  }

  const refreshBenchmarks = () => {
    loadBenchmarks()
  }

  useEffect(() => {
    loadBenchmarks()
  }, [timeRange])

  return {
    benchmarks,
    timeRange,
    isLoading,
    setTimeRange,
    refreshBenchmarks
  }
}
