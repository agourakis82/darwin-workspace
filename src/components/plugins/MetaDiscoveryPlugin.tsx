"use client"

import React, { useState } from 'react'
import { Search, Sparkles, Lightbulb } from 'lucide-react'
import PluginCard, { PluginInput, PluginResults, PluginStatus } from './PluginCard'

export default function MetaDiscoveryPlugin() {
  const [status, setStatus] = useState<PluginStatus>('idle')
  const [results, setResults] = useState<any>(null)
  const [domain, setDomain] = useState('biomaterials')
  const [query, setQuery] = useState('')

  const handleRun = async () => {
    setStatus('running')
    setTimeout(() => {
      setResults({
        hypotheses: Math.floor(Math.random() * 8 + 3),
        novelty: (Math.random() * 40 + 60).toFixed(1),
        feasibility: (Math.random() * 30 + 60).toFixed(1),
        crossDomain: Math.floor(Math.random() * 5 + 2)
      })
      setStatus('success')
    }, 2500)
  }

  return (
    <PluginCard
      title="Meta-Discovery"
      description="Cross-domain hypothesis generation and insights"
      icon={<Sparkles className="w-8 h-8" />}
      color="#f59e0b"
      status={status}
      onRun={handleRun}
      onReset={() => { setStatus('idle'); setResults(null) }}
    >
      <div className="space-y-6">
        <div className="space-y-4">
          <PluginInput label="Research Domain">
            <select
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none"
            >
              <option value="biomaterials">Biomaterials</option>
              <option value="neuroscience">Neuroscience</option>
              <option value="physics">Physics</option>
              <option value="chemistry">Chemistry</option>
              <option value="philosophy">Philosophy</option>
              <option value="complex-systems">Complex Systems</option>
            </select>
          </PluginInput>

          <PluginInput label="Research Question">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="What are you trying to discover?"
              rows={3}
              className="w-full px-4 py-2 bg-darwin-surface rounded-xl outline-none resize-none"
            />
          </PluginInput>
        </div>

        {results && (
          <PluginResults
            results={[
              { label: 'Hypotheses Generated', value: results.hypotheses },
              { label: 'Novelty Score', value: results.novelty, unit: '%' },
              { label: 'Feasibility', value: results.feasibility, unit: '%' },
              { label: 'Cross-Domain Links', value: results.crossDomain }
            ]}
          />
        )}
      </div>
    </PluginCard>
  )
}
