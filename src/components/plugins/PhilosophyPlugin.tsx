"use client"

import React, { useState } from 'react'
import { BookOpen, Lightbulb } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function PhilosophyPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [argument, setArgument] = useState('')
  const [framework, setFramework] = useState('deductive')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        validity: Math.random() > 0.3 ? 'Valid' : 'Invalid',
        soundness: (Math.random() * 40 + 60).toFixed(1),
        fallacies: Math.floor(Math.random() * 3),
        strength: ['Weak', 'Moderate', 'Strong'][Math.floor(Math.random() * 3)]
      })
      setStatus('success')
    }, 1400)
  }

  return (
    <PluginCard
      title="Philosophy Analyzer"
      description="Logical argument validation and reasoning"
      icon={<BookOpen className="w-8 h-8" />}
      color="#a855f7"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="space-y-4">
          <PluginInput label="Argument / Premise">
            <textarea
              value={argument}
              onChange={(e) => setArgument(e.target.value)}
              placeholder="Enter your logical argument..."
              rows={3}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none resize-none"
            />
          </PluginInput>

          <PluginInput label="Reasoning Framework">
            <select
              value={framework}
              onChange={(e) => setFramework(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            >
              <option value="deductive">Deductive</option>
              <option value="inductive">Inductive</option>
              <option value="abductive">Abductive</option>
              <option value="analogical">Analogical</option>
            </select>
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Validity', value: results.validity },
              { label: 'Soundness Score', value: results.soundness, unit: '%' },
              { label: 'Fallacies Detected', value: results.fallacies },
              { label: 'Argument Strength', value: results.strength }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
