"use client"

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Play,
  Pause,
  RotateCw,
  Settings,
  ChevronDown,
  ChevronUp,
  Download,
  Upload,
  Copy,
  Check,
  AlertCircle,
  CheckCircle,
  Loader,
  X
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Plugin Card - Base Component
 *
 * Reusable plugin card template with:
 * - Status indicators (idle/running/success/error)
 * - Input/output areas
 * - Control buttons (run/pause/reset)
 * - Settings panel
 * - Results display
 * - Export functionality
 */

export type PluginStatus = 'idle' | 'running' | 'success' | 'error'

export interface PluginCardProps {
  title: string
  description: string
  icon: React.ReactNode
  color: string
  status?: PluginStatus
  onRun?: () => void
  onPause?: () => void
  onReset?: () => void
  onExport?: () => void
  children: React.ReactNode
  settings?: React.ReactNode
  isLoading?: boolean
  error?: string | null
  className?: string
}

const STATUS_CONFIG = {
  idle: {
    label: 'Ready',
    color: 'text-gray-500',
    bg: 'bg-gray-500/10',
    icon: AlertCircle
  },
  running: {
    label: 'Running',
    color: 'text-blue-500',
    bg: 'bg-blue-500/10',
    icon: Loader
  },
  success: {
    label: 'Success',
    color: 'text-green-500',
    bg: 'bg-green-500/10',
    icon: CheckCircle
  },
  error: {
    label: 'Error',
    color: 'text-red-500',
    bg: 'bg-red-500/10',
    icon: AlertCircle
  }
}

