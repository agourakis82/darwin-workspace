"use client"

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import {
  BarChart3,
  Zap,
  Trophy,
  Settings,
  Download,
  RefreshCw,
  GitCompare
} from 'lucide-react'
import ComparisonView, {
  ComparisonModel,
  ComparisonResponse
} from '@/components/features/multi-ai/ComparisonView'
import BenchmarkPanel, {
  ModelBenchmark,
  useBenchmarkPanel
} from '@/components/features/multi-ai/BenchmarkPanel'
import { cn } from '@/lib/utils'

/**
 * Darwin Benchmarks & Comparison Hub
 *
 * Complete benchmarking and comparison interface:
 * - Side-by-side model comparison
 * - Real-time performance benchmarks
 * - Leaderboard rankings
 * - Historical trends
 */

// Demo models for comparison
const DEMO_MODELS: ComparisonModel[] = [
  {
    id: 'llama3.2',
    name: 'Llama 3.2 70B',
    provider: 'Ollama',
    color: '#3b82f6',
    icon: Zap
  },
  {
    id: 'qwen2.5',
    name: 'Qwen 2.5 72B',
    provider: 'Ollama',
    color: '#10b981',
    icon: Zap
  },
  {
    id: 'gemini-flash',
    name: 'Gemini 2.5 Flash',
    provider: 'Vertex AI',
    color: '#8b5cf6',
    icon: Zap
  },
  {
    id: 'gemini-pro',
    name: 'Gemini Pro',
    provider: 'Vertex AI',
    color: '#f59e0b',
    icon: Zap
  }
]

// Demo benchmark data
const DEMO_BENCHMARKS: ModelBenchmark[] = [
  {
    modelId: 'gemini-flash',
    modelName: 'Gemini 2.5 Flash',
    provider: 'Vertex AI',
    rank: 1,
    trend: 'up',
    color: '#8b5cf6',
    metrics: {
      latency: {
        average: 287,
        p50: 245,
        p95: 520,
        p99: 680,
        min: 180,
        max: 850
      },
      tokens: {
        total: 156780,
        average: 523,
        inputAvg: 180,
        outputAvg: 343
      },
      requests: {
        total: 300,
        successful: 297,
        failed: 3,
        successRate: 99.0
      },
      cost: {
        total: 4.52,
        perRequest: 0.0151,
        perToken: 0.0000288
      },
      quality: {
        average: 4.6,
        ratings: [4, 5, 5, 4, 5]
      }
    }
  },
  {
    modelId: 'llama3.2',
    modelName: 'Llama 3.2 70B',
    provider: 'Ollama',
    rank: 2,
    trend: 'stable',
    color: '#3b82f6',
    metrics: {
      latency: {
        average: 456,
        p50: 420,
        p95: 780,
        p99: 950,
        min: 320,
        max: 1200
      },
      tokens: {
        total: 142350,
        average: 489,
        inputAvg: 165,
        outputAvg: 324
      },
      requests: {
        total: 291,
        successful: 287,
        failed: 4,
        successRate: 98.6
      },
      cost: {
        total: 0.00,
        perRequest: 0.0000,
        perToken: 0.0000000
      },
      quality: {
        average: 4.5,
        ratings: [4, 5, 4, 5, 5]
      }
    }
  },
  {
    modelId: 'qwen2.5',
    modelName: 'Qwen 2.5 72B',
    provider: 'Ollama',
    rank: 3,
    trend: 'up',
    color: '#10b981',
    metrics: {
      latency: {
        average: 523,
        p50: 480,
        p95: 890,
        p99: 1100,
        min: 380,
        max: 1350
      },
      tokens: {
        total: 168920,
        average: 612,
        inputAvg: 190,
        outputAvg: 422
      },
      requests: {
        total: 276,
        successful: 271,
        failed: 5,
        successRate: 98.2
      },
      cost: {
        total: 0.00,
        perRequest: 0.0000,
        perToken: 0.0000000
      },
      quality: {
        average: 4.4,
        ratings: [4, 5, 4, 4, 5]
      }
    }
  },
  {
    modelId: 'gemini-pro',
    modelName: 'Gemini Pro',
    provider: 'Vertex AI',
    rank: 4,
    trend: 'down',
    color: '#f59e0b',
    metrics: {
      latency: {
        average: 678,
        p50: 620,
        p95: 1100,
        p99: 1350,
        min: 450,
        max: 1680
      },
      tokens: {
        total: 189450,
        average: 695,
        inputAvg: 210,
        outputAvg: 485
      },
      requests: {
        total: 272,
        successful: 265,
        failed: 7,
        successRate: 97.4
      },
      cost: {
        total: 8.94,
        perRequest: 0.0329,
        perToken: 0.0000472
      },
      quality: {
        average: 4.7,
        ratings: [5, 5, 4, 5, 5]
      }
    }
  }
]

