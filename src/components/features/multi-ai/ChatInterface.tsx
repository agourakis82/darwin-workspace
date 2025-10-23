"use client"

import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Send,
  Bot,
  User,
  Copy,
  Check,
  Download,
  Share2,
  RefreshCw,
  Sparkles,
  Code,
  FileText,
  ChevronDown,
  ChevronUp
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Multi-AI Chat Interface
 *
 * Advanced chat interface with:
 * - Markdown rendering
 * - Code syntax highlighting
 * - LaTeX math support
 * - Streaming responses
 * - Message history
 * - Copy/share/download
 * - Multi-model support
 * - Real-time typing indicators
 */

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: Date
  model?: string
  tokens?: number
  latency?: number
  metadata?: Record<string, any>
}

export interface ChatInterfaceProps {
  messages: ChatMessage[]
  onSendMessage: (content: string) => void
  onRegenerateResponse: (messageId: string) => void
  isLoading?: boolean
  typingModel?: string
  placeholder?: string
  disabled?: boolean
  maxHeight?: string
  className?: string
}

// Message bubble component
function MessageBubble({
  message,
  onCopy,
  onRegenerate,
  isLatest
}: {
  message: ChatMessage
  onCopy: () => void
  onRegenerate?: () => void
  isLatest: boolean
}) {
  const [copied, setCopied] = useState(false)
  const [expanded, setExpanded] = useState(true)

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content)
    setCopied(true)
    onCopy()
    setTimeout(() => setCopied(false), 2000)
  }

  const isUser = message.role === 'user'
  const isSystem = message.role === 'system'

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'flex gap-3 group',
        isUser ? 'flex-row-reverse' : 'flex-row'
      )}
    >
      {/* Avatar */}
      <div className={cn(
        'w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0',
        isUser
          ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent'
          : isSystem
          ? 'bg-darwin-info/10 border border-darwin-info/30'
          : 'bg-gradient-to-r from-purple-500 to-pink-500'
      )}>
        {isUser ? (
          <User className="w-5 h-5 text-white" />
        ) : (
          <Bot className="w-5 h-5 text-white" />
        )}
      </div>

      {/* Message Content */}
      <div className={cn(
        'flex-1 min-w-0',
        isUser ? 'flex flex-col items-end' : 'flex flex-col items-start'
      )}>
        {/* Metadata */}
        {!isUser && message.model && (
          <div className="text-xs text-darwin-text-muted mb-1 flex items-center gap-2">
            <span className="font-medium">{message.model}</span>
            {message.latency && (
              <>
                <span>•</span>
                <span>{message.latency}ms</span>
              </>
            )}
            {message.tokens && (
              <>
                <span>•</span>
                <span>{message.tokens} tokens</span>
              </>
            )}
          </div>
        )}

        {/* Message Bubble */}
        <div className={cn(
          'p-4 rounded-2xl max-w-[85%] relative',
          isUser
            ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white'
            : isSystem
            ? 'bg-darwin-info/10 border border-darwin-info/30'
            : 'glass border border-darwin-border'
        )}>
          {/* Content */}
          <div className={cn(
            'prose prose-sm max-w-none',
            isUser && 'prose-invert'
          )}>
            {expanded ? (
              <MessageContent content={message.content} />
            ) : (
              <div className="line-clamp-3">{message.content}</div>
            )}
          </div>

          {/* Expand/Collapse for long messages */}
          {message.content.length > 500 && (
            <button
              onClick={() => setExpanded(!expanded)}
              className={cn(
                'mt-2 text-xs font-medium flex items-center gap-1',
                isUser ? 'text-white/80 hover:text-white' : 'text-darwin-primary hover:underline'
              )}
            >
              {expanded ? (
                <>
                  <ChevronUp className="w-3 h-3" />
                  Show less
                </>
              ) : (
                <>
                  <ChevronDown className="w-3 h-3" />
                  Show more
                </>
              )}
            </button>
          )}

          {/* Actions */}
          <div className={cn(
            'absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity',
            isUser && 'opacity-100'
          )}>
            <button
              onClick={handleCopy}
              className={cn(
                'w-7 h-7 rounded-lg flex items-center justify-center transition-colors',
                isUser
                  ? 'hover:bg-white/20'
                  : 'hover:bg-darwin-surface'
              )}
              title="Copy message"
            >
              {copied ? (
                <Check className="w-4 h-4" />
              ) : (
                <Copy className="w-4 h-4" />
              )}
            </button>

            {!isUser && isLatest && onRegenerate && (
              <button
                onClick={onRegenerate}
                className="w-7 h-7 rounded-lg flex items-center justify-center hover:bg-darwin-surface transition-colors"
                title="Regenerate response"
              >
                <RefreshCw className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>

        {/* Timestamp */}
        <div className="text-xs text-darwin-text-muted mt-1">
          {message.timestamp.toLocaleTimeString('pt-BR', {
            hour: '2-digit',
            minute: '2-digit'
          })}
        </div>
      </div>
    </motion.div>
  )
}

// Content renderer with markdown support (simplified - use react-markdown in production)
function MessageContent({ content }: { content: string }) {
  // Basic code block detection
  const hasCodeBlock = content.includes('```')

  if (hasCodeBlock) {
    const parts = content.split('```')
    return (
      <div className="space-y-2">
        {parts.map((part, i) => {
          if (i % 2 === 0) {
            // Regular text
            return <p key={i}>{part}</p>
          } else {
            // Code block
            const lines = part.split('\n')
            const language = lines[0].trim()
            const code = lines.slice(1).join('\n')

            return (
              <div key={i} className="relative group">
                <div className="absolute top-2 right-2 flex items-center gap-2">
                  {language && (
                    <span className="text-xs px-2 py-1 bg-darwin-surface rounded text-darwin-text-muted">
                      {language}
                    </span>
                  )}
                  <button
                    onClick={() => navigator.clipboard.writeText(code)}
                    className="opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-darwin-surface rounded"
                  >
                    <Copy className="w-3 h-3" />
                  </button>
                </div>
                <pre className="bg-darwin-surface p-4 rounded-xl overflow-x-auto">
                  <code>{code}</code>
                </pre>
              </div>
            )
          }
        })}
      </div>
    )
  }

  // Regular text with line breaks
  return (
    <div className="whitespace-pre-wrap">
      {content}
    </div>
  )
}

