"use client"

import React from 'react'
import { motion } from 'framer-motion'
import { LucideIcon, TrendingUp, TrendingDown } from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Metrics Card
 *
 * Real-time metric card with:
 * - Animated values
 * - Trend indicators
 * - Color-coded status
 * - Glass morphism design
 * - Sparkline mini-charts (optional)
 */

export interface MetricsCardProps {
  title: string
  value: number | string
  unit?: string
  icon?: LucideIcon
  trend?: {
    value: number
    direction: 'up' | 'down' | 'neutral'
    period?: string
  }
  status?: 'success' | 'warning' | 'error' | 'info' | 'neutral'
  description?: string
  loading?: boolean
  className?: string
  onClick?: () => void
}

const STATUS_COLORS = {
  success: {
    bg: 'bg-darwin-success/10',
    text: 'text-darwin-success',
    border: 'border-darwin-success/30',
    gradient: 'from-darwin-success to-green-400'
  },
  warning: {
    bg: 'bg-darwin-warning/10',
    text: 'text-darwin-warning',
    border: 'border-darwin-warning/30',
    gradient: 'from-darwin-warning to-yellow-400'
  },
  error: {
    bg: 'bg-darwin-error/10',
    text: 'text-darwin-error',
    border: 'border-darwin-error/30',
    gradient: 'from-darwin-error to-red-400'
  },
  info: {
    bg: 'bg-darwin-info/10',
    text: 'text-darwin-info',
    border: 'border-darwin-info/30',
    gradient: 'from-darwin-info to-blue-400'
  },
  neutral: {
    bg: 'bg-darwin-surface/50',
    text: 'text-darwin-text',
    border: 'border-darwin-border',
    gradient: 'from-darwin-primary to-darwin-accent'
  }
}

export default function MetricsCard({
  title,
  value,
  unit,
  icon: Icon,
  trend,
  status = 'neutral',
  description,
  loading = false,
  className,
  onClick
}: MetricsCardProps) {
  const colors = STATUS_COLORS[status]
  const isClickable = !!onClick

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={isClickable ? { scale: 1.02 } : {}}
      onClick={onClick}
      className={cn(
        'glass p-6 rounded-2xl border',
        colors.border,
        isClickable && 'cursor-pointer hover:shadow-lg transition-shadow',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <div className="text-sm font-medium text-darwin-text-muted mb-1">
            {title}
          </div>

          {loading ? (
            <div className="h-9 w-24 bg-darwin-surface animate-pulse rounded" />
          ) : (
            <div className="flex items-baseline gap-2">
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                className="text-3xl font-bold"
              >
                {value}
              </motion.div>
              {unit && (
                <span className="text-lg text-darwin-text-muted">
                  {unit}
                </span>
              )}
            </div>
          )}
        </div>

        {/* Icon */}
        {Icon && (
          <div className={cn(
            'w-12 h-12 rounded-xl flex items-center justify-center',
            colors.bg
          )}>
            <Icon className={cn('w-6 h-6', colors.text)} />
          </div>
        )}
      </div>

      {/* Trend & Description */}
      <div className="space-y-2">
        {trend && !loading && (
          <div className="flex items-center gap-2 text-sm">
            {trend.direction === 'up' && (
              <TrendingUp className="w-4 h-4 text-darwin-success" />
            )}
            {trend.direction === 'down' && (
              <TrendingDown className="w-4 h-4 text-darwin-error" />
            )}
            <span className={cn(
              'font-medium',
              trend.direction === 'up' ? 'text-darwin-success' :
              trend.direction === 'down' ? 'text-darwin-error' :
              'text-darwin-text-muted'
            )}>
              {trend.value > 0 ? '+' : ''}{trend.value}%
            </span>
            {trend.period && (
              <span className="text-darwin-text-muted">
                {trend.period}
              </span>
            )}
          </div>
        )}

        {description && (
          <p className="text-sm text-darwin-text-muted">
            {description}
          </p>
        )}
      </div>

      {/* Bottom gradient line */}
      <div className="mt-4 -mx-6 -mb-6 h-2 rounded-b-2xl overflow-hidden">
        <div className={cn(
          'h-full bg-gradient-to-r opacity-30',
          colors.gradient
        )} />
      </div>
    </motion.div>
  )
}

// Skeleton version for loading states
export function MetricsCardSkeleton({ className }: { className?: string }) {
  return (
    <div className={cn('glass p-6 rounded-2xl border border-darwin-border', className)}>
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <div className="h-4 w-24 bg-darwin-surface animate-pulse rounded mb-2" />
          <div className="h-9 w-32 bg-darwin-surface animate-pulse rounded" />
        </div>
        <div className="w-12 h-12 bg-darwin-surface animate-pulse rounded-xl" />
      </div>
      <div className="space-y-2">
        <div className="h-4 w-20 bg-darwin-surface animate-pulse rounded" />
        <div className="h-4 w-full bg-darwin-surface animate-pulse rounded" />
      </div>
    </div>
  )
}
