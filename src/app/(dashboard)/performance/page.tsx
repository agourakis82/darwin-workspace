"use client"

import React from 'react'
import { motion } from 'framer-motion'
import { Zap, TrendingUp } from 'lucide-react'
import JAXMonitor from '@/components/features/performance/JAXMonitor'
import Profiler from '@/components/features/performance/Profiler'

/**
 * Performance Monitoring Dashboard
 *
 * Real-time performance metrics for Darwin's JAX-powered computing engine:
 * - JAX JIT compilation tracking
 * - GPU utilization monitoring
 * - Memory usage analysis
 * - Performance profiling with flamegraphs
 * - Operation bottleneck detection
 */

export default function PerformancePage() {
  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center">
                <Zap className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Performance Monitor</h1>
                <p className="text-sm text-darwin-text-muted">
                  JAX ultra-performance computing dashboard
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="px-4 py-2 bg-green-500/10 border border-green-500/30 rounded-xl">
                <div className="flex items-center gap-2 text-green-500">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                  <span className="text-sm font-semibold">System Healthy</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass p-4 rounded-xl"
          >
            <div className="text-darwin-text-muted text-sm mb-1">Avg Operations/sec</div>
            <div className="text-2xl font-bold text-green-500">18.5K</div>
            <div className="text-xs text-darwin-text-muted flex items-center gap-1 mt-1">
              <TrendingUp className="w-3 h-3" />
              +12.3% from last hour
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass p-4 rounded-xl"
          >
            <div className="text-darwin-text-muted text-sm mb-1">GPU Utilization</div>
            <div className="text-2xl font-bold text-blue-500">87.3%</div>
            <div className="text-xs text-darwin-text-muted mt-1">Optimal range</div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="glass p-4 rounded-xl"
          >
            <div className="text-darwin-text-muted text-sm mb-1">Memory Usage</div>
            <div className="text-2xl font-bold text-purple-500">54.2%</div>
            <div className="text-xs text-darwin-text-muted mt-1">12.8 GB / 24 GB</div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass p-4 rounded-xl"
          >
            <div className="text-darwin-text-muted text-sm mb-1">Avg Latency</div>
            <div className="text-2xl font-bold text-cyan-500">2.3ms</div>
            <div className="text-xs text-darwin-text-muted mt-1">Excellent performance</div>
          </motion.div>
        </div>

        {/* Main Monitors */}
        <div className="space-y-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <JAXMonitor />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Profiler />
          </motion.div>
        </div>

        {/* Performance Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="mt-8 glass p-6 rounded-2xl"
        >
          <h3 className="text-lg font-bold mb-4">Optimization Tips</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-darwin-surface p-4 rounded-xl">
              <div className="font-semibold mb-2">JIT Compilation</div>
              <p className="text-sm text-darwin-text-muted">
                Functions are automatically compiled on first run. Subsequent calls are 100x faster.
              </p>
            </div>
            <div className="bg-darwin-surface p-4 rounded-xl">
              <div className="font-semibold mb-2">Batching</div>
              <p className="text-sm text-darwin-text-muted">
                Process data in batches to maximize GPU utilization and reduce overhead.
              </p>
            </div>
            <div className="bg-darwin-surface p-4 rounded-xl">
              <div className="font-semibold mb-2">Memory Management</div>
              <p className="text-sm text-darwin-text-muted">
                Use JAX's memory profiler to identify and eliminate memory leaks.
              </p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
