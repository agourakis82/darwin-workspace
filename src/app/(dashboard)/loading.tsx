"use client"

import React from 'react'
import { DashboardSkeleton } from '@/components/loading/LoadingSkeleton'

export default function DashboardLoading() {
  return (
    <div className="min-h-screen bg-darwin-bg">
      <div className="glass border-b border-darwin-border">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="h-16 animate-pulse bg-darwin-surface/50 rounded-xl shimmer" />
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-8">
        <DashboardSkeleton />
      </div>
    </div>
  )
}