export default function PluginCard({
  title,
  description,
  icon,
  color,
  status = 'idle',
  onRun,
  onPause,
  onReset,
  onExport,
  children,
  settings,
  isLoading = false,
  error = null,
  className
}: PluginCardProps) {
  const [showSettings, setShowSettings] = useState(false)
  const [copied, setCopied] = useState(false)

  const statusConfig = STATUS_CONFIG[status]
  const StatusIcon = statusConfig.icon

  const handleCopy = () => {
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className={cn('glass rounded-2xl border-2 border-darwin-border overflow-hidden', className)}>
      {/* Header */}
      <div className="p-6 border-b border-darwin-border">
        <div className="flex items-start justify-between mb-4">
          {/* Title & Icon */}
          <div className="flex items-center gap-4">
            <div
              className="w-14 h-14 rounded-xl flex items-center justify-center"
              style={{ backgroundColor: `${color}20` }}
            >
              <div style={{ color }}>{icon}</div>
            </div>

            <div>
              <h3 className="text-xl font-bold">{title}</h3>
              <p className="text-sm text-darwin-text-muted">{description}</p>
            </div>
          </div>

          {/* Status Badge */}
          <div className={cn('flex items-center gap-2 px-3 py-1.5 rounded-lg', statusConfig.bg)}>
            <StatusIcon
              className={cn('w-4 h-4', statusConfig.color, status === 'running' && 'animate-spin')}
            />
            <span className={cn('text-sm font-semibold', statusConfig.color)}>
              {statusConfig.label}
            </span>
          </div>
        </div>

        {/* Controls */}
        <div className="flex items-center gap-2">
          {/* Run Button */}
          {onRun && status !== 'running' && (
            <button
              onClick={onRun}
              disabled={isLoading}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-darwin-primary to-darwin-accent text-white rounded-xl hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Play className="w-4 h-4" />
              Run
            </button>
          )}

          {/* Pause Button */}
          {onPause && status === 'running' && (
            <button
              onClick={onPause}
              className="flex items-center gap-2 px-4 py-2 bg-darwin-warning/10 text-darwin-warning rounded-xl hover:bg-darwin-warning/20 transition-colors"
            >
              <Pause className="w-4 h-4" />
              Pause
            </button>
          )}

          {/* Reset Button */}
          {onReset && (
            <button
              onClick={onReset}
              disabled={status === 'running'}
              className="flex items-center gap-2 px-4 py-2 bg-darwin-surface hover:bg-darwin-surface/70 rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <RotateCw className="w-4 h-4" />
              Reset
            </button>
          )}

          {/* Export Button */}
          {onExport && status === 'success' && (
            <button
              onClick={onExport}
              className="flex items-center gap-2 px-4 py-2 bg-darwin-surface hover:bg-darwin-surface/70 rounded-xl transition-colors ml-auto"
            >
              <Download className="w-4 h-4" />
              Export
            </button>
          )}

          {/* Settings Toggle */}
          {settings && (
            <button
              onClick={() => setShowSettings(!showSettings)}
              className={cn(
                'p-2 rounded-xl transition-colors ml-auto',
                showSettings ? 'bg-darwin-primary text-white' : 'hover:bg-darwin-surface'
              )}
            >
              <Settings className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {/* Settings Panel */}
      <AnimatePresence>
        {showSettings && settings && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-b border-darwin-border overflow-hidden"
          >
            <div className="p-6 bg-darwin-surface/30">{settings}</div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error Display */}
      {error && (
        <div className="p-4 bg-darwin-error/10 border-b border-darwin-error/30 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-darwin-error flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <div className="font-semibold text-darwin-error">Error</div>
            <div className="text-sm text-darwin-error/80">{error}</div>
          </div>
          <button className="p-1 hover:bg-darwin-error/20 rounded transition-colors">
            <X className="w-4 h-4 text-darwin-error" />
          </button>
        </div>
      )}

      {/* Main Content */}
      <div className="p-6">{children}</div>
    </div>
  )
}

// Input Section Component
export function PluginInput({
  label,
  children,
  className
}: {
  label: string
  children: React.ReactNode
  className?: string
}) {
  return (
    <div className={cn('space-y-3', className)}>
      <h4 className="text-sm font-semibold text-darwin-text-muted uppercase tracking-wide">
        {label}
      </h4>
      {children}
    </div>
  )
}

// Output Section Component
export function PluginOutput({
  label,
  children,
  onCopy,
  className
}: {
  label: string
  children: React.ReactNode
  onCopy?: () => void
  className?: string
}) {
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    onCopy?.()
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className={cn('space-y-3', className)}>
      <div className="flex items-center justify-between">
        <h4 className="text-sm font-semibold text-darwin-text-muted uppercase tracking-wide">
          {label}
        </h4>
        {onCopy && (
          <button
            onClick={handleCopy}
            className="p-1 hover:bg-darwin-surface rounded transition-colors"
          >
            {copied ? (
              <Check className="w-4 h-4 text-green-500" />
            ) : (
              <Copy className="w-4 h-4" />
            )}
          </button>
        )}
      </div>
      {children}
    </div>
  )
}

// Results Display Component
export function PluginResults({
  results,
  isLoading = false,
  className
}: {
  results: Array<{ label: string; value: string | number; unit?: string }>
  isLoading?: boolean
  className?: string
}) {
  return (
    <div className={cn('grid grid-cols-2 md:grid-cols-3 gap-4', className)}>
      {results.map((result, i) => (
        <div key={i} className="glass p-4 rounded-xl">
          <div className="text-sm text-darwin-text-muted mb-1">{result.label}</div>
          {isLoading ? (
            <div className="h-8 bg-darwin-surface animate-pulse rounded" />
          ) : (
            <div className="text-2xl font-bold">
              {result.value}
              {result.unit && (
                <span className="text-sm text-darwin-text-muted ml-1">{result.unit}</span>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

// Settings Field Component
export function PluginSetting({
  label,
  description,
  children,
  className
}: {
  label: string
  description?: string
  children: React.ReactNode
  className?: string
}) {
  return (
    <div className={cn('space-y-2', className)}>
      <div>
        <label className="text-sm font-semibold">{label}</label>
        {description && (
          <p className="text-xs text-darwin-text-muted">{description}</p>
        )}
      </div>
      {children}
    </div>
  )
}
