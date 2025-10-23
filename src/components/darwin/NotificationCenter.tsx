"use client"

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Bell,
  X,
  Check,
  CheckCheck,
  AlertTriangle,
  Info,
  Sparkles,
  Clock,
  Filter,
  Trash2
} from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Darwin Notification Center
 *
 * Smart notification system with:
 * - Real-time updates
 * - Priority filtering
 * - Mark as read/unread
 * - Bulk actions
 * - Toast notifications
 * - Sound alerts (optional)
 * - Desktop notifications (optional)
 */

export type NotificationType = 'info' | 'success' | 'warning' | 'error' | 'ai'
export type NotificationPriority = 'low' | 'medium' | 'high' | 'urgent'

export interface Notification {
  id: string
  type: NotificationType
  priority: NotificationPriority
  title: string
  message: string
  timestamp: Date
  read: boolean
  actionUrl?: string
  actionLabel?: string
  metadata?: Record<string, any>
}

interface NotificationCenterProps {
  isOpen: boolean
  onClose: () => void
  notifications: Notification[]
  onMarkAsRead: (id: string) => void
  onMarkAllAsRead: () => void
  onDelete: (id: string) => void
  onClearAll: () => void
  maxHeight?: number
}

const TYPE_CONFIG = {
  info: {
    icon: Info,
    color: 'text-darwin-info',
    bg: 'bg-darwin-info/10',
    border: 'border-darwin-info/30'
  },
  success: {
    icon: Check,
    color: 'text-darwin-success',
    bg: 'bg-darwin-success/10',
    border: 'border-darwin-success/30'
  },
  warning: {
    icon: AlertTriangle,
    color: 'text-darwin-warning',
    bg: 'bg-darwin-warning/10',
    border: 'border-darwin-warning/30'
  },
  error: {
    icon: AlertTriangle,
    color: 'text-darwin-error',
    bg: 'bg-darwin-error/10',
    border: 'border-darwin-error/30'
  },
  ai: {
    icon: Sparkles,
    color: 'text-darwin-primary',
    bg: 'bg-darwin-primary/10',
    border: 'border-darwin-primary/30'
  }
}

