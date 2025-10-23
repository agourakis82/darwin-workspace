"use client"

import React from 'react'
import CommandPalette, { Command, useCommandPalette } from './CommandPalette'
import {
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
  Search,
  Sparkles,
  Target,
  Rocket
} from 'lucide-react'

/**
 * Demo implementation of Command Palette
 *
 * This shows how to integrate the command palette into your app
 * with example commands for all DARWIN features
 */

export default function CommandPaletteDemo() {
  const commandPalette = useCommandPalette()

  // Define all available commands
  const commands: Command[] = [
    // Navigation commands
    {
      id: 'nav-home',
      label: 'Go to Dashboard',
      description: 'Navigate to the main dashboard',
      icon: <Home className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g d',
      action: () => {
        console.log('Navigate to dashboard')
        // router.push('/')
      },
      keywords: ['home', 'dashboard', 'main']
    },
    {
      id: 'nav-research',
      label: 'Go to Research',
      description: 'Open Multi-Agent Research interface',
      icon: <Brain className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g r',
      action: () => {
        console.log('Navigate to research')
        // router.push('/research')
      },
      keywords: ['research', 'agents', 'ai']
    },
    {
      id: 'nav-chat',
      label: 'Go to Chat',
      description: 'Open AI chat interface',
      icon: <MessageSquare className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g c',
      action: () => {
        console.log('Navigate to chat')
        // router.push('/chat')
      },
      keywords: ['chat', 'conversation', 'ai']
    },
    {
      id: 'nav-analytics',
      label: 'Go to Analytics',
      description: 'View analytics and insights',
      icon: <BarChart3 className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g a',
      action: () => {
        console.log('Navigate to analytics')
        // router.push('/analytics')
      },
      keywords: ['analytics', 'charts', 'metrics']
    },
    {
      id: 'nav-knowledge-graph',
      label: 'Open Knowledge Graph',
      description: 'Explore the 3D knowledge graph',
      icon: <Globe className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g k',
      action: () => {
        console.log('Navigate to knowledge graph')
        // router.push('/knowledge-graph')
      },
      keywords: ['graph', 'knowledge', 'network', '3d']
    },

    // Research actions
    {
      id: 'action-new-research',
      label: 'Start New Research',
      description: 'Launch a new multi-agent research session',
      icon: <Rocket className="w-5 h-5" />,
      category: 'research',
      action: () => {
        console.log('Start new research')
        // openResearchModal()
      },
      keywords: ['new', 'start', 'research', 'create']
    },
    {
      id: 'action-quick-search',
      label: 'Quick Search Papers',
      description: 'Search scientific papers with AI',
      icon: <Search className="w-5 h-5" />,
      category: 'research',
      shortcut: '/',
      action: () => {
        console.log('Quick search')
        // openSearchModal()
      },
      keywords: ['search', 'papers', 'articles', 'find']
    },
    {
      id: 'action-ask-agent',
      label: 'Ask Research Agent',
      description: 'Get instant answers from research agents',
      icon: <Brain className="w-5 h-5" />,
      category: 'research',
      action: () => {
        console.log('Ask research agent')
        // openAgentChat()
      },
      keywords: ['ask', 'question', 'agent', 'help']
    },
    {
      id: 'action-analyze-data',
      label: 'Analyze Dataset',
      description: 'Run AI-powered data analysis',
      icon: <TrendingUp className="w-5 h-5" />,
      category: 'research',
      action: () => {
        console.log('Analyze dataset')
        // openDataAnalysis()
      },
      keywords: ['analyze', 'data', 'statistics', 'ml']
    },

    // Data commands
    {
      id: 'data-upload',
      label: 'Upload Dataset',
      description: 'Import a new dataset for analysis',
      icon: <Database className="w-5 h-5" />,
      category: 'data',
      action: () => {
        console.log('Upload dataset')
        // openUploadModal()
      },
      keywords: ['upload', 'import', 'data', 'file']
    },
    {
      id: 'data-export',
      label: 'Export Results',
      description: 'Export research results and insights',
      icon: <FileText className="w-5 h-5" />,
      category: 'data',
      action: () => {
        console.log('Export results')
        // exportResults()
      },
      keywords: ['export', 'download', 'save', 'results']
    },
    {
      id: 'data-rag-search',
      label: 'RAG+ Search',
      description: 'Search your knowledge base with RAG',
      icon: <Sparkles className="w-5 h-5" />,
      category: 'data',
      action: () => {
        console.log('RAG search')
        // openRAGSearch()
      },
      keywords: ['rag', 'search', 'retrieval', 'memory']
    },

    // Actions
    {
      id: 'action-run-experiment',
      label: 'Run Experiment',
      description: 'Execute a new computational experiment',
      icon: <Zap className="w-5 h-5" />,
      category: 'actions',
      action: () => {
        console.log('Run experiment')
        // startExperiment()
      },
      keywords: ['run', 'execute', 'experiment', 'compute']
    },
    {
      id: 'action-collaborate',
      label: 'Invite Collaborator',
      description: 'Add team members to your research',
      icon: <Users className="w-5 h-5" />,
      category: 'actions',
      action: () => {
        console.log('Invite collaborator')
        // openInviteModal()
      },
      keywords: ['invite', 'share', 'collaborate', 'team']
    },
    {
      id: 'action-code-gen',
      label: 'Generate Code',
      description: 'AI-powered code generation',
      icon: <Code className="w-5 h-5" />,
      category: 'actions',
      action: () => {
        console.log('Generate code')
        // openCodeGen()
      },
      keywords: ['code', 'generate', 'ai', 'programming']
    },
    {
      id: 'action-terminal',
      label: 'Open Terminal',
      description: 'Launch integrated terminal',
      icon: <Terminal className="w-5 h-5" />,
      category: 'actions',
      shortcut: '⌘T',
      action: () => {
        console.log('Open terminal')
        // openTerminal()
      },
      keywords: ['terminal', 'console', 'shell', 'cli']
    },

    // Settings
    {
      id: 'settings-profile',
      label: 'Edit Profile',
      description: 'Update your user profile',
      icon: <Users className="w-5 h-5" />,
      category: 'settings',
      action: () => {
        console.log('Edit profile')
        // router.push('/settings/profile')
      },
      keywords: ['profile', 'user', 'account', 'settings']
    },
    {
      id: 'settings-preferences',
      label: 'Preferences',
      description: 'Customize DARWIN settings',
      icon: <Settings className="w-5 h-5" />,
      category: 'settings',
      shortcut: '⌘,',
      action: () => {
        console.log('Open preferences')
        // router.push('/settings')
      },
      keywords: ['settings', 'preferences', 'config', 'options']
    },
    {
      id: 'settings-theme',
      label: 'Toggle Theme',
      description: 'Switch between light and dark mode',
      icon: <Sparkles className="w-5 h-5" />,
      category: 'settings',
      shortcut: '⌘D',
      action: () => {
        console.log('Toggle theme')
        // toggleTheme()
      },
      keywords: ['theme', 'dark', 'light', 'mode']
    }
  ]

  return (
    <div className="min-h-screen bg-darwin-bg p-8">
      {/* Demo Header */}
      <div className="max-w-4xl mx-auto">
        <div className="glass p-8 rounded-2xl mb-8">
          <div className="flex items-center gap-4 mb-6">
            <div className="w-16 h-16 bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center">
              <Terminal className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-4xl font-bold gradient-text-primary">
                Command Palette
              </h1>
              <p className="text-darwin-text-muted text-lg">
                Press <kbd className="px-2 py-1 bg-darwin-surface rounded text-sm">⌘K</kbd> or <kbd className="px-2 py-1 bg-darwin-surface rounded text-sm">Ctrl+K</kbd> to open
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="font-semibold mb-2">Features</div>
              <ul className="space-y-1 text-sm text-darwin-text-muted">
                <li>✨ Fuzzy search with highlighting</li>
                <li>⚡ Keyboard navigation</li>
                <li>🕐 Recent commands history</li>
                <li>🎨 Categorized commands</li>
                <li>💎 Glass morphism design</li>
              </ul>
            </div>

            <div className="bg-darwin-surface/50 p-4 rounded-xl border border-darwin-border">
              <div className="font-semibold mb-2">Shortcuts</div>
              <ul className="space-y-1 text-sm text-darwin-text-muted">
                <li><kbd className="px-1 bg-darwin-surface rounded text-xs">⌘K</kbd> Open palette</li>
                <li><kbd className="px-1 bg-darwin-surface rounded text-xs">↑↓</kbd> Navigate</li>
                <li><kbd className="px-1 bg-darwin-surface rounded text-xs">↵</kbd> Execute command</li>
                <li><kbd className="px-1 bg-darwin-surface rounded text-xs">Esc</kbd> Close</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Demo Actions */}
        <div className="glass p-8 rounded-2xl">
          <h2 className="text-2xl font-bold mb-4">Try It Out</h2>
          <p className="text-darwin-text-muted mb-6">
            Click the button below or use the keyboard shortcut to open the command palette.
          </p>

          <button
            onClick={commandPalette.open}
            className="w-full px-6 py-4 bg-gradient-primary text-white rounded-xl font-semibold hover:scale-105 transition-transform flex items-center justify-center gap-3 text-lg"
          >
            <Terminal className="w-6 h-6" />
            Open Command Palette
            <kbd className="px-3 py-1 bg-white/20 rounded text-sm">⌘K</kbd>
          </button>

          <div className="mt-8 grid grid-cols-3 gap-4">
            <div className="text-center p-4">
              <div className="text-3xl font-bold text-darwin-primary">{commands.length}</div>
              <div className="text-sm text-darwin-text-muted">Total Commands</div>
            </div>
            <div className="text-center p-4">
              <div className="text-3xl font-bold text-darwin-accent">
                {new Set(commands.map(c => c.category)).size}
              </div>
              <div className="text-sm text-darwin-text-muted">Categories</div>
            </div>
            <div className="text-center p-4">
              <div className="text-3xl font-bold text-darwin-success">
                {commands.filter(c => c.shortcut).length}
              </div>
              <div className="text-sm text-darwin-text-muted">With Shortcuts</div>
            </div>
          </div>
        </div>

        {/* Commands List */}
        <div className="glass p-8 rounded-2xl mt-8">
          <h2 className="text-2xl font-bold mb-4">Available Commands</h2>

          {['navigation', 'research', 'actions', 'data', 'settings'].map(category => {
            const categoryCommands = commands.filter(cmd => cmd.category === category)
            if (categoryCommands.length === 0) return null

            return (
              <div key={category} className="mb-6">
                <div className="font-semibold text-sm text-darwin-text-muted uppercase mb-3">
                  {category}
                </div>
                <div className="space-y-2">
                  {categoryCommands.map(cmd => (
                    <div
                      key={cmd.id}
                      className="flex items-center justify-between p-3 bg-darwin-surface/30 rounded-lg"
                    >
                      <div className="flex items-center gap-3">
                        <div className="text-darwin-primary">{cmd.icon}</div>
                        <div>
                          <div className="font-medium">{cmd.label}</div>
                          {cmd.description && (
                            <div className="text-sm text-darwin-text-muted">
                              {cmd.description}
                            </div>
                          )}
                        </div>
                      </div>
                      {cmd.shortcut && (
                        <kbd className="px-2 py-1 bg-darwin-surface rounded text-xs font-mono">
                          {cmd.shortcut}
                        </kbd>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Command Palette Component */}
      <CommandPalette
        commands={commands}
        {...commandPalette.props}
        onCommandExecute={(cmd) => {
          console.log('Executed command:', cmd.label)
        }}
      />
    </div>
  )
}
