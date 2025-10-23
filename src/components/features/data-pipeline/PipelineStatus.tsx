"use client"

import React, { useState } from 'react'
import { GitBranch, CheckCircle2, Loader2, XCircle, Play, RotateCcw } from 'lucide-react'

interface PipelineStage {
  name: string
  status: 'pending' | 'running' | 'complete' | 'error'
  progress: number
  duration?: string
}

export default function PipelineStatus() {
  const [isRunning, setIsRunning] = useState(false)
  const [stages, setStages] = useState<PipelineStage[]>([
    { name: 'Data Ingestion', status: 'pending', progress: 0 },
    { name: 'Preprocessing', status: 'pending', progress: 0 },
    { name: 'Feature Extraction', status: 'pending', progress: 0 },
    { name: 'Model Training', status: 'pending', progress: 0 },
    { name: 'Validation', status: 'pending', progress: 0 },
    { name: 'Export Results', status: 'pending', progress: 0 }
  ])

  const runPipeline = () => {
    setIsRunning(true)
    let currentStage = 0

    const interval = setInterval(() => {
      setStages(prev => {
        const newStages = [...prev]

        if (currentStage < newStages.length) {
          newStages[currentStage].status = 'running'
          newStages[currentStage].progress = Math.min(100, newStages[currentStage].progress + 20)

          if (newStages[currentStage].progress >= 100) {
            newStages[currentStage].status = 'complete'
            newStages[currentStage].duration = `${(Math.random() * 5 + 2).toFixed(1)}s`
            currentStage++
          }
        } else {
          clearInterval(interval)
          setIsRunning(false)
        }

        return newStages
      })
    }, 500)
  }

  const resetPipeline = () => {
    setStages(prev => prev.map(stage => ({
      ...stage,
      status: 'pending',
      progress: 0,
      duration: undefined
    })))
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running': return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
      case 'complete': return <CheckCircle2 className="w-5 h-5 text-green-500" />
      case 'error': return <XCircle className="w-5 h-5 text-red-500" />
      default: return <div className="w-5 h-5 rounded-full border-2 border-darwin-border" />
    }
  }

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
            <GitBranch className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold">Data Pipeline Status</h3>
            <p className="text-sm text-darwin-text-muted">Million scaffold processing pipeline</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={resetPipeline}
            disabled={isRunning}
            className="px-4 py-2 rounded-xl font-semibold bg-darwin-surface hover:bg-darwin-surface/70 transition-colors disabled:opacity-50"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          <button
            onClick={runPipeline}
            disabled={isRunning}
            className="px-4 py-2 rounded-xl font-semibold bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            <Play className="w-4 h-4 mr-2 inline" />
            {isRunning ? 'Running...' : 'Run Pipeline'}
          </button>
        </div>
      </div>

      <div className="space-y-4">
        {stages.map((stage, i) => (
          <div key={i} className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                {getStatusIcon(stage.status)}
                <span className="font-semibold">{stage.name}</span>
              </div>
              <div className="flex items-center gap-3">
                {stage.duration && (
                  <span className="text-sm text-darwin-text-muted">{stage.duration}</span>
                )}
                <span className="text-sm font-semibold">{stage.progress}%</span>
              </div>
            </div>
            <div className="w-full bg-darwin-border rounded-full h-2">
              <div
                className={`h-2 rounded-full transition-all ${
                  stage.status === 'complete' ? 'bg-green-500' :
                  stage.status === 'running' ? 'bg-blue-500' :
                  stage.status === 'error' ? 'bg-red-500' :
                  'bg-darwin-border'
                }`}
                style={{ width: `${stage.progress}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