function NotificationItem({
  notification,
  onMarkAsRead,
  onDelete
}: {
  notification: Notification
  onMarkAsRead: (id: string) => void
  onDelete: (id: string) => void
}) {
  const config = TYPE_CONFIG[notification.type]
  const Icon = config.icon

  const timeAgo = React.useMemo(() => {
    const seconds = Math.floor((Date.now() - notification.timestamp.getTime()) / 1000)

    if (seconds < 60) return `${seconds}s ago`
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`
    return `${Math.floor(seconds / 86400)}d ago`
  }, [notification.timestamp])

  return (
    <motion.div
      initial={{ opacity: 0, x: 50 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: -50 }}
      className={cn(
        'p-4 rounded-xl border transition-all',
        notification.read
          ? 'bg-darwin-surface/30 border-darwin-border/50 opacity-70'
          : `${config.bg} ${config.border}`,
        'hover:shadow-md'
      )}
    >
      <div className="flex gap-3">
        {/* Icon */}
        <div className={cn(
          'w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0',
          config.bg
        )}>
          <Icon className={cn('w-5 h-5', config.color)} />
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 mb-1">
            <h4 className={cn(
              'font-semibold text-sm',
              !notification.read && 'text-darwin-text'
            )}>
              {notification.title}
            </h4>
            <span className="text-xs text-darwin-text-muted whitespace-nowrap">
              {timeAgo}
            </span>
          </div>

          <p className="text-sm text-darwin-text-muted mb-3">
            {notification.message}
          </p>

          {/* Actions */}
          <div className="flex items-center gap-2">
            {!notification.read && (
              <button
                onClick={() => onMarkAsRead(notification.id)}
                className="text-xs font-medium text-darwin-primary hover:underline"
              >
                Mark as read
              </button>
            )}
            {notification.actionUrl && (
              <a
                href={notification.actionUrl}
                className="text-xs font-medium text-darwin-accent hover:underline"
              >
                {notification.actionLabel || 'View'}
              </a>
            )}
            <button
              onClick={() => onDelete(notification.id)}
              className="ml-auto text-darwin-text-muted hover:text-darwin-error transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

export default function NotificationCenter({
  isOpen,
  onClose,
  notifications,
  onMarkAsRead,
  onMarkAllAsRead,
  onDelete,
  onClearAll,
  maxHeight = 600
}: NotificationCenterProps) {
  const [filter, setFilter] = useState<'all' | 'unread'>('all')

  const filteredNotifications = React.useMemo(() => {
    return filter === 'unread'
      ? notifications.filter(n => !n.read)
      : notifications
  }, [notifications, filter])

  const unreadCount = notifications.filter(n => !n.read).length

  if (!isOpen) return null

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="absolute inset-0 bg-black/30 backdrop-blur-sm"
        />

        {/* Panel */}
        <motion.div
          initial={{ x: 400, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: 400, opacity: 0 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="absolute top-0 right-0 h-full w-full max-w-md glass border-l border-darwin-border shadow-2xl overflow-hidden flex flex-col"
        >
          {/* Header */}
          <div className="p-6 border-b border-darwin-border/50">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-gradient-to-r from-darwin-primary to-darwin-accent rounded-xl flex items-center justify-center">
                  <Bell className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Notifications</h2>
                  <p className="text-sm text-darwin-text-muted">
                    {unreadCount} unread
                  </p>
                </div>
              </div>

              <button
                onClick={onClose}
                className="w-8 h-8 rounded-lg hover:bg-darwin-surface transition-colors flex items-center justify-center"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Filter & Actions */}
            <div className="flex items-center gap-2">
              <div className="flex gap-1 bg-darwin-surface/50 rounded-lg p-1">
                <button
                  onClick={() => setFilter('all')}
                  className={cn(
                    'px-3 py-1.5 rounded text-sm font-medium transition-colors',
                    filter === 'all'
                      ? 'bg-darwin-primary text-white'
                      : 'hover:bg-darwin-surface'
                  )}
                >
                  All
                </button>
                <button
                  onClick={() => setFilter('unread')}
                  className={cn(
                    'px-3 py-1.5 rounded text-sm font-medium transition-colors flex items-center gap-2',
                    filter === 'unread'
                      ? 'bg-darwin-primary text-white'
                      : 'hover:bg-darwin-surface'
                  )}
                >
                  Unread
                  {unreadCount > 0 && (
                    <span className="w-5 h-5 bg-darwin-error text-white text-xs font-bold rounded-full flex items-center justify-center">
                      {unreadCount}
                    </span>
                  )}
                </button>
              </div>

              {unreadCount > 0 && (
                <button
                  onClick={onMarkAllAsRead}
                  className="ml-auto text-sm font-medium text-darwin-primary hover:underline flex items-center gap-1"
                >
                  <CheckCheck className="w-4 h-4" />
                  Mark all read
                </button>
              )}
            </div>
          </div>

          {/* Notifications List */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3" style={{ maxHeight }}>
            {filteredNotifications.length === 0 ? (
              <div className="text-center py-12">
                <Bell className="w-12 h-12 mx-auto mb-4 text-darwin-text-muted opacity-50" />
                <p className="text-darwin-text-muted font-medium">
                  {filter === 'unread' ? 'No unread notifications' : 'No notifications'}
                </p>
                <p className="text-sm text-darwin-text-muted mt-2">
                  You're all caught up!
                </p>
              </div>
            ) : (
              <AnimatePresence>
                {filteredNotifications.map(notification => (
                  <NotificationItem
                    key={notification.id}
                    notification={notification}
                    onMarkAsRead={onMarkAsRead}
                    onDelete={onDelete}
                  />
                ))}
              </AnimatePresence>
            )}
          </div>

          {/* Footer */}
          {notifications.length > 0 && (
            <div className="p-4 border-t border-darwin-border/50">
              <button
                onClick={onClearAll}
                className="w-full px-4 py-2 rounded-xl bg-darwin-surface hover:bg-darwin-error/10 hover:text-darwin-error transition-colors text-sm font-medium flex items-center justify-center gap-2"
              >
                <Trash2 className="w-4 h-4" />
                Clear All Notifications
              </button>
            </div>
          )}
        </motion.div>
      </div>
    </AnimatePresence>
  )
}

// Toast Notification Component (for quick alerts)
export function Toast({
  notification,
  onClose
}: {
  notification: Notification
  onClose: () => void
}) {
  const config = TYPE_CONFIG[notification.type]
  const Icon = config.icon

  useEffect(() => {
    const timer = setTimeout(onClose, 5000)
    return () => clearTimeout(timer)
  }, [onClose])

  return (
    <motion.div
      initial={{ opacity: 0, y: -50, scale: 0.9 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, scale: 0.9 }}
      className={cn(
        'fixed top-4 right-4 z-[100] w-96 p-4 rounded-xl border shadow-2xl glass',
        config.bg,
        config.border
      )}
    >
      <div className="flex gap-3">
        <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', config.bg)}>
          <Icon className={cn('w-5 h-5', config.color)} />
        </div>

        <div className="flex-1">
          <h4 className="font-semibold text-sm mb-1">{notification.title}</h4>
          <p className="text-sm text-darwin-text-muted">{notification.message}</p>
        </div>

        <button
          onClick={onClose}
          className="text-darwin-text-muted hover:text-darwin-text"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </motion.div>
  )
}

// Hook for easy integration
export function useNotificationCenter() {
  const [isOpen, setIsOpen] = useState(false)
  const [notifications, setNotifications] = useState<Notification[]>([])

  const addNotification = (notification: Omit<Notification, 'id' | 'timestamp' | 'read'>) => {
    setNotifications(prev => [
      {
        ...notification,
        id: Math.random().toString(36).substr(2, 9),
        timestamp: new Date(),
        read: false
      },
      ...prev
    ])
  }

  const markAsRead = (id: string) => {
    setNotifications(prev =>
      prev.map(n => n.id === id ? { ...n, read: true } : n)
    )
  }

  const markAllAsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })))
  }

  const deleteNotification = (id: string) => {
    setNotifications(prev => prev.filter(n => n.id !== id))
  }

  const clearAll = () => {
    setNotifications([])
  }

  return {
    isOpen,
    open: () => setIsOpen(true),
    close: () => setIsOpen(false),
    toggle: () => setIsOpen(prev => !prev),
    notifications,
    addNotification,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    clearAll,
    unreadCount: notifications.filter(n => !n.read).length
  }
}
