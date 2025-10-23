"use client"

import React from 'react'
import { motion } from 'framer-motion'
import {
  Brain,
  Zap,
  MessageSquare,
  BarChart3,
  Settings
} from 'lucide-react'
import ChatInterface, { useChatInterface } from '@/components/features/multi-ai/ChatInterface'
import ModelSelector, { useModelSelector, AIModel } from '@/components/features/multi-ai/ModelSelector'
import { cn } from '@/lib/utils'

/**
 * Darwin Multi-AI Hub Page
 *
 * Complete Multi-AI interface with:
 * - Chat with multiple AI models
 * - Model selection and comparison
 * - Performance monitoring
 * - Auto-routing
 */

// Demo models data
const DEMO_MODELS: AIModel[] = [
  {
    id: 'llama3.2',
    name: 'Llama 3.2 70B',
    provider: 'ollama',
    description: 'Meta\'s latest open-source LLM, running locally',
    status: 'online',
    performance: {
      speed: 4,
      quality: 5,
      cost: 1 // Free (local)
    },
    capabilities: ['Chat', 'Code', 'Analysis', 'RAG'],
    contextWindow: 128000,
    maxTokens: 4096,
    recommended: true,
    local: true
  },
  {
    id: 'qwen2.5-72b',
    name: 'Qwen 2.5 72B',
    provider: 'ollama',
    description: 'Alibaba\'s powerful multilingual model',
    status: 'online',
    performance: {
      speed: 4,
      quality: 5,
      cost: 1
    },
    capabilities: ['Chat', 'Code', 'Math', 'Multilingual'],
    contextWindow: 131072,
    maxTokens: 8192,
    local: true
  },
  {
    id: 'gemini-2.5-flash',
    name: 'Gemini 2.5 Flash',
    provider: 'vertex',
    description: 'Google\'s fastest multimodal model',
    status: 'online',
    performance: {
      speed: 5,
      quality: 4,
      cost: 2
    },
    capabilities: ['Chat', 'Vision', 'Audio', 'Video'],
    contextWindow: 1000000,
    maxTokens: 8192
  },
  {
    id: 'gemini-pro',
    name: 'Gemini Pro',
    provider: 'vertex',
    description: 'Google\'s balanced performance model',
    status: 'online',
    performance: {
      speed: 4,
      quality: 5,
      cost: 3
    },
    capabilities: ['Chat', 'Code', 'Analysis', 'Reasoning'],
    contextWindow: 1000000,
    maxTokens: 8192
  },
  {
    id: 'gpt-4-turbo',
    name: 'GPT-4 Turbo',
    provider: 'openai',
    description: 'OpenAI\'s most capable model with vision',
    status: 'offline',
    performance: {
      speed: 3,
      quality: 5,
      cost: 5
    },
    capabilities: ['Chat', 'Code', 'Vision', 'Analysis'],
    contextWindow: 128000,
    maxTokens: 4096
  },
  {
    id: 'claude-3.5-sonnet',
    name: 'Claude 3.5 Sonnet',
    provider: 'anthropic',
    description: 'Anthropic\'s most intelligent model',
    status: 'offline',
    performance: {
      speed: 4,
      quality: 5,
      cost: 4
    },
    capabilities: ['Chat', 'Code', 'Analysis', 'Writing'],
    contextWindow: 200000,
    maxTokens: 8192
  }
]

