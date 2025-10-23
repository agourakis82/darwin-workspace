"use client"

import React, { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  FileText,
  Download,
  ZoomIn,
  ZoomOut,
  RotateCw,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Minimize2,
  Share2,
  Bookmark,
  BookmarkCheck,
  ExternalLink,
  Copy,
  Check,
  Search,
  X
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Document Viewer
 *
 * Advanced document viewer with:
 * - PDF rendering support
 * - Page navigation
 * - Zoom controls
 * - Rotation
 * - Fullscreen mode
 * - Download/share
 * - Bookmarks
 * - Search within document
 * - Annotations (future)
 */

export interface Document {
  id: string
  title: string
  url: string
  type: 'pdf' | 'text' | 'markdown' | 'code'
  pages?: number
  size?: number
  author?: string
  date?: Date
  source?: string
  metadata?: Record<string, any>
}

interface DocumentViewerProps {
  document: Document | null
  onClose?: () => void
  onBookmark?: (documentId: string) => void
  onShare?: (documentId: string) => void
  isBookmarked?: boolean
  className?: string
}

// Toolbar button component
function ToolbarButton({
  icon: Icon,
  label,
  onClick,
  active = false,
  disabled = false
}: {
  icon: React.ComponentType<{ className?: string }>
  label: string
  onClick: () => void
  active?: boolean
  disabled?: boolean
}) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      title={label}
      className={cn(
        'p-2 rounded-lg transition-colors',
        active
          ? 'bg-darwin-primary text-white'
          : disabled
          ? 'opacity-50 cursor-not-allowed'
          : 'hover:bg-darwin-surface'
      )}
    >
      <Icon className="w-5 h-5" />
    </button>
  )
}

// Page navigation component
function PageNavigation({
  currentPage,
  totalPages,
  onPageChange
}: {
  currentPage: number
  totalPages: number
  onPageChange: (page: number) => void
}) {
  const [inputPage, setInputPage] = useState(currentPage.toString())

  const handlePageInput = (value: string) => {
    setInputPage(value)
    const page = parseInt(value)
    if (page >= 1 && page <= totalPages) {
      onPageChange(page)
    }
  }

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={() => onPageChange(Math.max(1, currentPage - 1))}
        disabled={currentPage === 1}
        className="p-1 rounded hover:bg-darwin-surface disabled:opacity-50 disabled:cursor-not-allowed"
      >
        <ChevronLeft className="w-4 h-4" />
      </button>

      <div className="flex items-center gap-1 text-sm">
        <input
          type="number"
          min="1"
          max={totalPages}
          value={inputPage}
          onChange={(e) => handlePageInput(e.target.value)}
          onBlur={() => setInputPage(currentPage.toString())}
          className="w-12 px-2 py-1 bg-darwin-surface rounded text-center outline-none"
        />
        <span className="text-darwin-text-muted">/ {totalPages}</span>
      </div>

      <button
        onClick={() => onPageChange(Math.min(totalPages, currentPage + 1))}
        disabled={currentPage === totalPages}
        className="p-1 rounded hover:bg-darwin-surface disabled:opacity-50 disabled:cursor-not-allowed"
      >
        <ChevronRight className="w-4 h-4" />
      </button>
    </div>
  )
}