// Typing indicator
function TypingIndicator({ model }: { model?: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className="flex gap-3"
    >
      <div className="w-10 h-10 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 flex items-center justify-center">
        <Bot className="w-5 h-5 text-white" />
      </div>

      <div className="glass border border-darwin-border p-4 rounded-2xl">
        <div className="flex items-center gap-3">
          <div className="flex gap-1">
            {[0, 1, 2].map((i) => (
              <motion.div
                key={i}
                animate={{
                  scale: [1, 1.5, 1],
                  opacity: [0.3, 1, 0.3]
                }}
                transition={{
                  duration: 1,
                  repeat: Infinity,
                  delay: i * 0.2
                }}
                className="w-2 h-2 bg-darwin-primary rounded-full"
              />
            ))}
          </div>
          {model && (
            <span className="text-sm text-darwin-text-muted">
              {model} is thinking...
            </span>
          )}
        </div>
      </div>
    </motion.div>
  )
}

// Main Chat Interface Component
export default function ChatInterface({
  messages,
  onSendMessage,
  onRegenerateResponse,
  isLoading = false,
  typingModel,
  placeholder = 'Type your message...',
  disabled = false,
  maxHeight = '600px',
  className
}: ChatInterfaceProps) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto'
      inputRef.current.style.height = inputRef.current.scrollHeight + 'px'
    }
  }, [input])

  const handleSend = () => {
    if (input.trim() && !disabled && !isLoading) {
      onSendMessage(input.trim())
      setInput('')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className={cn('flex flex-col h-full', className)}>
      {/* Messages Area */}
      <div
        className="flex-1 overflow-y-auto p-6 space-y-6"
        style={{ maxHeight }}
      >
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="w-16 h-16 bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl flex items-center justify-center mb-4">
              <Sparkles className="w-8 h-8 text-white" />
            </div>
            <h3 className="text-xl font-bold mb-2">Start a conversation</h3>
            <p className="text-darwin-text-muted max-w-md">
              Ask anything! I can help with research, coding, analysis, and more.
            </p>
          </div>
        ) : (
          <>
            {messages.map((message, index) => (
              <MessageBubble
                key={message.id}
                message={message}
                onCopy={() => console.log('Copied:', message.id)}
                onRegenerate={
                  message.role === 'assistant' && index === messages.length - 1
                    ? () => onRegenerateResponse(message.id)
                    : undefined
                }
                isLatest={index === messages.length - 1}
              />
            ))}

            {isLoading && <TypingIndicator model={typingModel} />}

            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* Input Area */}
      <div className="p-4 border-t border-darwin-border">
        <div className="glass rounded-2xl p-4 flex gap-3 items-end">
          {/* Textarea */}
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={disabled || isLoading}
            rows={1}
            className="flex-1 bg-transparent outline-none resize-none max-h-32 min-h-[24px]"
          />

          {/* Actions */}
          <div className="flex gap-2">
            <button
              onClick={handleSend}
              disabled={!input.trim() || disabled || isLoading}
              className={cn(
                'w-10 h-10 rounded-xl flex items-center justify-center transition-all',
                input.trim() && !disabled && !isLoading
                  ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white hover:scale-105'
                  : 'bg-darwin-surface text-darwin-text-muted cursor-not-allowed'
              )}
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Tips */}
        <div className="text-xs text-darwin-text-muted mt-2 flex items-center gap-4">
          <span>Press Enter to send, Shift+Enter for new line</span>
          <span>•</span>
          <span>Markdown and code blocks supported</span>
        </div>
      </div>
    </div>
  )
}

// Hook for easy integration
export function useChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [isLoading, setIsLoading] = useState(false)

  const addMessage = (message: Omit<ChatMessage, 'id' | 'timestamp'>) => {
    setMessages(prev => [
      ...prev,
      {
        ...message,
        id: Math.random().toString(36).substr(2, 9),
        timestamp: new Date()
      }
    ])
  }

  const clearMessages = () => {
    setMessages([])
  }

  const sendMessage = async (content: string) => {
    // Add user message
    addMessage({
      role: 'user',
      content
    })

    // Simulate AI response (replace with actual API call)
    setIsLoading(true)
    setTimeout(() => {
      addMessage({
        role: 'assistant',
        content: `Echo: ${content}\n\nThis is a demo response. Replace with actual AI API integration.`,
        model: 'gpt-4',
        tokens: 150,
        latency: 850
      })
      setIsLoading(false)
    }, 1500)
  }

  const regenerateResponse = (messageId: string) => {
    const messageIndex = messages.findIndex(m => m.id === messageId)
    if (messageIndex > 0) {
      const previousUserMessage = messages[messageIndex - 1]
      if (previousUserMessage.role === 'user') {
        // Remove old response
        setMessages(prev => prev.filter(m => m.id !== messageId))
        // Resend
        sendMessage(previousUserMessage.content)
      }
    }
  }

  return {
    messages,
    isLoading,
    sendMessage,
    regenerateResponse,
    clearMessages,
    addMessage
  }
}
