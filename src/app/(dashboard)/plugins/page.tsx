"use client"

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Puzzle,
  Sun,
  Brain,
  Layers,
  Atom,
  Beaker,
  BookOpen,
  Network,
  Search,
  Settings,
  Filter,
  Activity
} from 'lucide-react'
import HeliobiologyPlugin from '@/components/plugins/HeliobiologyPlugin'
import PsychiatryPlugin from '@/components/plugins/PsychiatryPlugin'
import BiomaterialsPlugin from '@/components/plugins/BiomaterialsPlugin'
import PhysicsPlugin from '@/components/plugins/PhysicsPlugin'
import ChemistryPlugin from '@/components/plugins/ChemistryPlugin'
import PhilosophyPlugin from '@/components/plugins/PhilosophyPlugin'
import ComplexSystemsPlugin from '@/components/plugins/ComplexSystemsPlugin'
import InternalMedicinePlugin from '@/components/plugins/InternalMedicinePlugin'
import MetaDiscoveryPlugin from '@/components/plugins/MetaDiscoveryPlugin'
import { cn } from '@/lib/utils'

/**
 * Darwin Plugins Hub
 *
 * Scientific domain-specific analysis tools (9 active plugins):
 *
 * Biology & Medicine:
 * - Heliobiology: Solar radiation impact analysis
 * - Psychiatry: Mental health assessment
 * - Biomaterials: Scaffold properties prediction
 * - Internal Medicine: Clinical biomarker analysis
 *
 * Physics & Chemistry:
 * - Physics: Quantum mechanics calculations
 * - Chemistry: Molecular structure analysis
 *
 * Computation:
 * - Complex Systems: Network dynamics and emergence
 *
 * Meta-Science:
 * - Philosophy: Logical reasoning and argument analysis
 * - Meta-Discovery: Cross-domain hypothesis generation
 *
 * Coming Soon:
 * - PBPK Models: Pharmacokinetic modeling
 * - MicroCT Analysis: Medical imaging analysis
 */

type PluginCategory = 'all' | 'bio' | 'phys' | 'comp' | 'meta'

const PLUGIN_CATEGORIES = [
  { id: 'all', label: 'All Plugins', icon: Puzzle },
  { id: 'bio', label: 'Biology & Medicine', icon: Brain },
  { id: 'phys', label: 'Physics & Chemistry', icon: Atom },
  { id: 'comp', label: 'Computation', icon: Network },
  { id: 'meta', label: 'Meta-Science', icon: Search }
]

const PLUGINS_CONFIG = [
  {
    id: 'heliobiology',
    category: 'bio',
    component: HeliobiologyPlugin,
    tags: ['solar', 'biology', 'circadian']
  },
  {
    id: 'psychiatry',
    category: 'bio',
    component: PsychiatryPlugin,
    tags: ['mental-health', 'assessment', 'clinical']
  },
  {
    id: 'biomaterials',
    category: 'bio',
    component: BiomaterialsPlugin,
    tags: ['scaffolds', 'tissue-engineering', 'materials']
  },
  {
    id: 'internal-medicine',
    category: 'bio',
    component: InternalMedicinePlugin,
    tags: ['clinical', 'biomarkers', 'diagnostics']
  },
  {
    id: 'physics',
    category: 'phys',
    component: PhysicsPlugin,
    tags: ['quantum', 'mechanics', 'particles']
  },
  {
    id: 'chemistry',
    category: 'phys',
    component: ChemistryPlugin,
    tags: ['molecules', 'reactions', 'properties']
  },
  {
    id: 'complex-systems',
    category: 'comp',
    component: ComplexSystemsPlugin,
    tags: ['networks', 'emergence', 'dynamics']
  },
  {
    id: 'philosophy',
    category: 'meta',
    component: PhilosophyPlugin,
    tags: ['logic', 'reasoning', 'arguments']
  },
  {
    id: 'meta-discovery',
    category: 'meta',
    component: MetaDiscoveryPlugin,
    tags: ['cross-domain', 'hypothesis', 'innovation']
  }
]

