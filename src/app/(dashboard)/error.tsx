"use client"

import React, { useEffect } from 'react'
import { AlertTriangle, RefreshCw, Home } from 'lucide-react'
import { motion } from 'framer-motion'

export default function DashboardError({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  useEffect(() => {
    console.error('Dashboard error:', error)
  }, [error])

  return (
    <div className="min-h-screen bg-darwin-bg flex items-center justify-center p-6">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="glass p-8 rounded-2xl max-w-md w-full text-center"
      >
        <div className="w-16 h-16 bg-red-500/10 rounded-full flex items-center justify-center mx-auto mb-6">
          <AlertTriangle className="w-8 h-8 text-red-500" />
        </div>

        <h1 className="text-3xl font-bold mb-2">Dashboard Error</h1>
        <p className="text-darwin-text-muted mb-6">
          {error.message || 'An unexpected error occurred in the dashboard'}
        </p>

        {error.digest && (
          <div className="mb-6 p-3 bg-darwin-surface rounded-lg">
            <p className="text-xs text-darwin-text-muted">Error ID: {error.digest}</p>
          </div>
        )}

        <div className="flex flex-col sm:flex-row gap-3">
          <button
            onClick={reset}
            className="flex-1 px-4 py-3 rounded-xl bg-darwin-surface hover:bg-darwin-surface/70 transition-colors font-semibold flex items-center justify-center gap-2"
          >
            <RefreshCw className="w-4 h-4" />
            Try Again
          </button>
          <button
            onClick={() => window.location.href = '/'}
            className="flex-1 px-4 py-3 rounded-xl bg-gradient-to-r from-darwin-primary to-darwin-accent text-white hover:opacity-90 transition-opacity font-semibold flex items-center justify-center gap-2"
          >
            <Home className="w-4 h-4" />
            Go Home
          </button>
        </div>
      </motion.div>
    </div>
  )
}
