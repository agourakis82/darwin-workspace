"use client"

import React, { useState } from 'react'
import { Beaker, Atom } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function ChemistryPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [molecule, setMolecule] = useState('C6H12O6')
  const [temperature, setTemperature] = useState('298')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        molecularWeight: (Math.random() * 300 + 100).toFixed(2),
        bondEnergy: (Math.random() * 500 + 200).toFixed(2),
        reactivity: (Math.random() * 30 + 70).toFixed(1),
        stability: ['Stable', 'Moderately Stable', 'Reactive'][Math.floor(Math.random() * 3)]
      })
      setStatus('success')
    }, 1600)
  }

  return (
    <PluginCard
      title="Chemistry Analysis"
      description="Molecular structure and properties analyzer"
      icon={<Beaker className="w-8 h-8" />}
      color="#ec4899"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Molecular Formula">
            <input
              type="text"
              value={molecule}
              onChange={(e) => setMolecule(e.target.value)}
              placeholder="e.g., C6H12O6"
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>

          <PluginInput label="Temperature (K)">
            <input
              type="number"
              value={temperature}
              onChange={(e) => setTemperature(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Molecular Weight', value: results.molecularWeight, unit: 'g/mol' },
              { label: 'Bond Energy', value: results.bondEnergy, unit: 'kJ/mol' },
              { label: 'Reactivity Index', value: results.reactivity, unit: '%' },
              { label: 'Stability', value: results.stability }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
