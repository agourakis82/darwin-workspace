"use client"

import React, { useState } from 'react'
import { Atom, Zap } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function PhysicsPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [mass, setMass] = useState('10')
  const [velocity, setVelocity] = useState('5')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      const m = parseFloat(mass)
      const v = parseFloat(velocity)
      setResults({
        kineticEnergy: (0.5 * m * v * v).toFixed(2),
        momentum: (m * v).toFixed(2),
        wavelength: (6.626e-34 / (m * v)).toExponential(2)
      })
      setStatus('success')
    }, 1200)
  }

  return (
    <PluginCard
      title="Quantum Physics"
      description="Particle dynamics calculator"
      icon={<Atom className="w-8 h-8" />}
      color="#3b82f6"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Mass (kg)">
            <input
              type="number"
              value={mass}
              onChange={(e) => setMass(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>

          <PluginInput label="Velocity (m/s)">
            <input
              type="number"
              value={velocity}
              onChange={(e) => setVelocity(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Kinetic Energy', value: results.kineticEnergy, unit: 'J' },
              { label: 'Momentum', value: results.momentum, unit: 'kg·m/s' },
              { label: 'de Broglie λ', value: results.wavelength, unit: 'm' }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
