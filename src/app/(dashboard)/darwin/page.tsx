"use client"

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Brain,
  Zap,
  Database,
  Activity,
  TrendingUp,
  Users,
  MessageSquare,
  Target,
  Bell,
  Search,
  Settings,
  BarChart3
} from 'lucide-react'
import MetricsCard, { MetricsCardSkeleton } from '@/components/dashboard/MetricsCard'
import NotificationCenter, { useNotificationCenter } from '@/components/darwin/NotificationCenter'
import CommandPalette, { Command, useCommandPalette } from '@/components/ui/CommandPalette'

/**
 * Darwin Main Dashboard
 *
 * Modern dashboard with:
 * - Real-time metrics
 * - Notification center
 * - Command palette
 * - Quick actions
 * - Recent activity
 * - System status
 */

export default function DarwinDashboard() {
  const [loading, setLoading] = useState(false)
  const notifications = useNotificationCenter()
  const commandPalette = useCommandPalette()

  // Mock metrics (replace with real API calls)
  const metrics = {
    activeAgents: 8,
    totalQueries: 1247,
    avgResponseTime: 0.8,
    successRate: 98.5,
    systemLoad: 45,
    memoryUsage: 67,
    processingTasks: 12,
    completedToday: 89
  }

  // Demo commands
  const commands: Command[] = [
    {
      id: 'nav-research',
      label: 'Open Research',
      description: 'Start a new research session',
      icon: <Brain className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g r',
      action: () => console.log('Navigate to research'),
      keywords: ['research', 'agents', 'ai']
    },
    {
      id: 'nav-chat',
      label: 'Open Chat',
      description: 'Chat with AI agents',
      icon: <MessageSquare className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g c',
      action: () => console.log('Navigate to chat'),
      keywords: ['chat', 'conversation']
    },
    {
      id: 'nav-analytics',
      label: 'View Analytics',
      description: 'View performance analytics',
      icon: <BarChart3 className="w-5 h-5" />,
      category: 'navigation',
      shortcut: 'g a',
      action: () => console.log('Navigate to analytics'),
      keywords: ['analytics', 'charts']
    },
    {
      id: 'action-new-research',
      label: 'New Research',
      description: 'Start new multi-agent research',
      icon: <Brain className="w-5 h-5" />,
      category: 'actions',
      action: () => console.log('New research'),
      keywords: ['new', 'research']
    }
  ]

  // Demo: Add notification
  const addDemoNotification = () => {
    notifications.addNotification({
      type: 'ai',
      priority: 'high',
      title: 'Research Complete',
      message: 'Multi-agent research on biomaterials has completed successfully with 15 new insights.',
      actionUrl: '/research/results',
      actionLabel: 'View Results'
    })
  }

  return (
    <div className="min-h-screen bg-darwin-bg">
      {/* Top Bar */}
      <div className="glass border-b border-darwin-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Logo & Title */}
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-gradient-to-r from-darwin-primary to-darwin-accent rounded-xl flex items-center justify-center">
                <Brain className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold">DARWIN AI</h1>
                <p className="text-sm text-darwin-text-muted">Meta-Research Platform</p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              {/* Search / Command Palette */}
              <button
                onClick={commandPalette.open}
                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors"
              >
                <Search className="w-4 h-4 text-darwin-text-muted" />
                <span className="text-sm text-darwin-text-muted">Search...</span>
                <kbd className="px-2 py-0.5 bg-darwin-surface rounded text-xs">⌘K</kbd>
              </button>

              {/* Notifications */}
              <button
                onClick={notifications.toggle}
                className="relative w-10 h-10 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors flex items-center justify-center"
              >
                <Bell className="w-5 h-5" />
                {notifications.unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-5 h-5 bg-darwin-error text-white text-xs font-bold rounded-full flex items-center justify-center">
                    {notifications.unreadCount}
                  </span>
                )}
              </button>

              {/* Settings */}
              <button className="w-10 h-10 rounded-xl bg-darwin-surface/50 hover:bg-darwin-surface border border-darwin-border transition-colors flex items-center justify-center">
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Welcome Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass p-8 rounded-2xl mb-8"
        >
          <h2 className="text-3xl font-bold gradient-text-primary mb-2">
            Welcome back! 👋
          </h2>
          <p className="text-darwin-text-muted text-lg">
            Your research platform is running smoothly. Here's what's happening today.
          </p>
        </motion.div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <MetricsCard
            title="Active Agents"
            value={metrics.activeAgents}
            icon={Users}
            status="success"
            trend={{
              value: 12.5,
              direction: 'up',
              period: 'vs last week'
            }}
            description="AI agents running"
          />

          <MetricsCard
            title="Total Queries"
            value={metrics.totalQueries}
            icon={Database}
            status="info"
            trend={{
              value: 8.3,
              direction: 'up',
              period: 'vs yesterday'
            }}
            description="Processed today"
          />

          <MetricsCard
            title="Response Time"
            value={metrics.avgResponseTime}
            unit="s"
            icon={Zap}
            status="success"
            trend={{
              value: -15.2,
              direction: 'down',
              period: 'improvement'
            }}
            description="Average latency"
          />

          <MetricsCard
            title="Success Rate"
            value={metrics.successRate}
            unit="%"
            icon={Target}
            status="success"
            trend={{
              value: 2.1,
              direction: 'up',
              period: 'this month'
            }}
            description="Query success"
          />
        </div>

        {/* Quick Actions */}
        <div className="glass p-6 rounded-2xl mb-8">
          <h3 className="text-xl font-bold mb-4">Quick Actions</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => {
                addDemoNotification()
              }}
              className="p-4 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:scale-105 transition-transform text-left"
            >
              <Brain className="w-8 h-8 mb-3" />
              <div className="font-semibold mb-1">Start Research</div>
              <div className="text-sm opacity-90">Launch multi-agent research</div>
            </button>

            <button className="p-4 rounded-xl bg-gradient-to-r from-blue-500 to-cyan-500 text-white hover:scale-105 transition-transform text-left">
              <MessageSquare className="w-8 h-8 mb-3" />
              <div className="font-semibold mb-1">Open Chat</div>
              <div className="text-sm opacity-90">Chat with AI agents</div>
            </button>

            <button className="p-4 rounded-xl bg-gradient-to-r from-green-500 to-emerald-500 text-white hover:scale-105 transition-transform text-left">
              <TrendingUp className="w-8 h-8 mb-3" />
              <div className="font-semibold mb-1">View Analytics</div>
              <div className="text-sm opacity-90">Check performance metrics</div>
            </button>
          </div>
        </div>

        {/* System Status */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="glass p-6 rounded-2xl">
            <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
              <Activity className="w-6 h-6 text-darwin-primary" />
              System Status
            </h3>
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span>CPU Usage</span>
                  <span className="font-semibold">{metrics.systemLoad}%</span>
                </div>
                <div className="w-full h-2 bg-darwin-surface rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${metrics.systemLoad}%` }}
                    className="h-full bg-gradient-to-r from-blue-500 to-cyan-500"
                  />
                </div>
              </div>

              <div>
                <div className="flex justify-between text-sm mb-2">
                  <span>Memory Usage</span>
                  <span className="font-semibold">{metrics.memoryUsage}%</span>
                </div>
                <div className="w-full h-2 bg-darwin-surface rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${metrics.memoryUsage}%` }}
                    className="h-full bg-gradient-to-r from-green-500 to-emerald-500"
                  />
                </div>
              </div>

              <div className="pt-2 border-t border-darwin-border">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-darwin-text-muted">Status</span>
                  <span className="px-3 py-1 bg-darwin-success/10 text-darwin-success rounded-full text-xs font-semibold">
                    ● Online
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="glass p-6 rounded-2xl">
            <h3 className="text-xl font-bold mb-4">Recent Activity</h3>
            <div className="space-y-3">
              {[
                { action: 'Research completed', time: '2 min ago', status: 'success' },
                { action: 'New agent started', time: '5 min ago', status: 'info' },
                { action: 'Query processed', time: '8 min ago', status: 'success' },
                { action: 'System backup', time: '15 min ago', status: 'info' }
              ].map((activity, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.1 }}
                  className="flex items-center gap-3 p-3 rounded-lg bg-darwin-surface/30"
                >
                  <div className={`w-2 h-2 rounded-full ${
                    activity.status === 'success' ? 'bg-darwin-success' : 'bg-darwin-info'
                  }`} />
                  <div className="flex-1">
                    <div className="font-medium text-sm">{activity.action}</div>
                  </div>
                  <span className="text-xs text-darwin-text-muted">{activity.time}</span>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Notification Center */}
      <NotificationCenter
        isOpen={notifications.isOpen}
        onClose={notifications.close}
        notifications={notifications.notifications}
        onMarkAsRead={notifications.markAsRead}
        onMarkAllAsRead={notifications.markAllAsRead}
        onDelete={notifications.deleteNotification}
        onClearAll={notifications.clearAll}
      />

      {/* Command Palette */}
      <CommandPalette
        commands={commands}
        {...commandPalette.props}
      />
    </div>
  )
}
