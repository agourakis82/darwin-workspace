"use client"

import React, { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Menu, X, Home, Puzzle, Zap, Shield, Search,
  MessageSquare, BookOpen, TrendingUp, Activity
} from 'lucide-react'
import { cn } from '@/lib/utils'

const NAV_ITEMS = [
  { icon: Home, label: 'Dashboard', href: '/darwin' },
  { icon: Puzzle, label: 'Plugins', href: '/plugins' },
  { icon: MessageSquare, label: 'Multi-AI', href: '/multi-ai' },
  { icon: Search, label: 'RAG+', href: '/rag-plus' },
  { icon: BookOpen, label: 'Knowledge Graph', href: '/knowledge-graph' },
  { icon: TrendingUp, label: 'Benchmarks', href: '/benchmarks' },
  { icon: Zap, label: 'Performance', href: '/performance' },
  { icon: Shield, label: 'Admin', href: '/admin' }
]

export default function MobileNav() {
  const [isOpen, setIsOpen] = useState(false)
  const pathname = usePathname()

  return (
    <>
      {/* Mobile Menu Button - Only visible on mobile */}
      <button
        onClick={() => setIsOpen(true)}
        className="lg:hidden fixed bottom-6 right-6 z-50 w-14 h-14 bg-gradient-to-r from-darwin-primary to-darwin-accent rounded-full flex items-center justify-center shadow-2xl hover:scale-110 transition-transform"
        aria-label="Open menu"
      >
        <Menu className="w-6 h-6 text-white" />
      </button>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setIsOpen(false)}
              className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 lg:hidden"
            />

            {/* Drawer */}
            <motion.div
              initial={{ x: '100%' }}
              animate={{ x: 0 }}
              exit={{ x: '100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="fixed right-0 top-0 bottom-0 w-80 bg-darwin-bg border-l border-darwin-border z-50 lg:hidden overflow-y-auto"
            >
              {/* Header */}
              <div className="p-6 border-b border-darwin-border">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-xl font-bold">Darwin Platform</h2>
                  <button
                    onClick={() => setIsOpen(false)}
                    className="w-10 h-10 rounded-xl bg-darwin-surface hover:bg-darwin-surface/70 transition-colors flex items-center justify-center"
                    aria-label="Close menu"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
                <p className="text-sm text-darwin-text-muted">
                  Advanced Research & Discovery Platform
                </p>
              </div>

              {/* Navigation Items */}
              <nav className="p-4 space-y-2">
                {NAV_ITEMS.map((item) => {
                  const Icon = item.icon
                  const isActive = pathname === item.href

                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setIsOpen(false)}
                      className={cn(
                        'flex items-center gap-3 px-4 py-3 rounded-xl transition-all',
                        isActive
                          ? 'bg-gradient-to-r from-darwin-primary to-darwin-accent text-white shadow-lg'
                          : 'hover:bg-darwin-surface'
                      )}
                    >
                      <Icon className="w-5 h-5" />
                      <span className="font-semibold">{item.label}</span>
                      {isActive && (
                        <motion.div
                          layoutId="activeIndicator"
                          className="ml-auto w-2 h-2 bg-white rounded-full"
                        />
                      )}
                    </Link>
                  )
                })}
              </nav>

              {/* Footer */}
              <div className="absolute bottom-0 left-0 right-0 p-6 border-t border-darwin-border bg-darwin-bg">
                <div className="flex items-center justify-between text-sm text-darwin-text-muted">
                  <span>Darwin v2.0</span>
                  <Activity className="w-4 h-4 text-green-500 animate-pulse" />
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  )
}
