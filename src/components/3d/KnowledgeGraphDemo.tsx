"use client"

import React from 'react'
import KnowledgeGraph3D, { KnowledgeGraphData } from './KnowledgeGraph3D'
import { Brain, Database, Users, FileText, FlaskConical } from 'lucide-react'

/**
 * Demo data for Knowledge Graph 3D
 *
 * This creates a sample scientific knowledge graph showing:
 * - Research papers (blue)
 * - Concepts (purple)
 * - Authors (green)
 * - Datasets (orange)
 * - Experiments (violet)
 */

const DEMO_DATA: KnowledgeGraphData = {
  nodes: [
    // Concepts
    {
      id: 'concept-1',
      label: 'Biomaterials',
      type: 'concept',
      value: 2,
      metadata: {
        citations: 1245,
        relevance: 'high',
        domain: 'Materials Science'
      }
    },
    {
      id: 'concept-2',
      label: 'Tissue Engineering',
      type: 'concept',
      value: 1.8,
      metadata: {
        citations: 987,
        relevance: 'high',
        domain: 'Biomedical Engineering'
      }
    },
    {
      id: 'concept-3',
      label: 'Neural Networks',
      type: 'concept',
      value: 1.5,
      metadata: {
        citations: 2341,
        relevance: 'high',
        domain: 'AI/ML'
      }
    },
    {
      id: 'concept-4',
      label: 'Drug Discovery',
      type: 'concept',
      value: 1.6,
      metadata: {
        citations: 876,
        relevance: 'medium',
        domain: 'Pharmacology'
      }
    },

    // Papers
    {
      id: 'paper-1',
      label: 'Advanced Scaffold Design',
      type: 'paper',
      value: 1.2,
      metadata: {
        year: 2024,
        journal: 'Nature Materials',
        impact: 9.2
      }
    },
    {
      id: 'paper-2',
      label: 'AI-Driven Material Discovery',
      type: 'paper',
      value: 1.3,
      metadata: {
        year: 2023,
        journal: 'Science',
        impact: 10.1
      }
    },
    {
      id: 'paper-3',
      label: 'Biocompatibility Studies',
      type: 'paper',
      value: 1.0,
      metadata: {
        year: 2024,
        journal: 'Biomaterials',
        impact: 8.5
      }
    },
    {
      id: 'paper-4',
      label: 'Neural Tissue Regeneration',
      type: 'paper',
      value: 1.4,
      metadata: {
        year: 2024,
        journal: 'Cell',
        impact: 12.3
      }
    },

    // Authors
    {
      id: 'author-1',
      label: 'Dr. Silva',
      type: 'author',
      value: 1.0,
      metadata: {
        hIndex: 45,
        publications: 128,
        institution: 'MIT'
      }
    },
    {
      id: 'author-2',
      label: 'Dr. Chen',
      type: 'author',
      value: 1.0,
      metadata: {
        hIndex: 52,
        publications: 156,
        institution: 'Stanford'
      }
    },
    {
      id: 'author-3',
      label: 'Dr. Agourakis',
      type: 'author',
      value: 1.1,
      metadata: {
        hIndex: 38,
        publications: 94,
        institution: 'USP'
      }
    },

    // Datasets
    {
      id: 'dataset-1',
      label: 'Scaffold Properties DB',
      type: 'dataset',
      value: 0.9,
      metadata: {
        samples: 5420,
        features: 128,
        source: 'Public'
      }
    },
    {
      id: 'dataset-2',
      label: 'Clinical Trial Results',
      type: 'dataset',
      value: 0.8,
      metadata: {
        samples: 2341,
        features: 64,
        source: 'Proprietary'
      }
    },

    // Experiments
    {
      id: 'exp-1',
      label: 'In-Vitro Testing',
      type: 'experiment',
      value: 0.7,
      metadata: {
        status: 'completed',
        duration: '6 months',
        success: true
      }
    },
    {
      id: 'exp-2',
      label: 'ML Model Training',
      type: 'experiment',
      value: 0.8,
      metadata: {
        status: 'ongoing',
        duration: '3 months',
        accuracy: 0.94
      }
    }
  ],
  edges: [
    // Concept relationships
    { source: 'concept-1', target: 'concept-2', value: 0.9, type: 'similarity' },
    { source: 'concept-2', target: 'concept-3', value: 0.6, type: 'similarity' },
    { source: 'concept-3', target: 'concept-4', value: 0.7, type: 'similarity' },
    { source: 'concept-1', target: 'concept-4', value: 0.5, type: 'similarity' },

    // Paper citations
    { source: 'paper-1', target: 'concept-1', value: 1.0, type: 'citation' },
    { source: 'paper-1', target: 'concept-2', value: 0.8, type: 'citation' },
    { source: 'paper-2', target: 'concept-3', value: 0.9, type: 'citation' },
    { source: 'paper-2', target: 'concept-1', value: 0.7, type: 'citation' },
    { source: 'paper-3', target: 'concept-1', value: 0.9, type: 'citation' },
    { source: 'paper-4', target: 'concept-2', value: 1.0, type: 'citation' },
    { source: 'paper-4', target: 'concept-3', value: 0.6, type: 'citation' },

    // Author collaborations
    { source: 'author-1', target: 'paper-1', value: 1.0, type: 'collaboration' },
    { source: 'author-2', target: 'paper-2', value: 1.0, type: 'collaboration' },
    { source: 'author-3', target: 'paper-3', value: 1.0, type: 'collaboration' },
    { source: 'author-1', target: 'paper-4', value: 0.8, type: 'collaboration' },
    { source: 'author-2', target: 'paper-4', value: 0.8, type: 'collaboration' },
    { source: 'author-1', target: 'author-2', value: 0.6, type: 'collaboration' },

    // Dataset usage
    { source: 'paper-1', target: 'dataset-1', value: 1.0, type: 'derivation' },
    { source: 'paper-2', target: 'dataset-1', value: 0.7, type: 'derivation' },
    { source: 'paper-3', target: 'dataset-2', value: 1.0, type: 'derivation' },

    // Experiment connections
    { source: 'exp-1', target: 'paper-3', value: 1.0, type: 'derivation' },
    { source: 'exp-2', target: 'paper-2', value: 0.9, type: 'derivation' },
    { source: 'exp-1', target: 'dataset-2', value: 0.8, type: 'derivation' },
    { source: 'exp-2', target: 'dataset-1', value: 0.9, type: 'derivation' }
  ]
}