export default function BenchmarksPage() {
  const [activeTab, setActiveTab] = useState<'comparison' | 'benchmarks'>('comparison')
  const benchmarkPanel = useBenchmarkPanel()

  // Handle comparison
  const handleCompare = async (
    prompt: string,
    modelIds: string[]
  ): Promise<ComparisonResponse[]> => {
    // Simulate API calls to multiple models
    return new Promise((resolve) => {
      setTimeout(() => {
        const responses: ComparisonResponse[] = modelIds.map((modelId) => {
          const model = DEMO_MODELS.find(m => m.id === modelId)
          const latency = 300 + Math.random() * 700
          const tokens = 100 + Math.floor(Math.random() * 400)

          return {
            modelId,
            content: `Demo response from ${model?.name}:\n\n"${prompt}"\n\nThis is a simulated response demonstrating the comparison feature. In production, this would be the actual AI model response with full content, reasoning, and analysis. The response quality, length, and style would vary significantly between models, allowing for meaningful comparison of their capabilities.`,
            timestamp: new Date(),
            metrics: {
              latency: Math.round(latency),
              tokens,
              cost: tokens * 0.00003,
              quality: 4 + Math.random()
            }
          }
        })

        resolve(responses)
      }, 2000)
    })
  }

  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Title */}
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
                <BarChart3 className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Benchmarks & Comparison</h1>
                <p className="text-sm text-darwin-text-muted">
                  Compare models and view performance metrics
                </p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              <button className="flex items-center gap-2 px-4 py-2 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors">
                <Download className="w-4 h-4" />
                <span className="text-sm">Export</span>
              </button>

              <button className="w-10 h-10 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors flex items-center justify-center">
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Tabs */}
        <div className="flex items-center gap-2 mb-8">
          <button
            onClick={() => setActiveTab('comparison')}
            className={cn(
              'px-6 py-3 rounded-xl font-semibold transition-all flex items-center gap-2',
              activeTab === 'comparison'
                ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white shadow-lg'
                : 'hover:bg-darwin-surface'
            )}
          >
            <GitCompare className="w-5 h-5" />
            Model Comparison
          </button>

          <button
            onClick={() => setActiveTab('benchmarks')}
            className={cn(
              'px-6 py-3 rounded-xl font-semibold transition-all flex items-center gap-2',
              activeTab === 'benchmarks'
                ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white shadow-lg'
                : 'hover:bg-darwin-surface'
            )}
          >
            <Trophy className="w-5 h-5" />
            Benchmarks & Leaderboard
          </button>
        </div>

        {/* Tab Content */}
        {activeTab === 'comparison' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            key="comparison"
          >
            <ComparisonView
              models={DEMO_MODELS}
              onCompare={handleCompare}
              maxModels={4}
            />
          </motion.div>
        )}

        {activeTab === 'benchmarks' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            key="benchmarks"
          >
            <BenchmarkPanel
              benchmarks={DEMO_BENCHMARKS}
              timeRange={benchmarkPanel.timeRange}
              onTimeRangeChange={benchmarkPanel.setTimeRange}
              onRefresh={benchmarkPanel.refreshBenchmarks}
              isLoading={benchmarkPanel.isLoading}
            />
          </motion.div>
        )}
      </div>

      {/* Info Footer */}
      <div className="max-w-7xl mx-auto px-6 pb-8">
        <div className="glass p-6 rounded-2xl">
          <h3 className="font-bold mb-2">About Benchmarks</h3>
          <p className="text-sm text-darwin-text-muted leading-relaxed">
            Our benchmarking system evaluates models across multiple dimensions including latency,
            token efficiency, quality, cost, and success rate. Rankings are calculated using a weighted
            scoring algorithm that prioritizes user-specified criteria. All metrics are updated in real-time
            based on actual usage patterns.
          </p>

          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <span className="font-semibold">Latency:</span>{' '}
              <span className="text-darwin-text-muted">
                Measured from request to first token (P50, P95, P99)
              </span>
            </div>
            <div>
              <span className="font-semibold">Quality:</span>{' '}
              <span className="text-darwin-text-muted">
                User ratings and automated scoring (1-5 scale)
              </span>
            </div>
            <div>
              <span className="font-semibold">Success Rate:</span>{' '}
              <span className="text-darwin-text-muted">
                Percentage of requests completed without errors
              </span>
            </div>
            <div>
              <span className="font-semibold">Cost:</span>{' '}
              <span className="text-darwin-text-muted">
                Per-request and per-token pricing (USD)
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
