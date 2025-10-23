"use client"

import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Search,
  Command,
  Home,
  Settings,
  Brain,
  MessageSquare,
  BarChart3,
  FileText,
  Users,
  Database,
  Zap,
  TrendingUp,
  Globe,
  Code,
  Terminal,
  ChevronRight,
  Clock,
  Star,
  Hash,
  Sparkles
} from 'lucide-react'

/**
 * DARWIN Command Palette
 *
 * Ultra-modern command palette with:
 * - ⌘K / Ctrl+K global keyboard shortcut
 * - Fuzzy search with highlighting
 * - Command categories and grouping
 * - Recent commands history
 * - Keyboard navigation (arrows, enter, escape)
 * - Glass morphism design
 * - Smooth animations
 */

export interface Command {
  id: string
  label: string
  description?: string
  icon?: React.ReactNode
  category: 'navigation' | 'actions' | 'settings' | 'research' | 'data'
  shortcut?: string
  action: () => void
  keywords?: string[]
}

interface CommandPaletteProps {
  commands: Command[]
  isOpen?: boolean
  onClose?: () => void
  onCommandExecute?: (command: Command) => void
}

const CATEGORY_CONFIG = {
  navigation: {
    label: 'Navigation',
    icon: <Home className="w-4 h-4" />,
    color: 'text-blue-500'
  },
  actions: {
    label: 'Actions',
    icon: <Zap className="w-4 h-4" />,
    color: 'text-purple-500'
  },
  settings: {
    label: 'Settings',
    icon: <Settings className="w-4 h-4" />,
    color: 'text-gray-500'
  },
  research: {
    label: 'Research',
    icon: <Brain className="w-4 h-4" />,
    color: 'text-green-500'
  },
  data: {
    label: 'Data',
    icon: <Database className="w-4 h-4" />,
    color: 'text-orange-500'
  }
}

// Fuzzy search implementation
function fuzzyMatch(query: string, text: string): { match: boolean; score: number; highlights: number[] } {
  const queryLower = query.toLowerCase()
  const textLower = text.toLowerCase()

  if (!queryLower) return { match: true, score: 0, highlights: [] }

  let queryIndex = 0
  let textIndex = 0
  const highlights: number[] = []
  let score = 0
  let consecutiveMatch = 0

  while (queryIndex < queryLower.length && textIndex < textLower.length) {
    if (queryLower[queryIndex] === textLower[textIndex]) {
      highlights.push(textIndex)
      consecutiveMatch++
      score += consecutiveMatch * 10 // Bonus for consecutive matches
      queryIndex++
    } else {
      consecutiveMatch = 0
    }
    textIndex++
  }

  const match = queryIndex === queryLower.length

  // Bonus for match at start
  if (match && highlights[0] === 0) score += 50
  // Bonus for shorter text
  score -= text.length

  return { match, score, highlights }
}

// Highlight matched characters
function HighlightedText({ text, highlights }: { text: string; highlights: number[] }) {
  return (
    <span>
      {text.split('').map((char, i) => (
        <span
          key={i}
          className={highlights.includes(i) ? 'text-darwin-primary font-semibold' : ''}
        >
          {char}
        </span>
      ))}
    </span>
  )
}

// Command item component
function CommandItem({
  command,
  isSelected,
  highlights,
  onClick
}: {
  command: Command
  isSelected: boolean
  highlights: number[]
  onClick: () => void
}) {
  const categoryConfig = CATEGORY_CONFIG[command.category]

  return (
    <motion.button
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      onClick={onClick}
      className={`
        w-full px-4 py-3 rounded-xl text-left transition-all
        flex items-center gap-4 group
        ${isSelected
          ? 'bg-darwin-primary/10 border-darwin-primary/30 border'
          : 'hover:bg-darwin-surface/50'
        }
      `}
    >
      {/* Icon */}
      <div className={`
        w-10 h-10 rounded-lg flex items-center justify-center
        ${isSelected ? 'bg-darwin-primary/20' : 'bg-darwin-surface/50'}
        transition-colors
      `}>
        {command.icon || categoryConfig.icon}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="font-semibold">
          <HighlightedText text={command.label} highlights={highlights} />
        </div>
        {command.description && (
          <div className="text-sm text-darwin-text-muted truncate">
            {command.description}
          </div>
        )}
      </div>

      {/* Shortcut or arrow */}
      {command.shortcut ? (
        <div className="px-2 py-1 bg-darwin-surface rounded text-xs font-mono">
          {command.shortcut}
        </div>
      ) : (
        <ChevronRight className={`w-5 h-5 text-darwin-text-muted ${isSelected ? 'opacity-100' : 'opacity-0'} group-hover:opacity-100 transition-opacity`} />
      )}
    </motion.button>
  )
}