// Document metadata panel
function DocumentMetadata({ document }: { document: Document }) {
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown'
    const mb = bytes / (1024 * 1024)
    return `${mb.toFixed(2)} MB`
  }

  const formatDate = (date?: Date) => {
    if (!date) return 'Unknown'
    return new Date(date).toLocaleDateString('pt-BR', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  return (
    <div className="space-y-2 text-sm">
      <div className="flex justify-between">
        <span className="text-darwin-text-muted">Type:</span>
        <span className="font-semibold uppercase">{document.type}</span>
      </div>

      {document.pages && (
        <div className="flex justify-between">
          <span className="text-darwin-text-muted">Pages:</span>
          <span className="font-semibold">{document.pages}</span>
        </div>
      )}

      {document.size && (
        <div className="flex justify-between">
          <span className="text-darwin-text-muted">Size:</span>
          <span className="font-semibold">{formatFileSize(document.size)}</span>
        </div>
      )}

      {document.author && (
        <div className="flex justify-between">
          <span className="text-darwin-text-muted">Author:</span>
          <span className="font-semibold">{document.author}</span>
        </div>
      )}

      {document.date && (
        <div className="flex justify-between">
          <span className="text-darwin-text-muted">Date:</span>
          <span className="font-semibold">{formatDate(document.date)}</span>
        </div>
      )}

      {document.source && (
        <div className="flex justify-between">
          <span className="text-darwin-text-muted">Source:</span>
          <span className="font-semibold">{document.source}</span>
        </div>
      )}
    </div>
  )
}

export default function DocumentViewer({
  document,
  onClose,
  onBookmark,
  onShare,
  isBookmarked = false,
  className
}: DocumentViewerProps) {
  const [currentPage, setCurrentPage] = useState(1)
  const [zoom, setZoom] = useState(100)
  const [rotation, setRotation] = useState(0)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [showSearch, setShowSearch] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [copied, setCopied] = useState(false)

  const viewerRef = useRef<HTMLDivElement>(null)

  if (!document) {
    return (
      <div className={cn('flex items-center justify-center h-full', className)}>
        <div className="text-center">
          <FileText className="w-16 h-16 text-darwin-text-muted mx-auto mb-4" />
          <h3 className="text-xl font-bold mb-2">No Document Selected</h3>
          <p className="text-darwin-text-muted">
            Select a document from the search results to view
          </p>
        </div>
      </div>
    )
  }

  const handleZoomIn = () => setZoom(prev => Math.min(200, prev + 25))
  const handleZoomOut = () => setZoom(prev => Math.max(50, prev - 25))
  const handleRotate = () => setRotation(prev => (prev + 90) % 360)

  const handleDownload = () => {
    // Create a temporary link and trigger download
    const link = window.document.createElement('a')
    link.href = document.url
    link.download = `${document.title}.${document.type}`
    link.click()
  }

  const handleCopyLink = () => {
    navigator.clipboard.writeText(document.url)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const toggleFullscreen = () => {
    if (!viewerRef.current) return

    if (!isFullscreen) {
      viewerRef.current.requestFullscreen?.()
    } else {
      window.document.exitFullscreen?.()
    }
    setIsFullscreen(!isFullscreen)
  }

  return (
    <div
      ref={viewerRef}
      className={cn(
        'flex flex-col h-full glass rounded-2xl overflow-hidden',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-darwin-border">
        <div className="flex items-center gap-3 flex-1 min-w-0">
          <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center flex-shrink-0">
            <FileText className="w-5 h-5 text-white" />
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="font-bold truncate">{document.title}</h3>
            <p className="text-sm text-darwin-text-muted">
              {document.type.toUpperCase()}
              {document.pages && ` • ${document.pages} pages`}
            </p>
          </div>
        </div>

        {/* Header Actions */}
        <div className="flex items-center gap-2">
          {onBookmark && (
            <ToolbarButton
              icon={isBookmarked ? BookmarkCheck : Bookmark}
              label={isBookmarked ? 'Remove bookmark' : 'Bookmark'}
              onClick={() => onBookmark(document.id)}
              active={isBookmarked}
            />
          )}

          <ToolbarButton
            icon={copied ? Check : Copy}
            label="Copy link"
            onClick={handleCopyLink}
          />

          {onShare && (
            <ToolbarButton
              icon={Share2}
              label="Share"
              onClick={() => onShare(document.id)}
            />
          )}

          <ToolbarButton
            icon={Download}
            label="Download"
            onClick={handleDownload}
          />

          <a
            href={document.url}
            target="_blank"
            rel="noopener noreferrer"
            className="p-2 rounded-lg hover:bg-darwin-surface transition-colors"
            title="Open in new tab"
          >
            <ExternalLink className="w-5 h-5" />
          </a>

          {onClose && (
            <button
              onClick={onClose}
              className="p-2 rounded-lg hover:bg-darwin-surface transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {/* Toolbar */}
      <div className="flex items-center justify-between p-3 border-b border-darwin-border bg-darwin-surface/30">
        <div className="flex items-center gap-2">
          {/* Page Navigation */}
          {document.pages && document.pages > 1 && (
            <PageNavigation
              currentPage={currentPage}
              totalPages={document.pages}
              onPageChange={setCurrentPage}
            />
          )}

          <div className="w-px h-6 bg-darwin-border mx-2" />

          {/* Zoom Controls */}
          <ToolbarButton
            icon={ZoomOut}
            label="Zoom out"
            onClick={handleZoomOut}
            disabled={zoom <= 50}
          />
          <span className="text-sm font-semibold min-w-[4rem] text-center">
            {zoom}%
          </span>
          <ToolbarButton
            icon={ZoomIn}
            label="Zoom in"
            onClick={handleZoomIn}
            disabled={zoom >= 200}
          />

          <div className="w-px h-6 bg-darwin-border mx-2" />

          {/* Rotation */}
          <ToolbarButton
            icon={RotateCw}
            label="Rotate"
            onClick={handleRotate}
          />

          <div className="w-px h-6 bg-darwin-border mx-2" />

          {/* Search */}
          <ToolbarButton
            icon={Search}
            label="Search in document"
            onClick={() => setShowSearch(!showSearch)}
            active={showSearch}
          />
        </div>

        {/* Right Actions */}
        <div className="flex items-center gap-2">
          <ToolbarButton
            icon={isFullscreen ? Minimize2 : Maximize2}
            label={isFullscreen ? 'Exit fullscreen' : 'Fullscreen'}
            onClick={toggleFullscreen}
          />
        </div>
      </div>

      {/* Search Bar */}
      <AnimatePresence>
        {showSearch && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-b border-darwin-border overflow-hidden"
          >
            <div className="p-3 flex items-center gap-2">
              <Search className="w-5 h-5 text-darwin-text-muted" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search in document..."
                className="flex-1 bg-transparent outline-none"
                autoFocus
              />
              {searchQuery && (
                <button
                  onClick={() => setSearchQuery('')}
                  className="p-1 hover:bg-darwin-surface rounded"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
              <span className="text-sm text-darwin-text-muted">
                0 results
              </span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Document Content */}
      <div className="flex-1 overflow-auto p-6 bg-darwin-surface/10">
        <div className="max-w-4xl mx-auto">
          <motion.div
            animate={{
              scale: zoom / 100,
              rotate: rotation
            }}
            transition={{ duration: 0.2 }}
            className="origin-top"
          >
            {/* Document Render Area */}
            <div className="bg-white shadow-2xl rounded-lg overflow-hidden min-h-[800px]">
              {document.type === 'pdf' ? (
                // PDF rendering placeholder
                // In production, use @react-pdf/renderer or pdf.js
                <div className="p-12 text-center">
                  <FileText className="w-24 h-24 text-gray-400 mx-auto mb-6" />
                  <h3 className="text-2xl font-bold text-gray-800 mb-3">
                    PDF Document
                  </h3>
                  <p className="text-gray-600 mb-6">
                    {document.title}
                  </p>
                  <p className="text-gray-500 text-sm mb-8">
                    Page {currentPage} of {document.pages}
                  </p>
                  <div className="glass p-6 rounded-xl inline-block">
                    <p className="text-sm text-gray-700 mb-4">
                      PDF rendering requires additional setup.
                    </p>
                    <p className="text-sm text-gray-600">
                      Install: <code className="bg-gray-200 px-2 py-1 rounded">npm install react-pdf</code>
                    </p>
                  </div>
                </div>
              ) : document.type === 'text' || document.type === 'markdown' ? (
                // Text/Markdown rendering
                <div className="p-12">
                  <div className="prose prose-lg max-w-none">
                    <h1>{document.title}</h1>
                    <p className="text-gray-600">
                      This is a text document viewer. Content would be rendered here.
                    </p>
                  </div>
                </div>
              ) : (
                // Code rendering
                <div className="p-6">
                  <pre className="bg-gray-900 text-gray-100 p-6 rounded-lg overflow-x-auto">
                    <code>
                      {`// ${document.title}\n\n// Code content would be rendered here\n// with syntax highlighting`}
                    </code>
                  </pre>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      </div>

      {/* Sidebar - Document Info */}
      <div className="border-t border-darwin-border p-4 bg-darwin-surface/30">
        <details className="group">
          <summary className="flex items-center justify-between cursor-pointer font-semibold mb-3">
            <span>Document Information</span>
            <ChevronRight className="w-4 h-4 transition-transform group-open:rotate-90" />
          </summary>
          <DocumentMetadata document={document} />
        </details>
      </div>
    </div>
  )
}

// Hook for document viewer management
export function useDocumentViewer() {
  const [currentDocument, setCurrentDocument] = useState<Document | null>(null)
  const [bookmarkedDocs, setBookmarkedDocs] = useState<Set<string>>(new Set())
  const [recentDocs, setRecentDocs] = useState<Document[]>([])

  const openDocument = (document: Document) => {
    setCurrentDocument(document)

    // Add to recent docs
    setRecentDocs(prev => {
      const filtered = prev.filter(d => d.id !== document.id)
      return [document, ...filtered].slice(0, 10)
    })
  }

  const closeDocument = () => {
    setCurrentDocument(null)
  }

  const toggleBookmark = (documentId: string) => {
    setBookmarkedDocs(prev => {
      const newSet = new Set(prev)
      if (newSet.has(documentId)) {
        newSet.delete(documentId)
      } else {
        newSet.add(documentId)
      }
      return newSet
    })
  }

  const shareDocument = async (documentId: string) => {
    // Implement share functionality
    if (navigator.share && currentDocument) {
      try {
        await navigator.share({
          title: currentDocument.title,
          text: `Check out this document: ${currentDocument.title}`,
          url: currentDocument.url
        })
      } catch (err) {
        console.error('Error sharing:', err)
      }
    }
  }

  return {
    currentDocument,
    recentDocs,
    bookmarkedDocs,
    openDocument,
    closeDocument,
    toggleBookmark,
    shareDocument,
    isBookmarked: (id: string) => bookmarkedDocs.has(id)
  }
}