export default function PluginsPage() {
  const [selectedCategory, setSelectedCategory] = useState<PluginCategory>('all')
  const [searchQuery, setSearchQuery] = useState('')

  const filteredPlugins = PLUGINS_CONFIG.filter(plugin => {
    const matchesCategory = selectedCategory === 'all' || plugin.category === selectedCategory
    const matchesSearch = !searchQuery ||
      plugin.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      plugin.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()))

    return matchesCategory && matchesSearch
  })

  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Title */}
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl flex items-center justify-center">
                <Puzzle className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Scientific Plugins</h1>
                <p className="text-sm text-darwin-text-muted">
                  Domain-specific analysis tools
                </p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              <button className="w-10 h-10 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors flex items-center justify-center">
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats Bar */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="glass p-4 rounded-xl">
            <div className="text-darwin-text-muted text-sm mb-1">Total Plugins</div>
            <div className="text-2xl font-bold">{PLUGINS_CONFIG.length}</div>
          </div>
          <div className="glass p-4 rounded-xl">
            <div className="text-darwin-text-muted text-sm mb-1">Active</div>
            <div className="text-2xl font-bold text-green-500">{PLUGINS_CONFIG.length}</div>
          </div>
          <div className="glass p-4 rounded-xl">
            <div className="text-darwin-text-muted text-sm mb-1">Coming Soon</div>
            <div className="text-2xl font-bold text-yellow-500">2</div>
          </div>
          <div className="glass p-4 rounded-xl">
            <div className="text-darwin-text-muted text-sm mb-1">Categories</div>
            <div className="text-2xl font-bold">{PLUGIN_CATEGORIES.length - 1}</div>
          </div>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-4 mb-8">
          {/* Category Filter */}
          <div className="flex items-center gap-2 flex-wrap">
            {PLUGIN_CATEGORIES.map(cat => {
              const Icon = cat.icon
              return (
                <button
                  key={cat.id}
                  onClick={() => setSelectedCategory(cat.id as PluginCategory)}
                  className={cn(
                    'flex items-center gap-2 px-4 py-2 rounded-xl transition-all',
                    selectedCategory === cat.id
                      ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white shadow-lg'
                      : 'bg-darwin-surface hover:bg-darwin-surface/70'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  {cat.label}
                </button>
              )
            })}
          </div>

          {/* Search */}
          <div className="flex-1 max-w-md ml-auto">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-darwin-text-muted" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search plugins or tags..."
                className="w-full pl-10 pr-4 py-2 bg-darwin-surface rounded-xl outline-none"
              />
            </div>
          </div>
        </div>

        {/* Plugins Grid */}
        <div className="space-y-8">
          {filteredPlugins.length === 0 ? (
            <div className="glass p-12 rounded-2xl text-center">
              <Filter className="w-16 h-16 text-darwin-text-muted mx-auto mb-4 opacity-50" />
              <h3 className="text-xl font-bold mb-2">No Plugins Found</h3>
              <p className="text-darwin-text-muted">
                Try adjusting your filters or search query
              </p>
            </div>
          ) : (
            filteredPlugins.map((plugin, i) => {
              const PluginComponent = plugin.component
              return (
                <motion.div
                  key={plugin.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.1 }}
                >
                  <PluginComponent />
                </motion.div>
              )
            })
          )}
        </div>

        {/* Coming Soon Plugins */}
        <div className="mt-12 glass p-8 rounded-2xl">
          <h3 className="text-lg font-bold mb-4">Coming Soon</h3>
          <div className="grid grid-cols-2 md:grid-cols-2 gap-4">
            {[
              { name: 'PBPK Models', icon: Activity, color: '#10b981' },
              { name: 'MicroCT Analysis', icon: Layers, color: '#3b82f6' }
            ].map((future) => {
              const Icon = future.icon
              return (
                <div
                  key={future.name}
                  className="flex items-center gap-3 p-4 bg-darwin-surface/50 rounded-xl opacity-50"
                >
                  <div
                    className="w-10 h-10 rounded-lg flex items-center justify-center"
                    style={{ backgroundColor: `${future.color}20` }}
                  >
                    <Icon className="w-5 h-5" style={{ color: future.color }} />
                  </div>
                  <span className="font-semibold">{future.name}</span>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
