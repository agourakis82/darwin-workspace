"use client"

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Database,
  Sparkles,
  TrendingUp,
  FileText,
  History,
  Bookmark,
  Settings,
  Download,
  BarChart3
} from 'lucide-react'
import SearchInterface, {
  SearchQuery,
  SearchSuggestion,
  useSearchInterface
} from '@/components/features/rag-plus/SearchInterface'
import DocumentViewer, {
  Document,
  useDocumentViewer
} from '@/components/features/rag-plus/DocumentViewer'
import SourcesList, {
  Source,
  useSourcesList
} from '@/components/features/rag-plus/SourcesList'
import { cn } from '@/lib/utils'

/**
 * Darwin RAG++ Hub Page
 *
 * Complete RAG interface with:
 * - Advanced search with semantic/keyword/hybrid modes
 * - Search results with relevance scores
 * - Document viewer with PDF support
 * - Citations and metadata
 * - Search history
 * - Bookmarked sources
 */

// Demo data
const DEMO_SUGGESTIONS: SearchSuggestion[] = [
  { text: 'biomaterial scaffolds for tissue engineering', type: 'popular', count: 156 },
  { text: 'heliobiology solar radiation effects', type: 'popular', count: 89 },
  { text: 'psychiatric treatment outcomes', type: 'recent', count: 43 },
  { text: 'quantum mechanics interpretation', type: 'related', count: 201 }
]

const DEMO_SOURCES: Source[] = [
  {
    id: '1',
    title: 'Advanced Biomaterial Scaffolds for Bone Tissue Engineering',
    content: 'Comprehensive review of recent advances in biomaterial scaffolds designed for bone tissue engineering applications. This study examines various scaffold types including ceramic, polymer, and composite materials...',
    snippet: 'Recent advances in biomaterial scaffolds have shown promising results for bone tissue engineering, with ceramic-polymer composites demonstrating superior biocompatibility and mechanical properties.',
    type: 'paper',
    relevance: 0.96,
    domain: 'biomaterials',
    url: 'https://doi.org/example',
    author: 'Silva, A. et al.',
    date: new Date('2024-03-15'),
    citations: 127,
    tags: ['biomaterials', 'scaffolds', 'tissue-engineering', 'bone-regeneration'],
    metadata: {
      journal: 'Advanced Functional Materials',
      doi: '10.1002/adfm.202400123',
      volume: '34',
      issue: '12'
    }
  },
  {
    id: '2',
    title: 'Machine Learning Pipeline for Biomaterial Property Prediction',
    content: 'Implementation of a comprehensive machine learning pipeline for predicting mechanical and biological properties of biomaterial scaffolds using structural features...',
    snippet: 'Our ML pipeline achieves 94% accuracy in predicting Young\'s modulus and biocompatibility scores from scaffold microstructure data.',
    type: 'code',
    relevance: 0.92,
    domain: 'biomaterials',
    url: 'https://github.com/example/biomaterial-ml',
    author: 'Chen, L.',
    date: new Date('2024-02-20'),
    citations: 45,
    tags: ['machine-learning', 'biomaterials', 'prediction', 'python'],
    metadata: {
      github: 'example/biomaterial-ml',
      language: 'Python',
      stars: 234
    }
  },
  {
    id: '3',
    title: 'Heliobiology: Solar Radiation Impact on Biological Systems',
    content: 'Investigation of how solar radiation cycles affect biological rhythms, cellular metabolism, and disease progression. Multi-year study with comprehensive data analysis...',
    snippet: 'Solar activity cycles show significant correlation with biological rhythms and psychiatric disorder incidence rates, particularly in high-latitude populations.',
    type: 'paper',
    relevance: 0.89,
    domain: 'heliobiology',
    author: 'Petrov, I. & Zhang, W.',
    date: new Date('2023-11-10'),
    citations: 89,
    tags: ['heliobiology', 'solar-radiation', 'biological-rhythms', 'psychiatry'],
    metadata: {
      journal: 'Nature Communications',
      doi: '10.1038/s41467-023-12345',
      openAccess: true
    }
  },
  {
    id: '4',
    title: 'Discussion on Quantum Interpretations and Consciousness',
    content: 'Detailed conversation exploring the relationship between quantum mechanics interpretations and theories of consciousness, including discussion of orchestrated objective reduction...',
    snippet: 'The many-worlds interpretation suggests consciousness emerges from quantum decoherence processes, though this remains highly speculative...',
    type: 'conversation',
    relevance: 0.85,
    domain: 'philosophy',
    date: new Date('2024-01-08'),
    tags: ['quantum-mechanics', 'consciousness', 'philosophy-of-mind'],
    metadata: {
      conversationId: 'conv_abc123',
      turns: 42,
      models: ['claude-3.5-sonnet', 'gpt-4']
    }
  },
  {
    id: '5',
    title: 'Psychiatric Treatment Outcome Dataset (2020-2024)',
    content: 'Comprehensive dataset containing anonymized patient treatment outcomes for various psychiatric conditions including depression, anxiety, and PTSD...',
    snippet: 'Dataset includes 10,000+ patient records with treatment protocols, medication responses, and longitudinal outcomes over 4 years.',
    type: 'dataset',
    relevance: 0.82,
    domain: 'psychiatry',
    author: 'Institute of Mental Health',
    date: new Date('2024-04-01'),
    tags: ['psychiatry', 'treatment-outcomes', 'clinical-data', 'mental-health'],
    metadata: {
      format: 'CSV, JSON',
      size: '2.3 GB',
      license: 'CC BY-NC 4.0',
      records: 10847
    }
  }
]

