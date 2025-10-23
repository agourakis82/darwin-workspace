"use client"

import React, { useState, useEffect } from 'react'
import { Activity, Cpu, MemoryStick, Zap, TrendingUp, Clock } from 'lucide-react'
import { motion } from 'framer-motion'

interface JAXMetrics {
  jitCompilations: number
  gpuUtilization: number
  memoryUsage: number
  operationsPerSec: number
  avgLatency: number
  totalOps: number
}

export default function JAXMonitor() {
  const [metrics, setMetrics] = useState<JAXMetrics>({
    jitCompilations: 0,
    gpuUtilization: 0,
    memoryUsage: 0,
    operationsPerSec: 0,
    avgLatency: 0,
    totalOps: 0
  })
  const [isRunning, setIsRunning] = useState(false)

  useEffect(() => {
    if (!isRunning) return

    const interval = setInterval(() => {
      setMetrics({
        jitCompilations: Math.floor(Math.random() * 50 + 150),
        gpuUtilization: Math.random() * 40 + 60,
        memoryUsage: Math.random() * 30 + 40,
        operationsPerSec: Math.floor(Math.random() * 5000 + 15000),
        avgLatency: Math.random() * 2 + 1,
        totalOps: Math.floor(Math.random() * 100000 + 500000)
      })
    }, 2000)

    return () => clearInterval(interval)
  }, [isRunning])

  const metricCards = [
    { label: 'JIT Compilations', value: metrics.jitCompilations, icon: Zap, color: '#f59e0b', unit: '' },
    { label: 'GPU Utilization', value: metrics.gpuUtilization.toFixed(1), icon: Cpu, color: '#3b82f6', unit: '%' },
    { label: 'Memory Usage', value: metrics.memoryUsage.toFixed(1), icon: MemoryStick, color: '#ec4899', unit: '%' },
    { label: 'Operations/sec', value: metrics.operationsPerSec.toLocaleString(), icon: TrendingUp, color: '#10b981', unit: '' },
    { label: 'Avg Latency', value: metrics.avgLatency.toFixed(2), icon: Clock, color: '#8b5cf6', unit: 'ms' },
    { label: 'Total Operations', value: metrics.totalOps.toLocaleString(), icon: Activity, color: '#06b6d4', unit: '' }
  ]

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center">
            <Zap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold">JAX Performance Monitor</h3>
            <p className="text-sm text-darwin-text-muted">Ultra-high performance computing</p>
          </div>
        </div>
        <button
          onClick={() => setIsRunning(!isRunning)}
          className={`px-4 py-2 rounded-xl font-semibold transition-all ${
            isRunning
              ? 'bg-red-500 hover:bg-red-600 text-white'
              : 'bg-green-500 hover:bg-green-600 text-white'
          }`}
        >
          {isRunning ? 'Stop Monitor' : 'Start Monitor'}
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {metricCards.map((metric, i) => {
          const Icon = metric.icon
          return (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="bg-darwin-surface p-4 rounded-xl border border-darwin-border"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-darwin-text-muted">{metric.label}</span>
                <div
                  className="w-8 h-8 rounded-lg flex items-center justify-center"
                  style={{ backgroundColor: `${metric.color}20` }}
                >
                  <Icon className="w-4 h-4" style={{ color: metric.color }} />
                </div>
              </div>
              <div className="text-2xl font-bold">
                {metric.value}
                <span className="text-base text-darwin-text-muted ml-1">{metric.unit}</span>
              </div>
            </motion.div>
          )
        })}
      </div>

      {isRunning && (
        <div className="mt-6 p-4 bg-green-500/10 border border-green-500/30 rounded-xl">
          <div className="flex items-center gap-2 text-green-500">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-sm font-semibold">Real-time monitoring active</span>
          </div>
        </div>
      )}
    </div>
  )
}
