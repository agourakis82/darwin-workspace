"use client"

import React from 'react'
import { motion } from 'framer-motion'
import { Shield, Users, Activity, Download, GitBranch } from 'lucide-react'
import UserManagement from '@/components/features/admin/UserManagement'
import SystemHealth from '@/components/features/monitoring/SystemHealth'
import ExportTools from '@/components/features/export/ExportTools'
import PipelineStatus from '@/components/features/data-pipeline/PipelineStatus'

/**
 * Admin Dashboard
 *
 * Comprehensive system administration and monitoring:
 * - User management with role-based access control
 * - System health monitoring (all services)
 * - Data export tools (JSON, CSV, PDF, PNG)
 * - Data pipeline status and controls
 * - API key management
 * - Usage analytics
 */

export default function AdminPage() {
  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center">
                <Shield className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">Admin Dashboard</h1>
                <p className="text-sm text-darwin-text-muted">
                  System administration and monitoring
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="px-4 py-2 bg-purple-500/10 border border-purple-500/30 rounded-xl">
                <div className="flex items-center gap-2 text-purple-500">
                  <Shield className="w-4 h-4" />
                  <span className="text-sm font-semibold">Admin Access</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass p-4 rounded-xl"
          >
            <div className="flex items-center gap-3 mb-2">
              <Users className="w-5 h-5 text-purple-500" />
              <span className="text-darwin-text-muted text-sm">Total Users</span>
            </div>
            <div className="text-2xl font-bold">4</div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass p-4 rounded-xl"
          >
            <div className="flex items-center gap-3 mb-2">
              <Activity className="w-5 h-5 text-green-500" />
              <span className="text-darwin-text-muted text-sm">Services Online</span>
            </div>
            <div className="text-2xl font-bold text-green-500">5/6</div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="glass p-4 rounded-xl"
          >
            <div className="flex items-center gap-3 mb-2">
              <Download className="w-5 h-5 text-blue-500" />
              <span className="text-darwin-text-muted text-sm">Exports Today</span>
            </div>
            <div className="text-2xl font-bold">23</div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass p-4 rounded-xl"
          >
            <div className="flex items-center gap-3 mb-2">
              <GitBranch className="w-5 h-5 text-cyan-500" />
              <span className="text-darwin-text-muted text-sm">Pipeline Runs</span>
            </div>
            <div className="text-2xl font-bold">128</div>
          </motion.div>
        </div>

        {/* Main Sections */}
        <div className="space-y-8">
          {/* User Management */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <UserManagement />
          </motion.div>

          {/* System Health */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <SystemHealth />
          </motion.div>

          {/* Two Column Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Export Tools */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.6 }}
            >
              <ExportTools />
            </motion.div>

            {/* Pipeline Status */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.6 }}
            >
              <PipelineStatus />
            </motion.div>
          </div>
        </div>

        {/* Footer Note */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="mt-8 p-4 glass rounded-xl text-center text-sm text-darwin-text-muted"
        >
          Admin dashboard • All times in UTC • Real-time monitoring active
        </motion.div>
      </div>
    </div>
  )
}
