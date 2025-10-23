"use client"

import React, { useState } from 'react'
import { Users, UserPlus, Edit2, Trash2, Shield, Mail } from 'lucide-react'

interface User {
  id: string
  name: string
  email: string
  role: 'admin' | 'user' | 'viewer'
  status: 'active' | 'inactive'
  lastActive: string
}

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([
    { id: '1', name: 'Dr. Agourakis', email: 'agourakis@darwin.ai', role: 'admin', status: 'active', lastActive: '2 min ago' },
    { id: '2', name: 'Research Team', email: 'research@darwin.ai', role: 'user', status: 'active', lastActive: '15 min ago' },
    { id: '3', name: 'Guest User', email: 'guest@darwin.ai', role: 'viewer', status: 'active', lastActive: '1 hour ago' },
    { id: '4', name: 'Lab Assistant', email: 'lab@darwin.ai', role: 'user', status: 'inactive', lastActive: '2 days ago' }
  ])

  const getRoleBadgeColor = (role: string) => {
    switch (role) {
      case 'admin': return 'bg-purple-500/10 border-purple-500/30 text-purple-500'
      case 'user': return 'bg-blue-500/10 border-blue-500/30 text-blue-500'
      case 'viewer': return 'bg-gray-500/10 border-gray-500/30 text-gray-500'
      default: return 'bg-darwin-border'
    }
  }

  const getStatusColor = (status: string) => {
    return status === 'active'
      ? 'bg-green-500/10 border-green-500/30 text-green-500'
      : 'bg-red-500/10 border-red-500/30 text-red-500'
  }

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-blue-500 rounded-xl flex items-center justify-center">
            <Users className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-bold">User Management</h3>
            <p className="text-sm text-darwin-text-muted">{users.length} total users</p>
          </div>
        </div>
        <button className="px-4 py-2 rounded-xl font-semibold bg-gradient-to-r from-purple-500 to-blue-500 text-white hover:opacity-90 transition-opacity flex items-center gap-2">
          <UserPlus className="w-4 h-4" />
          Add User
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Total Users</div>
          <div className="text-2xl font-bold">{users.length}</div>
        </div>
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Active</div>
          <div className="text-2xl font-bold text-green-500">
            {users.filter(u => u.status === 'active').length}
          </div>
        </div>
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Admins</div>
          <div className="text-2xl font-bold text-purple-500">
            {users.filter(u => u.role === 'admin').length}
          </div>
        </div>
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Viewers</div>
          <div className="text-2xl font-bold">
            {users.filter(u => u.role === 'viewer').length}
          </div>
        </div>
      </div>

      <div className="space-y-3">
        {users.map((user) => (
          <div key={user.id} className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-blue-500 rounded-full flex items-center justify-center text-white font-bold">
                  {user.name.charAt(0)}
                </div>
                <div>
                  <div className="font-semibold flex items-center gap-2">
                    {user.name}
                    {user.role === 'admin' && <Shield className="w-4 h-4 text-purple-500" />}
                  </div>
                  <div className="text-sm text-darwin-text-muted flex items-center gap-1">
                    <Mail className="w-3 h-3" />
                    {user.email}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="text-right text-sm">
                  <div className="text-darwin-text-muted">Last active</div>
                  <div className="font-semibold">{user.lastActive}</div>
                </div>
                <div className={`px-3 py-1 rounded-lg border text-xs font-semibold uppercase ${getRoleBadgeColor(user.role)}`}>
                  {user.role}
                </div>
                <div className={`px-3 py-1 rounded-lg border text-xs font-semibold uppercase ${getStatusColor(user.status)}`}>
                  {user.status}
                </div>
                <div className="flex gap-2">
                  <button className="w-8 h-8 rounded-lg bg-darwin-bg hover:bg-darwin-border transition-colors flex items-center justify-center">
                    <Edit2 className="w-4 h-4" />
                  </button>
                  <button className="w-8 h-8 rounded-lg bg-red-500/10 hover:bg-red-500/20 transition-colors flex items-center justify-center text-red-500">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
