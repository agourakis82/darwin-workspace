"use client"

import React, { useState } from 'react'
import { Layers, Microscope } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function BiomaterialsPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [material, setMaterial] = useState('PCL')
  const [porosity, setPorosity] = useState('75')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        youngModulus: (Math.random() * 500 + 100).toFixed(2),
        biocompatibility: (Math.random() * 30 + 70).toFixed(1),
        degradation: (Math.random() * 180 + 30).toFixed(0)
      })
      setStatus('success')
    }, 1800)
  }

  return (
    <PluginCard
      title="Biomaterials Scaffold"
      description="Scaffold mechanical properties predictor"
      icon={<Layers className="w-8 h-8" />}
      color="#10b981"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Material Type">
            <select
              value={material}
              onChange={(e) => setMaterial(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            >
              <option value="PCL">PCL</option>
              <option value="PLA">PLA</option>
              <option value="PLGA">PLGA</option>
              <option value="Collagen">Collagen</option>
            </select>
          </PluginInput>

          <PluginInput label="Porosity (%)">
            <input
              type="number"
              value={porosity}
              onChange={(e) => setPorosity(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: "Young's Modulus", value: results.youngModulus, unit: 'MPa' },
              { label: 'Biocompatibility', value: results.biocompatibility, unit: '%' },
              { label: 'Degradation Time', value: results.degradation, unit: 'days' }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
