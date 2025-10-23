"use client"

import React, { useState } from 'react'
import { Heart, Activity } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function InternalMedicinePlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [biomarker, setBiomarker] = useState('glucose')
  const [value, setValue] = useState('95')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        status: ['Normal', 'Borderline', 'Abnormal'][Math.floor(Math.random() * 3)],
        percentile: (Math.random() * 60 + 20).toFixed(1),
        trend: ['Stable', 'Improving', 'Declining'][Math.floor(Math.random() * 3)],
        risk: (Math.random() * 30 + 10).toFixed(1)
      })
      setStatus('success')
    }, 1300)
  }

  return (
    <PluginCard
      title="Internal Medicine"
      description="Clinical biomarker analysis and interpretation"
      icon={<Heart className="w-8 h-8" />}
      color="#f43f5e"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Biomarker">
            <select
              value={biomarker}
              onChange={(e) => setBiomarker(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            >
              <option value="glucose">Glucose</option>
              <option value="cholesterol">Cholesterol</option>
              <option value="creatinine">Creatinine</option>
              <option value="hemoglobin">Hemoglobin</option>
              <option value="tsh">TSH</option>
            </select>
          </PluginInput>

          <PluginInput label="Value">
            <input
              type="number"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Status', value: results.status },
              { label: 'Percentile', value: results.percentile, unit: '%' },
              { label: 'Trend', value: results.trend },
              { label: 'Risk Score', value: results.risk, unit: '%' }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
