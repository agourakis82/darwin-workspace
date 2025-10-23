"use client"

import React from 'react'
import { Search, Home, ArrowLeft } from 'lucide-react'
import { motion } from 'framer-motion'
import Link from 'next/link'

export default function NotFound() {
  return (
    <div className="min-h-screen bg-darwin-bg flex items-center justify-center p-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass p-8 rounded-2xl max-w-lg w-full text-center"
      >
        <div className="w-20 h-20 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center mx-auto mb-6">
          <Search className="w-10 h-10 text-white" />
        </div>

        <h1 className="text-6xl font-bold mb-4">404</h1>
        <h2 className="text-2xl font-bold mb-2">Page Not Found</h2>
        <p className="text-darwin-text-muted mb-8">
          The page you're looking for doesn't exist or has been moved.
        </p>

        <div className="flex flex-col sm:flex-row gap-3">
          <Link
            href="/"
            className="flex-1 px-6 py-3 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:opacity-90 transition-opacity font-semibold flex items-center justify-center gap-2"
          >
            <Home className="w-4 h-4" />
            Go Home
          </Link>
          <button
            onClick={() => window.history.back()}
            className="flex-1 px-6 py-3 rounded-xl bg-darwin-surface hover:bg-darwin-surface/70 transition-colors font-semibold flex items-center justify-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            Go Back
          </button>
        </div>

        <div className="mt-8 pt-6 border-t border-darwin-border">
          <p className="text-sm text-darwin-text-muted mb-3">Popular pages:</p>
          <div className="flex flex-wrap gap-2 justify-center">
            {[
              { name: 'Dashboard', href: '/darwin' },
              { name: 'Plugins', href: '/plugins' },
              { name: 'RAG+', href: '/rag-plus' },
              { name: 'Multi-AI', href: '/multi-ai' }
            ].map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="px-3 py-1 rounded-lg bg-darwin-surface hover:bg-darwin-primary hover:text-white transition-colors text-sm"
              >
                {link.name}
              </Link>
            ))}
          </div>
        </div>
      </motion.div>
    </div>
  )
}
