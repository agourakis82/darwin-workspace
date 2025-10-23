"use client"

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Check,
  ChevronDown,
  Zap,
  Brain,
  Sparkles,
  Globe,
  Server,
  Activity,
  AlertCircle,
  Info
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Model Selector
 *
 * Intelligent AI model selector with:
 * - Multiple providers (Ollama, Vertex AI, OpenAI, etc)
 * - Performance indicators
 * - Auto-routing option
 * - Model info tooltips
 * - Status badges
 * - Cost estimates
 */

export type AIProvider = 'ollama' | 'vertex' | 'openai' | 'anthropic'
export type ModelStatus = 'online' | 'offline' | 'loading' | 'error'

export interface AIModel {
  id: string
  name: string
  provider: AIProvider
  description: string
  status: ModelStatus
  performance: {
    speed: number // 1-5
    quality: number // 1-5
    cost: number // 1-5 (1 = cheapest)
  }
  capabilities: string[]
  contextWindow: number
  maxTokens?: number
  recommended?: boolean
  local?: boolean
}

interface ModelSelectorProps {
  models: AIModel[]
  selectedModel: string | null
  onSelectModel: (modelId: string) => void
  autoRouting?: boolean
  onToggleAutoRouting?: () => void
  className?: string
}

const PROVIDER_CONFIG = {
  ollama: {
    name: 'Ollama',
    icon: Server,
    color: 'text-blue-500',
    bg: 'bg-blue-500/10',
    description: 'Local models'
  },
  vertex: {
    name: 'Vertex AI',
    icon: Globe,
    color: 'text-green-500',
    bg: 'bg-green-500/10',
    description: 'Google Cloud'
  },
  openai: {
    name: 'OpenAI',
    icon: Sparkles,
    color: 'text-purple-500',
    bg: 'bg-purple-500/10',
    description: 'GPT models'
  },
  anthropic: {
    name: 'Anthropic',
    icon: Brain,
    color: 'text-orange-500',
    bg: 'bg-orange-500/10',
    description: 'Claude models'
  }
}

const STATUS_CONFIG = {
  online: {
    label: 'Online',
    color: 'text-darwin-success',
    bg: 'bg-darwin-success/10',
    icon: Activity
  },
  offline: {
    label: 'Offline',
    color: 'text-darwin-error',
    bg: 'bg-darwin-error/10',
    icon: AlertCircle
  },
  loading: {
    label: 'Loading',
    color: 'text-darwin-warning',
    bg: 'bg-darwin-warning/10',
    icon: Activity
  },
  error: {
    label: 'Error',
    color: 'text-darwin-error',
    bg: 'bg-darwin-error/10',
    icon: AlertCircle
  }
}

// Performance indicator component
function PerformanceBar({
  value,
  label,
  color = 'blue'
}: {
  value: number
  label: string
  color?: 'blue' | 'green' | 'yellow'
}) {
  const colorClass = {
    blue: 'from-blue-500 to-cyan-500',
    green: 'from-green-500 to-emerald-500',
    yellow: 'from-yellow-500 to-orange-500'
  }[color]

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs">
        <span className="text-darwin-text-muted">{label}</span>
        <span className="font-semibold">{value}/5</span>
      </div>
      <div className="w-full h-1.5 bg-darwin-surface rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${(value / 5) * 100}%` }}
          className={cn('h-full bg-gradient-to-r', colorClass)}
        />
      </div>
    </div>
  )
}

