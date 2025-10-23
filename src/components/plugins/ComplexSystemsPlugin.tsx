"use client"

import React, { useState } from 'react'
import { Network, GitBranch } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function ComplexSystemsPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [nodes, setNodes] = useState('100')
  const [connectivity, setConnectivity] = useState('0.3')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        communities: Math.floor(Math.random() * 8 + 3),
        clustering: (Math.random() * 0.5 + 0.3).toFixed(3),
        centrality: (Math.random() * 0.4 + 0.1).toFixed(3),
        emergence: ['Low', 'Moderate', 'High'][Math.floor(Math.random() * 3)]
      })
      setStatus('success')
    }, 2000)
  }

  return (
    <PluginCard
      title="Complex Systems"
      description="Network topology and emergence analysis"
      icon={<Network className="w-8 h-8" />}
      color="#06b6d4"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <PluginInput label="Number of Nodes">
            <input
              type="number"
              value={nodes}
              onChange={(e) => setNodes(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>

          <PluginInput label="Connectivity">
            <input
              type="number"
              step="0.1"
              min="0"
              max="1"
              value={connectivity}
              onChange={(e) => setConnectivity(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Communities', value: results.communities },
              { label: 'Clustering Coeff', value: results.clustering },
              { label: 'Centrality', value: results.centrality },
              { label: 'Emergence Level', value: results.emergence }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