export default function MultiAIHub() {
  const chat = useChatInterface()
  const modelSelector = useModelSelector(DEMO_MODELS)

  const selectedModelData = modelSelector.models.find(
    m => m.id === modelSelector.selectedModel
  )

  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Title */}
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
                <MessageSquare className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Multi-AI Hub</h1>
                <p className="text-sm text-darwin-text-muted">
                  Chat with multiple AI models
                </p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              <button className="flex items-center gap-2 px-4 py-2 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors">
                <BarChart3 className="w-4 h-4" />
                <span className="text-sm">Benchmarks</span>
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
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Sidebar - Model Selection & Info */}
          <div className="lg:col-span-1 space-y-6">
            {/* Model Selector */}
            <div className="glass p-6 rounded-2xl">
              <h3 className="text-lg font-bold mb-4">Select Model</h3>
              <ModelSelector
                models={modelSelector.models}
                selectedModel={modelSelector.selectedModel}
                onSelectModel={modelSelector.selectModel}
                autoRouting={modelSelector.autoRouting}
                onToggleAutoRouting={modelSelector.toggleAutoRouting}
              />
            </div>

            {/* Current Model Info */}
            {selectedModelData && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass p-6 rounded-2xl"
              >
                <h3 className="text-lg font-bold mb-4">Current Model</h3>

                <div className="space-y-4">
                  {/* Model Stats */}
                  <div className="grid grid-cols-3 gap-3">
                    <div className="text-center p-3 bg-darwin-surface rounded-xl">
                      <Zap className="w-5 h-5 mx-auto mb-1 text-blue-500" />
                      <div className="text-2xl font-bold">{selectedModelData.performance.speed}</div>
                      <div className="text-xs text-darwin-text-muted">Speed</div>
                    </div>

                    <div className="text-center p-3 bg-darwin-surface rounded-xl">
                      <Brain className="w-5 h-5 mx-auto mb-1 text-green-500" />
                      <div className="text-2xl font-bold">{selectedModelData.performance.quality}</div>
                      <div className="text-xs text-darwin-text-muted">Quality</div>
                    </div>

                    <div className="text-center p-3 bg-darwin-surface rounded-xl">
                      <BarChart3 className="w-5 h-5 mx-auto mb-1 text-yellow-500" />
                      <div className="text-2xl font-bold">{selectedModelData.performance.cost}</div>
                      <div className="text-xs text-darwin-text-muted">Cost</div>
                    </div>
                  </div>

                  {/* Model Details */}
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-darwin-text-muted">Context Window</span>
                      <span className="font-semibold">
                        {selectedModelData.contextWindow.toLocaleString()}
                      </span>
                    </div>
                    {selectedModelData.maxTokens && (
                      <div className="flex justify-between">
                        <span className="text-darwin-text-muted">Max Output</span>
                        <span className="font-semibold">
                          {selectedModelData.maxTokens.toLocaleString()}
                        </span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-darwin-text-muted">Status</span>
                      <span className={cn(
                        'font-semibold',
                        selectedModelData.status === 'online'
                          ? 'text-darwin-success'
                          : 'text-darwin-error'
                      )}>
                        {selectedModelData.status}
                      </span>
                    </div>
                  </div>

                  {/* Capabilities */}
                  <div>
                    <div className="text-xs text-darwin-text-muted mb-2">Capabilities</div>
                    <div className="flex flex-wrap gap-2">
                      {selectedModelData.capabilities.map((cap, i) => (
                        <span
                          key={i}
                          className="px-2 py-1 bg-darwin-primary/10 text-darwin-primary text-xs font-medium rounded-lg"
                        >
                          {cap}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Stats */}
            <div className="glass p-6 rounded-2xl">
              <h3 className="text-lg font-bold mb-4">Session Stats</h3>
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-darwin-text-muted">Messages</span>
                  <span className="font-semibold">{chat.messages.length}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-darwin-text-muted">Models</span>
                  <span className="font-semibold">
                    {modelSelector.models.filter(m => m.status === 'online').length} online
                  </span>
                </div>
                {chat.messages.length > 0 && (
                  <button
                    onClick={chat.clearMessages}
                    className="w-full mt-4 px-4 py-2 rounded-xl bg-darwin-error/10 text-darwin-error hover:bg-darwin-error/20 transition-colors text-sm font-medium"
                  >
                    Clear Chat
                  </button>
                )}
              </div>
            </div>
          </div>

          {/* Main Chat Area */}
          <div className="lg:col-span-2">
            <div className="glass rounded-2xl overflow-hidden h-[calc(100vh-12rem)]">
              <ChatInterface
                messages={chat.messages}
                onSendMessage={chat.sendMessage}
                onRegenerateResponse={chat.regenerateResponse}
                isLoading={chat.isLoading}
                typingModel={selectedModelData?.name}
                placeholder={`Message ${selectedModelData?.name || 'AI'}...`}
                disabled={selectedModelData?.status !== 'online'}
                maxHeight="calc(100vh - 20rem)"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