// Model card component
function ModelCard({
  model,
  isSelected,
  onClick
}: {
  model: AIModel
  isSelected: boolean
  onClick: () => void
}) {
  const [showDetails, setShowDetails] = useState(false)
  const provider = PROVIDER_CONFIG[model.provider]
  const ProviderIcon = provider.icon
  const statusConfig = STATUS_CONFIG[model.status]
  const StatusIcon = statusConfig.icon

  return (
    <motion.button
      onClick={onClick}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      className={cn(
        'w-full text-left p-4 rounded-xl border-2 transition-all',
        isSelected
          ? 'border-darwin-primary bg-darwin-primary/5'
          : 'border-darwin-border hover:border-darwin-border/50 bg-darwin-surface/30'
      )}
    >
      <div className="flex items-start justify-between mb-3">
        {/* Model Info */}
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-1">
            <h4 className="font-semibold">{model.name}</h4>
            {model.recommended && (
              <span className="px-2 py-0.5 bg-darwin-primary/10 text-darwin-primary text-xs font-medium rounded-full">
                Recommended
              </span>
            )}
            {model.local && (
              <span className="px-2 py-0.5 bg-blue-500/10 text-blue-500 text-xs font-medium rounded-full flex items-center gap-1">
                <Server className="w-3 h-3" />
                Local
              </span>
            )}
          </div>
          <p className="text-sm text-darwin-text-muted mb-2">
            {model.description}
          </p>
        </div>

        {/* Selected Indicator */}
        {isSelected && (
          <div className="w-6 h-6 bg-darwin-primary rounded-full flex items-center justify-center flex-shrink-0">
            <Check className="w-4 h-4 text-white" />
          </div>
        )}
      </div>

      {/* Provider & Status */}
      <div className="flex items-center gap-2 mb-3">
        <div className={cn('px-2 py-1 rounded-lg text-xs font-medium flex items-center gap-1', provider.bg, provider.color)}>
          <ProviderIcon className="w-3 h-3" />
          {provider.name}
        </div>

        <div className={cn('px-2 py-1 rounded-lg text-xs font-medium flex items-center gap-1', statusConfig.bg, statusConfig.color)}>
          <StatusIcon className="w-3 h-3" />
          {statusConfig.label}
        </div>

        <button
          onClick={(e) => {
            e.stopPropagation()
            setShowDetails(!showDetails)
          }}
          className="ml-auto text-darwin-text-muted hover:text-darwin-text"
        >
          <Info className="w-4 h-4" />
        </button>
      </div>

      {/* Performance Indicators */}
      {showDetails && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
          className="space-y-2 pt-3 border-t border-darwin-border"
        >
          <PerformanceBar value={model.performance.speed} label="Speed" color="blue" />
          <PerformanceBar value={model.performance.quality} label="Quality" color="green" />
          <PerformanceBar value={model.performance.cost} label="Cost" color="yellow" />

          <div className="pt-2 space-y-1 text-xs text-darwin-text-muted">
            <div className="flex justify-between">
              <span>Context Window:</span>
              <span className="font-semibold">{model.contextWindow.toLocaleString()} tokens</span>
            </div>
            {model.maxTokens && (
              <div className="flex justify-between">
                <span>Max Output:</span>
                <span className="font-semibold">{model.maxTokens.toLocaleString()} tokens</span>
              </div>
            )}
          </div>

          {model.capabilities.length > 0 && (
            <div className="pt-2">
              <div className="text-xs text-darwin-text-muted mb-2">Capabilities:</div>
              <div className="flex flex-wrap gap-1">
                {model.capabilities.map((cap, i) => (
                  <span
                    key={i}
                    className="px-2 py-0.5 bg-darwin-surface rounded text-xs"
                  >
                    {cap}
                  </span>
                ))}
              </div>
            </div>
          )}
        </motion.div>
      )}
    </motion.button>
  )
}

