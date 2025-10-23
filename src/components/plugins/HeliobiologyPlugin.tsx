"use client"

import React, { useState } from 'react'
import { Sun, Calendar, Activity, TrendingUp } from 'lucide-react'
import PluginCard, {
  PluginInput,
  PluginOutput,
  PluginResults,
  PluginSetting,
  PluginStatus
} from './PluginCard'

/**
 * Heliobiology Plugin - Solar Activity Analysis
 * Analyzes correlation between solar radiation and biological systems
 */

interface HelioResult {
  solarActivity: number
  biologicalImpact: number
  correlation: number
  recommendation: string
}

export default function HeliobiologyPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<HelioResult | null>(null)
  const [date, setDate] = useState(new Date().toISOString().split('T')[0])
  const [location, setLocation] = useState('45.0N, 25.0E')
  const [sensitivity, setSensitivity] = useState(50)

  const handleRun = async () => {
    setStatus('running')
    // Simulate analysis
    setTimeout(() => {
      setResults({
        solarActivity: Math.random() * 100,
        biologicalImpact: Math.random() * 100,
        correlation: 0.75 + Math.random() * 0.2,
        recommendation: 'Moderate solar activity detected. Consider adjusting circadian rhythm protocols.'
      })
      setStatus('success')
    }, 2000)
  }

  const handleReset = () => {
    setStatus('idle')
    setResults(null)
  }

  const settings = (
    <div className="space-y-4">
      <PluginSetting label="Analysis Sensitivity" description="Adjust detection threshold">
        <input
          type="range"
          min="0"
          max="100"
          value={sensitivity}
          onChange={(e) => setSensitivity(parseInt(e.target.value))}
          className="w-full"
        />
        <div className="text-sm text-darwin-text-muted">{sensitivity}%</div>
      </PluginSetting>
    </div>
  )

  return (
    <PluginCard
      title="Heliobiology Analyzer"
      description="Solar radiation impact on biological systems"
      icon={<Sun className="w-8 h-8" />}
      color="#f59e0b"
      status={status}
      onRun={handleRun}
      onReset={handleReset}
      settings={settings}
    >
      <div className="space-y-6">
        {/* Inputs */}
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Date">
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>

          <PluginInput label="Location (Lat, Lon)">
            <input
              type="text"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="45.0N, 25.0E"
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {/* Results */}
        {results && (
          <>
            <PluginResults
              results={[
                { label: 'Solar Activity', value: results.solarActivity.toFixed(1), unit: 'SFU' },
                { label: 'Bio Impact', value: results.biologicalImpact.toFixed(1), unit: '%' },
                { label: 'Correlation', value: results.correlation.toFixed(2), unit: 'R²' }
              ]}
            />

            <PluginOutput label="Analysis Report">
              <div className="glass p-4 rounded-xl">
                <p className="text-sm">{results.recommendation}</p>
              </div>
            </PluginOutput>
          </>
        )}
      </div>
    </PluginCard>
  )
}
