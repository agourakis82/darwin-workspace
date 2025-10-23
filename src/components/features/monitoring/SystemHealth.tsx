"use client"

import React, { useState, useEffect } from 'react'
import { Activity, CheckCircle2, AlertTriangle, XCircle, Server, Database, Wifi } from 'lucide-react'

interface ServiceStatus {
  name: string
  status: 'online' | 'degraded' | 'offline'
  uptime: string
  latency: number
  icon: any
}

export default function SystemHealth() {
  const [services, setServices] = useState<ServiceStatus[]>([
    { name: 'API Server', status: 'online', uptime: '99.9%', latency: 45, icon: Server },
    { name: 'Database', status: 'online', uptime: '99.8%', latency: 12, icon: Database },
    { name: 'Ollama', status: 'online', uptime: '98.5%', latency: 234, icon: Activity },
    { name: 'ChromaDB', status: 'online', uptime: '99.2%', latency: 67, icon: Database },
    { name: 'Vertex AI', status: 'online', uptime: '99.9%', latency: 189, icon: Wifi },
    { name: 'Redis Cache', status: 'degraded', uptime: '95.3%', latency: 890, icon: Database }
  ])

  useEffect(() => {
    const interval = setInterval(() => {
      setServices(prev => prev.map(service => ({
        ...service,
        latency: Math.max(10, service.latency + (Math.random() - 0.5) * 50)
      })))
    }, 3000)

    return () => clearInterval(interval)
  }, [])

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'online': return <CheckCircle2 className="w-5 h-5 text-green-500" />
      case 'degraded': return <AlertTriangle className="w-5 h-5 text-yellow-500" />
      case 'offline': return <XCircle className="w-5 h-5 text-red-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'online': return 'bg-green-500/10 border-green-500/30 text-green-500'
      case 'degraded': return 'bg-yellow-500/10 border-yellow-500/30 text-yellow-500'
      case 'offline': return 'bg-red-500/10 border-red-500/30 text-red-500'
    }
  }

  const onlineCount = services.filter(s => s.status === 'online').length
  const overallStatus = onlineCount === services.length ? 'All Systems Operational' :
                        onlineCount > services.length / 2 ? 'Partial Outage' :
                        'Major Outage'

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl flex items-center justify-center">
          <Activity className="w-6 h-6 text-white" />
        </div>
        <div>
          <h3 className="text-lg font-bold">System Health</h3>
          <p className="text-sm text-darwin-text-muted">{overallStatus}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Services Online</div>
          <div className="text-2xl font-bold text-green-500">{onlineCount}/{services.length}</div>
        </div>
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Avg Uptime</div>
          <div className="text-2xl font-bold">98.7%</div>
        </div>
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <div className="text-darwin-text-muted text-sm mb-1">Avg Latency</div>
          <div className="text-2xl font-bold">{Math.round(services.reduce((sum, s) => sum + s.latency, 0) / services.length)}ms</div>
        </div>
      </div>

      <div className="space-y-3">
        {services.map((service, i) => {
          const Icon = service.icon
          return (
            <div key={i} className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Icon className="w-5 h-5 text-darwin-text-muted" />
                  <span className="font-semibold">{service.name}</span>
                  {getStatusIcon(service.status)}
                </div>
                <div className="flex items-center gap-4">
                  <div className="text-right">
                    <div className="text-sm text-darwin-text-muted">Uptime</div>
                    <div className="font-semibold">{service.uptime}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-darwin-text-muted">Latency</div>
                    <div className="font-semibold">{Math.round(service.latency)}ms</div>
                  </div>
                  <div className={`px-3 py-1 rounded-lg border text-xs font-semibold uppercase ${getStatusColor(service.status)}`}>
                    {service.status}
                  </div>
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
