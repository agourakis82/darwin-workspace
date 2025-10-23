"use client"

import React, { useState } from 'react'
import { Brain, Users, AlertTriangle } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginSetting, PluginStatus } from './PluginCard'

export default function PsychiatryPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [patientAge, setPatientAge] = useState('25')
  const [symptoms, setSymptoms] = useState('')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        riskScore: Math.random() * 100,
        severity: ['Low', 'Moderate', 'High'][Math.floor(Math.random() * 3)],
        recommendations: 3
      })
      setStatus('success')
    }, 1500)
  }

  return (
    <PluginCard
      title="Psychiatry Assessment"
      description="Mental health risk assessment tool"
      icon={<Brain className="w-8 h-8" />}
      color="#8b5cf6"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Patient Age">
            <input
              type="number"
              value={patientAge}
              onChange={(e) => setPatientAge(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>

          <PluginInput label="Primary Symptoms">
            <input
              type="text"
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              placeholder="e.g., anxiety, depression"
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Risk Score', value: results.riskScore.toFixed(1), unit: '/100' },
              { label: 'Severity', value: results.severity },
              { label: 'Recommendations', value: results.recommendations }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
