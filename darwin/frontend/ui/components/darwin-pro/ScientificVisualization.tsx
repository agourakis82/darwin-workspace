"use client"

/**
 * Scientific Visualization Component
 *
 * High-quality charts and 3D visualizations for scientific data
 * Using Recharts for 2D and Three.js concepts for future 3D
 */

import { useMemo } from 'react'
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell
} from 'recharts'

interface NoveltyTrendData {
  timestamp: string
  novelty: number
  domain: string
}

interface PluginPerformanceData {
  plugin: string
  hypotheses: number
  avgNovelty: number
  successRate: number
}

interface DomainCorrelationData {
  domain: string
  connections: number
  avgNovelty: number
  color: string
}

// Custom Tooltip Component
function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload || !payload.length) return null

  return (
    <div className="bg-slate-900/95 backdrop-blur-xl border border-slate-700 rounded-lg p-3 shadow-xl">
      <p className="text-sm font-medium text-slate-300 mb-2">{label}</p>
      {payload.map((entry: any, index: number) => (
        <div key={index} className="flex items-center justify-between space-x-4">
          <span className="text-xs text-slate-400">{entry.name}:</span>
          <span className="text-sm font-mono font-medium" style={{ color: entry.color }}>
            {typeof entry.value === 'number' ? entry.value.toFixed(2) : entry.value}
          </span>
        </div>
      ))}
    </div>
  )
}

// Novelty Score Distribution Chart
export function NoveltyDistributionChart({ data }: { data: NoveltyTrendData[] }) {
  return (
    <div className="bg-slate-900/50 backdrop-blur-xl rounded-xl border border-slate-800 p-6">
      <h3 className="text-lg font-semibold text-white mb-4">Novelty Score Trends</h3>

      <ResponsiveContainer width="100%" height={300}>
        <AreaChart data={data}>
          <defs>
            <linearGradient id="noveltyGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#a855f7" stopOpacity={0.8}/>
              <stop offset="95%" stopColor="#a855f7" stopOpacity={0.1}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          <XAxis
            dataKey="timestamp"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <YAxis
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            domain={[0, 1]}
          />
          <Tooltip content={<CustomTooltip />} />
          <Area
            type="monotone"
            dataKey="novelty"
            stroke="#a855f7"
            strokeWidth={2}
            fillOpacity={1}
            fill="url(#noveltyGradient)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}

// Plugin Performance Comparison
export function PluginPerformanceChart({ data }: { data: PluginPerformanceData[] }) {
  const colors = [
    '#a855f7', // purple
    '#06b6d4', // cyan
    '#10b981', // green
    '#f59e0b', // orange
    '#ef4444', // red
    '#3b82f6', // blue
    '#8b5cf6', // violet
    '#64748b', // slate
  ]

  return (
    <div className="bg-slate-900/50 backdrop-blur-xl rounded-xl border border-slate-800 p-6">
      <h3 className="text-lg font-semibold text-white mb-4">Plugin Performance</h3>

      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          <XAxis
            dataKey="plugin"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            angle={-45}
            textAnchor="end"
            height={100}
          />
          <YAxis
            yAxisId="left"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            domain={[0, 1]}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ paddingTop: '20px' }} />
          <Bar yAxisId="left" dataKey="hypotheses" name="Hypotheses" fill="#a855f7">
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
            ))}
          </Bar>
          <Bar yAxisId="right" dataKey="avgNovelty" name="Avg Novelty" fill="#06b6d4" opacity={0.7} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

// Cross-Domain Correlation Radar
export function CrossDomainRadarChart({ data }: { data: DomainCorrelationData[] }) {
  return (
    <div className="bg-slate-900/50 backdrop-blur-xl rounded-xl border border-slate-800 p-6">
      <h3 className="text-lg font-semibold text-white mb-4">Cross-Domain Connections</h3>

      <ResponsiveContainer width="100%" height={400}>
        <RadarChart data={data}>
          <PolarGrid stroke="#334155" />
          <PolarAngleAxis
            dataKey="domain"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
          />
          <PolarRadiusAxis
            angle={90}
            domain={[0, 'auto']}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
          />
          <Radar
            name="Connections"
            dataKey="connections"
            stroke="#a855f7"
            fill="#a855f7"
            fillOpacity={0.3}
          />
          <Radar
            name="Avg Novelty"
            dataKey="avgNovelty"
            stroke="#06b6d4"
            fill="#06b6d4"
            fillOpacity={0.3}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  )
}

// Hypothesis Scatter Plot (Novelty vs Testability)
interface HypothesisScatterData {
  novelty: number
  testability: number
  domain: string
  hypothesis: string
}

