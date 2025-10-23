"use client"

import React from 'react'
import { CardSkeleton, TableSkeleton } from '@/components/loading/LoadingSkeleton'

export default function AdminLoading() {
  return (
    <div className="min-h-screen bg-darwin-bg">
      <div className="glass border-b border-darwin-border">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="h-16 animate-pulse bg-darwin-surface/50 rounded-xl shimmer" />
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="glass p-4 rounded-xl animate-pulse shimmer h-24" />
          ))}
        </div>
        <TableSkeleton rows={4} />
        <div className="mt-8">
          <CardSkeleton count={2} />
        </div>
      </div>
    </div>
  )
}
