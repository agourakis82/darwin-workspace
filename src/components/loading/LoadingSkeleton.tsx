"use client"

import React from 'react'
import { cn } from '@/lib/utils'

interface LoadingSkeletonProps {
  className?: string
  variant?: 'card' | 'text' | 'circle' | 'button' | 'chart'
  count?: number
}

export function LoadingSkeleton({ className, variant = 'card', count = 1 }: LoadingSkeletonProps) {
  const skeletons = Array.from({ length: count }, (_, i) => i)

  const getVariantClass = () => {
    switch (variant) {
      case 'card':
        return 'h-32 rounded-xl'
      case 'text':
        return 'h-4 rounded'
      case 'circle':
        return 'rounded-full aspect-square'
      case 'button':
        return 'h-10 rounded-xl'
      case 'chart':
        return 'h-64 rounded-xl'
      default:
        return 'h-32 rounded-xl'
    }
  }

  return (
    <>
      {skeletons.map((i) => (
        <div
          key={i}
          className={cn(
            'animate-pulse bg-darwin-surface/50 shimmer',
            getVariantClass(),
            className
          )}
        />
      ))}
    </>
  )
}

export function CardSkeleton({ count = 1 }: { count?: number }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="glass p-6 rounded-2xl">
          <div className="flex items-center gap-3 mb-4">
            <LoadingSkeleton variant="circle" className="w-10 h-10" />
            <div className="flex-1">
              <LoadingSkeleton variant="text" className="w-32 mb-2" />
              <LoadingSkeleton variant="text" className="w-48" />
            </div>
          </div>
          <LoadingSkeleton variant="chart" />
        </div>
      ))}
    </div>
  )
}

export function DashboardSkeleton() {
  return (
    <div className="space-y-8">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="glass p-4 rounded-xl">
            <LoadingSkeleton variant="text" className="w-24 mb-2" />
            <LoadingSkeleton variant="text" className="w-16 h-8" />
          </div>
        ))}
      </div>

      {/* Main Content */}
      <CardSkeleton count={3} />
    </div>
  )
}

export function TableSkeleton({ rows = 5 }: { rows?: number }) {
  return (
    <div className="glass p-6 rounded-2xl">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex items-center gap-4 p-4 border-b border-darwin-border last:border-b-0">
          <LoadingSkeleton variant="circle" className="w-10 h-10" />
          <div className="flex-1">
            <LoadingSkeleton variant="text" className="w-48 mb-2" />
            <LoadingSkeleton variant="text" className="w-32" />
          </div>
          <LoadingSkeleton variant="button" className="w-20" />
        </div>
      ))}
    </div>
  )
}