export function HypothesisScatterPlot({ data }: { data: HypothesisScatterData[] }) {
  const domainColors: Record<string, string> = {
    'biomaterials': '#10b981',
    'psychiatry': '#f59e0b',
    'heliobiology': '#06b6d4',
    'complex_systems': '#a855f7',
    'philosophy': '#64748b',
    'internal_medicine': '#ef4444',
    'huggingface': '#fbbf24',
    'meta_discovery': '#ec4899'
  }

  return (
    <div className="bg-slate-900/50 backdrop-blur-xl rounded-xl border border-slate-800 p-6">
      <h3 className="text-lg font-semibold text-white mb-4">
        Hypothesis Quality Matrix
      </h3>

      <ResponsiveContainer width="100%" height={400}>
        <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          <XAxis
            type="number"
            dataKey="novelty"
            name="Novelty Score"
            domain={[0, 1]}
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            label={{ value: 'Novelty Score', position: 'bottom', fill: '#94a3b8' }}
          />
          <YAxis
            type="number"
            dataKey="testability"
            name="Testability"
            domain={[0, 1]}
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            label={{ value: 'Testability', angle: -90, position: 'left', fill: '#94a3b8' }}
          />
          <Tooltip
            content={({ active, payload }) => {
              if (!active || !payload || !payload.length) return null
              const data = payload[0].payload as HypothesisScatterData
              return (
                <div className="bg-slate-900/95 backdrop-blur-xl border border-slate-700 rounded-lg p-3 shadow-xl max-w-xs">
                  <div className="flex items-center space-x-2 mb-2">
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: domainColors[data.domain] || '#64748b' }}
                    />
                    <span className="text-xs font-medium text-slate-300">{data.domain}</span>
                  </div>
                  <div className="space-y-1 mb-2">
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400">Novelty:</span>
                      <span className="text-xs font-mono text-purple-400">{data.novelty.toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400">Testability:</span>
                      <span className="text-xs font-mono text-cyan-400">{data.testability.toFixed(2)}</span>
                    </div>
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed line-clamp-3">
                    {data.hypothesis}
                  </p>
                </div>
              )
            }}
          />
          {Object.keys(domainColors).map((domain) => (
            <Scatter
              key={domain}
              name={domain}
              data={data.filter(d => d.domain === domain)}
              fill={domainColors[domain]}
            />
          ))}
        </ScatterChart>
      </ResponsiveContainer>

      {/* Quality Quadrants Legend */}
      <div className="grid grid-cols-2 gap-3 mt-4">
        <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3">
          <div className="text-xs font-medium text-green-400 mb-1">High Quality</div>
          <div className="text-xs text-slate-400">High novelty + testability</div>
        </div>
        <div className="bg-purple-500/10 border border-purple-500/20 rounded-lg p-3">
          <div className="text-xs font-medium text-purple-400 mb-1">Speculative</div>
          <div className="text-xs text-slate-400">High novelty, low testability</div>
        </div>
        <div className="bg-blue-500/10 border border-blue-500/20 rounded-lg p-3">
          <div className="text-xs font-medium text-blue-400 mb-1">Incremental</div>
          <div className="text-xs text-slate-400">Low novelty, high testability</div>
        </div>
        <div className="bg-slate-500/10 border border-slate-500/20 rounded-lg p-3">
          <div className="text-xs font-medium text-slate-400 mb-1">Needs Work</div>
          <div className="text-xs text-slate-400">Low novelty + testability</div>
        </div>
      </div>
    </div>
  )
}

// Real-time Metrics Dashboard
interface RealtimeMetrics {
  timestamp: string
  cpu: number
  memory: number
  hypothesesPerMin: number
}

export function RealtimeMetricsChart({ data }: { data: RealtimeMetrics[] }) {
  return (
    <div className="bg-slate-900/50 backdrop-blur-xl rounded-xl border border-slate-800 p-6">
      <h3 className="text-lg font-semibold text-white mb-4">System Performance</h3>

      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          <XAxis
            dataKey="timestamp"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
          />
          <YAxis
            yAxisId="left"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="cpu"
            name="CPU %"
            stroke="#a855f7"
            strokeWidth={2}
            dot={false}
          />
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="memory"
            name="Memory %"
            stroke="#06b6d4"
            strokeWidth={2}
            dot={false}
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="hypothesesPerMin"
            name="Hypotheses/min"
            stroke="#10b981"
            strokeWidth={2}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

// Export all components as named exports
export {
  CustomTooltip,
  type NoveltyTrendData,
  type PluginPerformanceData,
  type DomainCorrelationData,
  type HypothesisScatterData,
  type RealtimeMetrics
}