export default function ModelSelector({
  models,
  selectedModel,
  onSelectModel,
  autoRouting = false,
  onToggleAutoRouting,
  className
}: ModelSelectorProps) {
  const [isOpen, setIsOpen] = useState(false)

  const selectedModelData = models.find(m => m.id === selectedModel)

  // Group models by provider
  const groupedModels = models.reduce((acc, model) => {
    if (!acc[model.provider]) {
      acc[model.provider] = []
    }
    acc[model.provider].push(model)
    return acc
  }, {} as Record<AIProvider, AIModel[]>)

  return (
    <div className={cn('relative', className)}>
      {/* Trigger Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full glass p-4 rounded-xl border border-darwin-border hover:border-darwin-primary/50 transition-colors flex items-center justify-between"
      >
        <div className="flex items-center gap-3">
          {selectedModelData ? (
            <>
              <div className={cn(
                'w-10 h-10 rounded-lg flex items-center justify-center',
                PROVIDER_CONFIG[selectedModelData.provider].bg
              )}>
                {React.createElement(
                  PROVIDER_CONFIG[selectedModelData.provider].icon,
                  {
                    className: cn('w-5 h-5', PROVIDER_CONFIG[selectedModelData.provider].color)
                  }
                )}
              </div>
              <div className="text-left">
                <div className="font-semibold flex items-center gap-2">
                  {selectedModelData.name}
                  {autoRouting && (
                    <span className="px-2 py-0.5 bg-darwin-primary/10 text-darwin-primary text-xs font-medium rounded-full flex items-center gap-1">
                      <Zap className="w-3 h-3" />
                      Auto
                    </span>
                  )}
                </div>
                <div className="text-sm text-darwin-text-muted">
                  {PROVIDER_CONFIG[selectedModelData.provider].name}
                </div>
              </div>
            </>
          ) : (
            <>
              <div className="w-10 h-10 bg-darwin-surface rounded-lg flex items-center justify-center">
                <Brain className="w-5 h-5 text-darwin-text-muted" />
              </div>
              <div className="text-left">
                <div className="font-semibold">Select AI Model</div>
                <div className="text-sm text-darwin-text-muted">
                  Choose from {models.length} available models
                </div>
              </div>
            </>
          )}
        </div>

        <ChevronDown className={cn(
          'w-5 h-5 transition-transform',
          isOpen && 'transform rotate-180'
        )} />
      </button>

      {/* Dropdown */}
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Backdrop */}
            <div
              className="fixed inset-0 z-40"
              onClick={() => setIsOpen(false)}
            />

            {/* Dropdown Panel */}
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="absolute top-full mt-2 left-0 right-0 z-50 glass rounded-2xl border border-darwin-border shadow-2xl max-h-[600px] overflow-hidden flex flex-col"
            >
              {/* Header */}
              <div className="p-4 border-b border-darwin-border">
                <h3 className="font-bold text-lg mb-2">Select AI Model</h3>

                {/* Auto-routing Toggle */}
                {onToggleAutoRouting && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      onToggleAutoRouting()
                    }}
                    className={cn(
                      'w-full p-3 rounded-xl flex items-center justify-between transition-colors',
                      autoRouting
                        ? 'bg-darwin-primary/10 border-2 border-darwin-primary'
                        : 'bg-darwin-surface border-2 border-transparent hover:border-darwin-border'
                    )}
                  >
                    <div className="flex items-center gap-3">
                      <Zap className={cn(
                        'w-5 h-5',
                        autoRouting ? 'text-darwin-primary' : 'text-darwin-text-muted'
                      )} />
                      <div className="text-left">
                        <div className="font-semibold text-sm">Auto-Routing</div>
                        <div className="text-xs text-darwin-text-muted">
                          Automatically select best model for each request
                        </div>
                      </div>
                    </div>

                    <div className={cn(
                      'w-12 h-6 rounded-full transition-colors',
                      autoRouting ? 'bg-darwin-primary' : 'bg-darwin-surface'
                    )}>
                      <motion.div
                        animate={{ x: autoRouting ? 24 : 0 }}
                        className="w-6 h-6 bg-white rounded-full shadow-lg"
                      />
                    </div>
                  </button>
                )}
              </div>

              {/* Models List */}
              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {Object.entries(groupedModels).map(([provider, providerModels]) => (
                  <div key={provider}>
                    <div className="text-sm font-semibold text-darwin-text-muted mb-2">
                      {PROVIDER_CONFIG[provider as AIProvider].name}
                    </div>
                    <div className="space-y-2">
                      {providerModels.map(model => (
                        <ModelCard
                          key={model.id}
                          model={model}
                          isSelected={model.id === selectedModel}
                          onClick={() => {
                            onSelectModel(model.id)
                            setIsOpen(false)
                          }}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Footer */}
              <div className="p-4 border-t border-darwin-border bg-darwin-surface/50">
                <div className="text-xs text-darwin-text-muted text-center">
                  {models.filter(m => m.status === 'online').length} / {models.length} models online
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  )
}

// Hook for managing model selection
export function useModelSelector(initialModels: AIModel[]) {
  const [models, setModels] = useState(initialModels)
  const [selectedModel, setSelectedModel] = useState<string | null>(
    initialModels.find(m => m.recommended)?.id || initialModels[0]?.id || null
  )
  const [autoRouting, setAutoRouting] = useState(false)

  const toggleAutoRouting = () => setAutoRouting(prev => !prev)

  const selectModel = (modelId: string) => {
    setSelectedModel(modelId)
  }

  const updateModelStatus = (modelId: string, status: ModelStatus) => {
    setModels(prev =>
      prev.map(m => m.id === modelId ? { ...m, status } : m)
    )
  }

  return {
    models,
    selectedModel,
    autoRouting,
    selectModel,
    toggleAutoRouting,
    updateModelStatus
  }
}