export default function KnowledgeGraphDemo() {
  return (
    <div className="min-h-screen bg-darwin-bg p-8">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-8">
        <div className="glass p-8 rounded-2xl">
          <div className="flex items-center gap-4 mb-4">
            <div className="w-16 h-16 bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-4xl font-bold gradient-text-primary">
                Knowledge Graph 3D
              </h1>
              <p className="text-darwin-text-muted text-lg">
                Interactive 3D visualization of scientific knowledge networks
              </p>
            </div>
          </div>

          <div className="grid grid-cols-4 gap-4 mt-6">
            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center gap-2 mb-2">
                <FileText className="w-5 h-5 text-blue-500" />
                <span className="text-sm font-medium text-darwin-text-muted">Papers</span>
              </div>
              <div className="text-2xl font-bold">
                {DEMO_DATA.nodes.filter(n => n.type === 'paper').length}
              </div>
            </div>

            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center gap-2 mb-2">
                <Brain className="w-5 h-5 text-purple-500" />
                <span className="text-sm font-medium text-darwin-text-muted">Concepts</span>
              </div>
              <div className="text-2xl font-bold">
                {DEMO_DATA.nodes.filter(n => n.type === 'concept').length}
              </div>
            </div>

            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center gap-2 mb-2">
                <Users className="w-5 h-5 text-green-500" />
                <span className="text-sm font-medium text-darwin-text-muted">Authors</span>
              </div>
              <div className="text-2xl font-bold">
                {DEMO_DATA.nodes.filter(n => n.type === 'author').length}
              </div>
            </div>

            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center gap-2 mb-2">
                <Database className="w-5 h-5 text-orange-500" />
                <span className="text-sm font-medium text-darwin-text-muted">Datasets</span>
              </div>
              <div className="text-2xl font-bold">
                {DEMO_DATA.nodes.filter(n => n.type === 'dataset').length}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 3D Graph */}
      <div className="max-w-7xl mx-auto">
        <div className="h-[800px] rounded-2xl overflow-hidden shadow-2xl">
          <KnowledgeGraph3D data={DEMO_DATA} />
        </div>
      </div>

      {/* Instructions */}
      <div className="max-w-7xl mx-auto mt-8">
        <div className="glass p-6 rounded-2xl">
          <h3 className="text-xl font-bold mb-4">How to Use:</h3>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div>
              <div className="font-semibold mb-2">🖱️ Navigation</div>
              <ul className="space-y-1 text-darwin-text-muted">
                <li>• Drag to rotate</li>
                <li>• Scroll to zoom</li>
                <li>• Right-click drag to pan</li>
              </ul>
            </div>
            <div>
              <div className="font-semibold mb-2">✨ Interaction</div>
              <ul className="space-y-1 text-darwin-text-muted">
                <li>• Hover to highlight</li>
                <li>• Click to select node</li>
                <li>• Search to filter</li>
              </ul>
            </div>
            <div>
              <div className="font-semibold mb-2">🎨 Features</div>
              <ul className="space-y-1 text-darwin-text-muted">
                <li>• Physics-based layout</li>
                <li>• Real-time filtering</li>
                <li>• Fullscreen mode</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