export default function CommandPalette({
  commands,
  isOpen: controlledIsOpen,
  onClose,
  onCommandExecute
}: CommandPaletteProps) {
  const [internalIsOpen, setInternalIsOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [selectedIndex, setSelectedIndex] = useState(0)
  const [recentCommands, setRecentCommands] = useState<string[]>([])
  const inputRef = useRef<HTMLInputElement>(null)

  const isOpen = controlledIsOpen !== undefined ? controlledIsOpen : internalIsOpen

  // Filtered and sorted commands
  const filteredCommands = useMemo(() => {
    if (!query) {
      // Show recent commands first when no query
      const recents = recentCommands
        .map(id => commands.find(cmd => cmd.id === id))
        .filter(Boolean) as Command[]

      const others = commands.filter(cmd => !recentCommands.includes(cmd.id))

      return [...recents, ...others].map(command => ({
        command,
        match: true,
        score: 0,
        highlights: []
      }))
    }

    // Fuzzy search
    const results = commands
      .map(command => {
        const labelMatch = fuzzyMatch(query, command.label)
        const descMatch = command.description ? fuzzyMatch(query, command.description) : { match: false, score: 0, highlights: [] }
        const keywordMatch = command.keywords?.some(kw => fuzzyMatch(query, kw).match) || false

        const match = labelMatch.match || descMatch.match || keywordMatch
        const score = Math.max(labelMatch.score, descMatch.score)

        return {
          command,
          match,
          score,
          highlights: labelMatch.highlights
        }
      })
      .filter(r => r.match)
      .sort((a, b) => b.score - a.score)

    return results
  }, [commands, query, recentCommands])

  // Grouped commands by category
  const groupedCommands = useMemo(() => {
    const groups: Record<string, typeof filteredCommands> = {}

    filteredCommands.forEach(item => {
      const category = item.command.category
      if (!groups[category]) groups[category] = []
      groups[category].push(item)
    })

    return groups
  }, [filteredCommands])

  // Handle command execution
  const executeCommand = useCallback((command: Command) => {
    command.action()

    // Add to recent commands
    setRecentCommands(prev => {
      const newRecents = [command.id, ...prev.filter(id => id !== command.id)].slice(0, 5)
      localStorage.setItem('darwin-recent-commands', JSON.stringify(newRecents))
      return newRecents
    })

    // Close palette
    if (controlledIsOpen === undefined) {
      setInternalIsOpen(false)
    }
    if (onClose) onClose()
    if (onCommandExecute) onCommandExecute(command)

    setQuery('')
    setSelectedIndex(0)
  }, [controlledIsOpen, onClose, onCommandExecute])

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Open with ⌘K or Ctrl+K
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        if (controlledIsOpen === undefined) {
          setInternalIsOpen(prev => !prev)
        }
        return
      }

      if (!isOpen) return

      // Navigation
      if (e.key === 'ArrowDown') {
        e.preventDefault()
        setSelectedIndex(prev => Math.min(prev + 1, filteredCommands.length - 1))
      } else if (e.key === 'ArrowUp') {
        e.preventDefault()
        setSelectedIndex(prev => Math.max(prev - 1, 0))
      } else if (e.key === 'Enter') {
        e.preventDefault()
        if (filteredCommands[selectedIndex]) {
          executeCommand(filteredCommands[selectedIndex].command)
        }
      } else if (e.key === 'Escape') {
        e.preventDefault()
        if (controlledIsOpen === undefined) {
          setInternalIsOpen(false)
        }
        if (onClose) onClose()
        setQuery('')
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen, filteredCommands, selectedIndex, executeCommand, controlledIsOpen, onClose])

  // Reset selection when query changes
  useEffect(() => {
    setSelectedIndex(0)
  }, [query])

  // Load recent commands from localStorage
  useEffect(() => {
    const stored = localStorage.getItem('darwin-recent-commands')
    if (stored) {
      try {
        setRecentCommands(JSON.parse(stored))
      } catch (e) {
        console.error('Failed to load recent commands:', e)
      }
    }
  }, [])

  // Focus input when opened
  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isOpen])

  if (!isOpen) return null

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-[100] flex items-start justify-center pt-[10vh]">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={() => {
            if (controlledIsOpen === undefined) setInternalIsOpen(false)
            if (onClose) onClose()
          }}
          className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        />

        {/* Command Palette */}
        <motion.div
          initial={{ opacity: 0, y: -20, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: -20, scale: 0.95 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="relative w-full max-w-2xl glass rounded-2xl shadow-2xl overflow-hidden"
        >
          {/* Search Header */}
          <div className="flex items-center gap-4 p-4 border-b border-darwin-border/50">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 flex items-center justify-center">
              <Command className="w-5 h-5 text-white" />
            </div>

            <div className="flex-1 relative">
              <Search className="absolute left-0 top-1/2 transform -translate-y-1/2 w-5 h-5 text-darwin-text-muted" />
              <input
                ref={inputRef}
                type="text"
                placeholder="Search commands..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="w-full pl-8 pr-4 py-2 bg-transparent outline-none text-lg"
              />
            </div>

            <div className="flex items-center gap-2 text-xs text-darwin-text-muted">
              <kbd className="px-2 py-1 bg-darwin-surface rounded">esc</kbd>
              <span>to close</span>
            </div>
          </div>

          {/* Commands List */}
          <div className="max-h-[60vh] overflow-y-auto p-2">
            {filteredCommands.length === 0 ? (
              <div className="text-center py-12 text-darwin-text-muted">
                <Search className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <div className="font-semibold">No commands found</div>
                <div className="text-sm">Try a different search term</div>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Show recent commands section */}
                {!query && recentCommands.length > 0 && (
                  <div>
                    <div className="flex items-center gap-2 px-4 py-2 text-xs font-semibold text-darwin-text-muted">
                      <Clock className="w-4 h-4" />
                      Recent Commands
                    </div>
                    <div className="space-y-1">
                      {filteredCommands
                        .filter(item => recentCommands.includes(item.command.id))
                        .slice(0, 5)
                        .map((item, index) => (
                          <CommandItem
                            key={item.command.id}
                            command={item.command}
                            isSelected={index === selectedIndex}
                            highlights={item.highlights}
                            onClick={() => executeCommand(item.command)}
                          />
                        ))}
                    </div>
                  </div>
                )}

                {/* Grouped commands */}
                {Object.entries(groupedCommands).map(([category, items]) => {
                  const categoryConfig = CATEGORY_CONFIG[category as keyof typeof CATEGORY_CONFIG]
                  if (!categoryConfig) return null

                  // Calculate start index for this category
                  const startIndex = filteredCommands.findIndex(item => item.command.category === category)

                  return (
                    <div key={category}>
                      <div className={`flex items-center gap-2 px-4 py-2 text-xs font-semibold ${categoryConfig.color}`}>
                        {categoryConfig.icon}
                        {categoryConfig.label}
                      </div>
                      <div className="space-y-1">
                        {items.map((item, index) => {
                          const globalIndex = startIndex + index
                          return (
                            <CommandItem
                              key={item.command.id}
                              command={item.command}
                              isSelected={globalIndex === selectedIndex}
                              highlights={item.highlights}
                              onClick={() => executeCommand(item.command)}
                            />
                          )
                        })}
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="flex items-center justify-between px-4 py-3 border-t border-darwin-border/50 text-xs text-darwin-text-muted">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <kbd className="px-2 py-1 bg-darwin-surface rounded">↑↓</kbd>
                <span>navigate</span>
              </div>
              <div className="flex items-center gap-2">
                <kbd className="px-2 py-1 bg-darwin-surface rounded">↵</kbd>
                <span>select</span>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-darwin-primary" />
              <span>DARWIN AI</span>
            </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  )
}

// Hook for easy integration
export function useCommandPalette() {
  const [isOpen, setIsOpen] = useState(false)

  const open = useCallback(() => setIsOpen(true), [])
  const close = useCallback(() => setIsOpen(false), [])
  const toggle = useCallback(() => setIsOpen(prev => !prev), [])

  return {
    isOpen,
    open,
    close,
    toggle,
    props: {
      isOpen,
      onClose: close
    }
  }
}
