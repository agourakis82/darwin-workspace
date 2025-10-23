"use client"

import React, { useState } from 'react'
import { Flame, Clock, Layers, AlertTriangle } from 'lucide-react'

interface ProfileEntry {
  function: string
  time: number
  calls: number
  percentage: number
}

export default function Profiler() {
  const [isRunning, setIsRunning] = useState(false)
  const [profileData, setProfileData] = useState<ProfileEntry[]>([])

  const runProfiler = () => {
    setIsRunning(true)
    setTimeout(() => {
      const data: ProfileEntry[] = [
        { function: 'jax.jit.compile()', time: 245.3, calls: 128, percentage: 35.2 },
        { function: 'neural_network.forward()', time: 189.7, calls: 1024, percentage: 27.3 },
        { function: 'loss.compute()', time: 98.4, calls: 512, percentage: 14.1 },
        { function: 'optimizer.step()', time: 67.2, calls: 256, percentage: 9.6 },
        { function: 'data.preprocess()', time: 54.8, calls: 2048, percentage: 7.9 },
        { function: 'metrics.calculate()', time: 40.6, calls: 128, percentage: 5.9 }
      ]
      setProfileData(data)
      setIsRunning(false)
    }, 2000)
  }

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl flex items-center justify-center">
            <Flame className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold">Performance Profiler</h3>
            <p className="text-sm text-darwin-text-muted">Call stack and bottleneck analysis</p>
          </div>
        </div>
        <button
          onClick={runProfiler}
          disabled={isRunning}
          className="px-4 py-2 rounded-xl font-semibold bg-gradient-to-r from-orange-500 to-red-500 text-white hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {isRunning ? 'Profiling...' : 'Run Profiler'}
        </button>
      </div>

      {profileData.length > 0 && (
        <div className="space-y-3">
          {profileData.map((entry, i) => (
            <div key={i} className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <code className="text-sm font-mono text-darwin-primary">{entry.function}</code>
                  {entry.percentage > 20 && (
                    <AlertTriangle className="w-4 h-4 text-yellow-500" />
                  )}
                </div>
                <span className="text-lg font-bold">{entry.percentage}%</span>
              </div>
              <div className="grid grid-cols-3 gap-4 text-sm">
                <div>
                  <span className="text-darwin-text-muted">Time:</span>
                  <span className="ml-2 font-semibold">{entry.time}ms</span>
                </div>
                <div>
                  <span className="text-darwin-text-muted">Calls:</span>
                  <span className="ml-2 font-semibold">{entry.calls}</span>
                </div>
                <div>
                  <span className="text-darwin-text-muted">Avg:</span>
                  <span className="ml-2 font-semibold">{(entry.time / entry.calls).toFixed(2)}ms</span>
                </div>
              </div>
              <div className="mt-2 w-full bg-darwin-border rounded-full h-2">
                <div
                  className="bg-gradient-to-r from-orange-500 to-red-500 h-2 rounded-full transition-all"
                  style={{ width: `${entry.percentage}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {profileData.length === 0 && !isRunning && (
        <div className="text-center py-12 text-darwin-text-muted">
          <Flame className="w-16 h-16 mx-auto mb-4 opacity-50" />
          <p>Click "Run Profiler" to analyze performance</p>
        </div>
      )}
    </div>
  )
}