export default function RAGPlusHub() {
  const searchInterface = useSearchInterface()
  const documentViewer = useDocumentViewer()
  const sourcesList = useSourcesList()

  const [activeTab, setActiveTab] = useState<'results' | 'history' | 'bookmarks'>('results')
  const [selectedView, setSelectedView] = useState<'list' | 'grid'>('list')

  // Handle search
  const handleSearch = async (query: SearchQuery) => {
    console.log('Search query:', query)

    // Perform search
    await searchInterface.performSearch(query)

    // Load sources (in production, this would be from backend)
    await sourcesList.loadSources(query.query)

    // Set demo data for now
    setTimeout(() => {
      // Filter demo sources based on query if needed
      const filteredSources = DEMO_SOURCES
      // In production, this would come from the backend
    }, 500)
  }

  // Handle source click
  const handleSourceClick = (source: Source) => {
    // Convert Source to Document
    const document: Document = {
      id: source.id,
      title: source.title,
      url: source.url || '#',
      type: source.type === 'code' ? 'code' : source.type === 'paper' ? 'pdf' : 'text',
      pages: 25, // Mock
      size: 2048000, // Mock
      author: source.author,
      date: source.date,
      source: source.domain,
      metadata: source.metadata
    }

    documentViewer.openDocument(document)
  }

  // Handle cite source
  const handleCiteSource = (source: Source) => {
    // Generate citation and copy to clipboard
    const author = source.author || 'Unknown Author'
    const year = source.date ? new Date(source.date).getFullYear() : 'n.d.'
    const title = source.title

    let citation = `${author} (${year}). ${title}.`

    if (source.metadata?.journal) {
      citation += ` ${source.metadata.journal}.`
    }

    if (source.metadata?.doi) {
      citation += ` https://doi.org/${source.metadata.doi}`
    }

    navigator.clipboard.writeText(citation)

    // Show notification (you could add a toast notification here)
    console.log('Citation copied:', citation)
  }

  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Title */}
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center">
                <Database className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">RAG++ Search</h1>
                <p className="text-sm text-darwin-text-muted">
                  Advanced retrieval-augmented generation
                </p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              <button className="flex items-center gap-2 px-4 py-2 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors">
                <BarChart3 className="w-4 h-4" />
                <span className="text-sm">Analytics</span>
              </button>

              <button className="w-10 h-10 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors flex items-center justify-center">
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Search Interface */}
        <div className="mb-8">
          <SearchInterface
            onSearch={handleSearch}
            suggestions={DEMO_SUGGESTIONS}
            isSearching={searchInterface.isSearching}
          />
        </div>

        {/* Stats Bar */}
        {searchInterface.lastQuery && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass p-4 rounded-xl mb-6"
          >
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-blue-500/10 rounded-lg flex items-center justify-center">
                  <FileText className="w-5 h-5 text-blue-500" />
                </div>
                <div>
                  <div className="text-2xl font-bold">{DEMO_SOURCES.length}</div>
                  <div className="text-xs text-darwin-text-muted">Sources Found</div>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-green-500/10 rounded-lg flex items-center justify-center">
                  <TrendingUp className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <div className="text-2xl font-bold">
                    {Math.round(DEMO_SOURCES[0]?.relevance * 100 || 0)}%
                  </div>
                  <div className="text-xs text-darwin-text-muted">Top Relevance</div>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-purple-500/10 rounded-lg flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-purple-500" />
                </div>
                <div>
                  <div className="text-2xl font-bold capitalize">
                    {searchInterface.lastQuery.mode}
                  </div>
                  <div className="text-xs text-darwin-text-muted">Search Mode</div>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-orange-500/10 rounded-lg flex items-center justify-center">
                  <Database className="w-5 h-5 text-orange-500" />
                </div>
                <div>
                  <div className="text-2xl font-bold">
                    {searchInterface.lastQuery.filters.domains.length || 'All'}
                  </div>
                  <div className="text-xs text-darwin-text-muted">Domains</div>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Main Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Sidebar - Sources List */}
          <div className="lg:col-span-2 space-y-6">
            {/* Tabs */}
            <div className="flex items-center gap-2">
              <button
                onClick={() => setActiveTab('results')}
                className={cn(
                  'px-4 py-2 rounded-xl font-medium transition-colors',
                  activeTab === 'results'
                    ? 'bg-darwin-primary text-white'
                    : 'hover:bg-darwin-surface'
                )}
              >
                <span className="flex items-center gap-2">
                  <FileText className="w-4 h-4" />
                  Results
                </span>
              </button>

              <button
                onClick={() => setActiveTab('history')}
                className={cn(
                  'px-4 py-2 rounded-xl font-medium transition-colors',
                  activeTab === 'history'
                    ? 'bg-darwin-primary text-white'
                    : 'hover:bg-darwin-surface'
                )}
              >
                <span className="flex items-center gap-2">
                  <History className="w-4 h-4" />
                  History ({searchInterface.searchHistory.length})
                </span>
              </button>

              <button
                onClick={() => setActiveTab('bookmarks')}
                className={cn(
                  'px-4 py-2 rounded-xl font-medium transition-colors',
                  activeTab === 'bookmarks'
                    ? 'bg-darwin-primary text-white'
                    : 'hover:bg-darwin-surface'
                )}
              >
                <span className="flex items-center gap-2">
                  <Bookmark className="w-4 h-4" />
                  Bookmarks ({documentViewer.bookmarkedDocs.size})
                </span>
              </button>
            </div>

            {/* Content based on active tab */}
            {activeTab === 'results' && (
              <SourcesList
                sources={DEMO_SOURCES}
                searchQuery={searchInterface.lastQuery?.query}
                onSourceClick={handleSourceClick}
                onCiteSource={handleCiteSource}
                loading={searchInterface.isSearching}
              />
            )}

            {activeTab === 'history' && (
              <div className="glass p-6 rounded-2xl">
                <h3 className="text-lg font-bold mb-4">Search History</h3>
                <div className="space-y-2">
                  {searchInterface.searchHistory.length > 0 ? (
                    searchInterface.searchHistory.map((query, i) => (
                      <button
                        key={i}
                        onClick={() => handleSearch({
                          query,
                          mode: 'hybrid',
                          filters: { domains: [], tags: [], sourceTypes: [] }
                        })}
                        className="w-full text-left px-4 py-3 bg-darwin-surface rounded-lg hover:bg-darwin-surface/70 transition-colors"
                      >
                        <div className="flex items-center gap-2">
                          <History className="w-4 h-4 text-darwin-text-muted" />
                          <span>{query}</span>
                        </div>
                      </button>
                    ))
                  ) : (
                    <p className="text-darwin-text-muted text-center py-8">
                      No search history yet
                    </p>
                  )}
                </div>
              </div>
            )}

            {activeTab === 'bookmarks' && (
              <div className="glass p-6 rounded-2xl">
                <h3 className="text-lg font-bold mb-4">Bookmarked Documents</h3>
                <div className="space-y-2">
                  {documentViewer.recentDocs.length > 0 ? (
                    documentViewer.recentDocs.map((doc) => (
                      <button
                        key={doc.id}
                        onClick={() => documentViewer.openDocument(doc)}
                        className="w-full text-left px-4 py-3 bg-darwin-surface rounded-lg hover:bg-darwin-surface/70 transition-colors"
                      >
                        <div className="flex items-center gap-3">
                          <FileText className="w-4 h-4 text-darwin-text-muted" />
                          <div className="flex-1">
                            <div className="font-semibold">{doc.title}</div>
                            <div className="text-xs text-darwin-text-muted">
                              {doc.type.toUpperCase()}
                            </div>
                          </div>
                          {documentViewer.isBookmarked(doc.id) && (
                            <Bookmark className="w-4 h-4 text-darwin-primary fill-current" />
                          )}
                        </div>
                      </button>
                    ))
                  ) : (
                    <p className="text-darwin-text-muted text-center py-8">
                      No bookmarks yet
                    </p>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Right Sidebar - Document Viewer */}
          <div className="lg:col-span-1">
            <div className="sticky top-24">
              <DocumentViewer
                document={documentViewer.currentDocument}
                onClose={documentViewer.closeDocument}
                onBookmark={documentViewer.toggleBookmark}
                onShare={documentViewer.shareDocument}
                isBookmarked={
                  documentViewer.currentDocument
                    ? documentViewer.isBookmarked(documentViewer.currentDocument.id)
                    : false
                }
                className="max-h-[calc(100vh-8rem)]"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
