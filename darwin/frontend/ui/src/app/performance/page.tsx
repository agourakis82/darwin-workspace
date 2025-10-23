"use client"

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { 
  Activity, 
  Database, 
  Zap, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  TrendingUp,
  TrendingDown,
  RefreshCw,
  Server,
  Cpu,
  HardDrive,
  Wifi,
  MemoryStick
} from 'lucide-react'

interface PerformanceMetrics {
  timestamp: string
  cpu_percent: number
  memory_percent: number
  memory_used_mb: number
  memory_available_mb: number
  disk_usage_percent: number
  disk_free_gb: number
  network_sent_mb: number
  network_recv_mb: number
  active_connections: number
  active_threads: number
  gc_collections: number
}

interface APIMetrics {
  endpoint: string
  method: string
  total_requests: number
  successful_requests: number
  failed_requests: number
  average_response_time: number
  min_response_time: number
  max_response_time: number
  p95_response_time: number
  p99_response_time: number
  requests_per_second: number
  last_request_time: string
}

interface DatabaseMetrics {
  total_queries: number
  successful_queries: number
  failed_queries: number
  average_query_time: number
  slow_queries: number
  cache_hit_rate: number
  active_connections: number
  connection_pool_size: number
  last_query_time: string
}

interface CacheStats {
  memory_cache: {
    hits: number
    misses: number
    sets: number
    deletes: number
    evictions: number
    total_size: number
    hit_rate: number
  }
  redis_cache: {
    hits: number
    misses: number
    sets: number
    deletes: number
  }
  total_hits: number
  total_misses: number
  overall_hit_rate: number
  active_warming_tasks: number
}

interface PerformanceAlert {
  alert_id: string
  alert_type: string
  severity: string
  message: string
  timestamp: string
  metric_name: string
  metric_value: number
  threshold: number
  resolved: boolean
}

interface PerformanceSummary {
  timestamp: string
  monitoring_active: boolean
  current_metrics: {
    system_metrics: PerformanceMetrics
    api_metrics: Record<string, APIMetrics>
    database_metrics: DatabaseMetrics
    custom_metrics: Record<string, any>
  }
  active_alerts: PerformanceAlert[]
  optimization_analysis: {
    recommendations: Array<{
      type: string
      severity: string
      message: string
      current_value: number
      threshold: number
    }>
    total_recommendations: number
    critical_recommendations: number
    high_recommendations: number
    medium_recommendations: number
    low_recommendations: number
  }
  summary: {
    total_alerts: number
    critical_alerts: number
    high_alerts: number
    recommendations: number
  }
}

export default function PerformanceDashboard() {
  const [performanceData, setPerformanceData] = useState<PerformanceSummary | null>(null)
  const [cacheStats, setCacheStats] = useState<CacheStats | null>(null)
  const [dbStats, setDbStats] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())

  const fetchPerformanceData = async () => {
    try {
      const [summaryRes, cacheRes, dbRes] = await Promise.all([
        fetch('/api/v1/performance/summary'),
        fetch('/api/v1/performance/cache/stats'),
        fetch('/api/v1/performance/database/stats')
      ])

      if (summaryRes.ok) {
        const summaryData = await summaryRes.json()
        setPerformanceData(summaryData)
      }

      if (cacheRes.ok) {
        const cacheData = await cacheRes.json()
        setCacheStats(cacheData)
      }

      if (dbRes.ok) {
        const dbData = await dbRes.json()
        setDbStats(dbData)
      }

      setLastUpdate(new Date())
    } catch (error) {
      console.error('Error fetching performance data:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPerformanceData()
    const interval = setInterval(fetchPerformanceData, 30000) // Update every 30 seconds
    return () => clearInterval(interval)
  }, [])

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'destructive'
      case 'high': return 'destructive'
      case 'medium': return 'default'
      case 'low': return 'secondary'
      default: return 'outline'
    }
  }

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical': return <AlertTriangle className="h-4 w-4" />
      case 'high': return <AlertTriangle className="h-4 w-4" />
      case 'medium': return <Clock className="h-4 w-4" />
      case 'low': return <CheckCircle className="h-4 w-4" />
      default: return <Activity className="h-4 w-4" />
    }
  }

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const formatTime = (time: number) => {
    return `${(time * 1000).toFixed(2)}ms`
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="flex items-center space-x-2">
          <RefreshCw className="h-6 w-6 animate-spin" />
          <span>Loading performance data...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Performance Dashboard</h1>
          <p className="text-muted-foreground">
            Real-time system performance monitoring and optimization
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button onClick={fetchPerformanceData} variant="outline" size="sm">
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <Badge variant={performanceData?.monitoring_active ? "default" : "secondary"}>
            {performanceData?.monitoring_active ? "Monitoring Active" : "Monitoring Inactive"}
          </Badge>
        </div>
      </div>

      {/* Alerts */}
      {performanceData && performanceData.active_alerts.length > 0 && (
        <Alert className="border-destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertTitle>Performance Alerts</AlertTitle>
          <AlertDescription>
            {performanceData.active_alerts.length} active alert(s) detected
          </AlertDescription>
        </Alert>
      )}

      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="system">System Metrics</TabsTrigger>
          <TabsTrigger value="api">API Performance</TabsTrigger>
          <TabsTrigger value="database">Database</TabsTrigger>
          <TabsTrigger value="cache">Cache</TabsTrigger>
          <TabsTrigger value="alerts">Alerts & Recommendations</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* System Health */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">System Health</CardTitle>
                <Server className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {performanceData?.current_metrics.system_metrics ? (
                    performanceData.current_metrics.system_metrics.cpu_percent < 70 ? "Healthy" : "Warning"
                  ) : "Unknown"}
                </div>
                <p className="text-xs text-muted-foreground">
                  CPU: {performanceData?.current_metrics.system_metrics?.cpu_percent.toFixed(1)}%
                </p>
              </CardContent>
            </Card>

            {/* Active Alerts */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Active Alerts</CardTitle>
                <AlertTriangle className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {performanceData?.summary.total_alerts || 0}
                </div>
                <p className="text-xs text-muted-foreground">
                  {performanceData?.summary.critical_alerts || 0} critical
                </p>
              </CardContent>
            </Card>

            {/* Cache Hit Rate */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Cache Hit Rate</CardTitle>
                <Zap className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {((cacheStats?.overall_hit_rate || 0) * 100).toFixed(1)}%
                </div>
                <p className="text-xs text-muted-foreground">
                  {cacheStats?.total_hits || 0} hits
                </p>
              </CardContent>
            </Card>

            {/* Database Performance */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">DB Performance</CardTitle>
                <Database className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {formatTime(performanceData?.current_metrics.database_metrics?.average_query_time || 0)}
                </div>
                <p className="text-xs text-muted-foreground">
                  {performanceData?.current_metrics.database_metrics?.total_queries || 0} queries
                </p>
              </CardContent>
            </Card>
          </div>

          {/* System Metrics Overview */}
          {performanceData?.current_metrics.system_metrics && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <Cpu className="h-5 w-5" />
                    <span>CPU Usage</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Current</span>
                      <span>{performanceData.current_metrics.system_metrics.cpu_percent.toFixed(1)}%</span>
                    </div>
                    <Progress 
                      value={performanceData.current_metrics.system_metrics.cpu_percent} 
                      className="h-2"
                    />
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <MemoryStick className="h-5 w-5" />
                    <span>Memory Usage</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Current</span>
                      <span>{performanceData.current_metrics.system_metrics.memory_percent.toFixed(1)}%</span>
                    </div>
                    <Progress 
                      value={performanceData.current_metrics.system_metrics.memory_percent} 
                      className="h-2"
                    />
                    <div className="text-xs text-muted-foreground">
                      {formatBytes(performanceData.current_metrics.system_metrics.memory_used_mb * 1024 * 1024)} / {formatBytes((performanceData.current_metrics.system_metrics.memory_used_mb + performanceData.current_metrics.system_metrics.memory_available_mb) * 1024 * 1024)}
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <HardDrive className="h-5 w-5" />
                    <span>Disk Usage</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Current</span>
                      <span>{performanceData.current_metrics.system_metrics.disk_usage_percent.toFixed(1)}%</span>
                    </div>
                    <Progress 
                      value={performanceData.current_metrics.system_metrics.disk_usage_percent} 
                      className="h-2"
                    />
                    <div className="text-xs text-muted-foreground">
                      {performanceData.current_metrics.system_metrics.disk_free_gb.toFixed(1)} GB free
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* System Metrics Tab */}
        <TabsContent value="system" className="space-y-4">
          {performanceData?.current_metrics.system_metrics && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle>System Resources</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span>CPU Usage</span>
                      <span>{performanceData.current_metrics.system_metrics.cpu_percent.toFixed(1)}%</span>
                    </div>
                    <Progress value={performanceData.current_metrics.system_metrics.cpu_percent} />
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span>Memory Usage</span>
                      <span>{performanceData.current_metrics.system_metrics.memory_percent.toFixed(1)}%</span>
                    </div>
                    <Progress value={performanceData.current_metrics.system_metrics.memory_percent} />
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span>Disk Usage</span>
                      <span>{performanceData.current_metrics.system_metrics.disk_usage_percent.toFixed(1)}%</span>
                    </div>
                    <Progress value={performanceData.current_metrics.system_metrics.disk_usage_percent} />
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Network & Connections</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Network Sent</div>
                      <div className="text-lg font-semibold">
                        {formatBytes(performanceData.current_metrics.system_metrics.network_sent_mb * 1024 * 1024)}
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Network Received</div>
                      <div className="text-lg font-semibold">
                        {formatBytes(performanceData.current_metrics.system_metrics.network_recv_mb * 1024 * 1024)}
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Active Connections</div>
                      <div className="text-lg font-semibold">
                        {performanceData.current_metrics.system_metrics.active_connections}
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Active Threads</div>
                      <div className="text-lg font-semibold">
                        {performanceData.current_metrics.system_metrics.active_threads}
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* API Performance Tab */}
        <TabsContent value="api" className="space-y-4">
          {performanceData?.current_metrics.api_metrics && Object.keys(performanceData.current_metrics.api_metrics).length > 0 ? (
            <div className="space-y-4">
              {Object.entries(performanceData.current_metrics.api_metrics).map(([endpoint, metrics]) => (
                <Card key={endpoint}>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>{endpoint}</span>
                      <Badge variant="outline">{metrics.method}</Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div>
                        <div className="text-sm text-muted-foreground">Total Requests</div>
                        <div className="text-lg font-semibold">{metrics.total_requests}</div>
                      </div>
                      <div>
                        <div className="text-sm text-muted-foreground">Success Rate</div>
                        <div className="text-lg font-semibold">
                          {((metrics.successful_requests / metrics.total_requests) * 100).toFixed(1)}%
                        </div>
                      </div>
                      <div>
                        <div className="text-sm text-muted-foreground">Avg Response Time</div>
                        <div className="text-lg font-semibold">{formatTime(metrics.average_response_time)}</div>
                      </div>
                      <div>
                        <div className="text-sm text-muted-foreground">Requests/sec</div>
                        <div className="text-lg font-semibold">{metrics.requests_per_second.toFixed(2)}</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="flex items-center justify-center py-8">
                <div className="text-center">
                  <Activity className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground">No API metrics available</p>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Database Tab */}
        <TabsContent value="database" className="space-y-4">
          {performanceData?.current_metrics.database_metrics && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle>Query Performance</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Total Queries</div>
                      <div className="text-lg font-semibold">{performanceData.current_metrics.database_metrics.total_queries}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Success Rate</div>
                      <div className="text-lg font-semibold">
                        {((performanceData.current_metrics.database_metrics.successful_queries / performanceData.current_metrics.database_metrics.total_queries) * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Avg Query Time</div>
                      <div className="text-lg font-semibold">{formatTime(performanceData.current_metrics.database_metrics.average_query_time)}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Slow Queries</div>
                      <div className="text-lg font-semibold">{performanceData.current_metrics.database_metrics.slow_queries}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Connection Pool</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Active Connections</div>
                      <div className="text-lg font-semibold">{performanceData.current_metrics.database_metrics.active_connections}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Pool Size</div>
                      <div className="text-lg font-semibold">{performanceData.current_metrics.database_metrics.connection_pool_size}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Cache Hit Rate</div>
                      <div className="text-lg font-semibold">{(performanceData.current_metrics.database_metrics.cache_hit_rate * 100).toFixed(1)}%</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Failed Queries</div>
                      <div className="text-lg font-semibold">{performanceData.current_metrics.database_metrics.failed_queries}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* Cache Tab */}
        <TabsContent value="cache" className="space-y-4">
          {cacheStats && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader>
                  <CardTitle>Memory Cache</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Hits</div>
                      <div className="text-lg font-semibold">{cacheStats.memory_cache.hits}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Misses</div>
                      <div className="text-lg font-semibold">{cacheStats.memory_cache.misses}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Hit Rate</div>
                      <div className="text-lg font-semibold">{(cacheStats.memory_cache.hit_rate * 100).toFixed(1)}%</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Total Size</div>
                      <div className="text-lg font-semibold">{cacheStats.memory_cache.total_size}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Redis Cache</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Hits</div>
                      <div className="text-lg font-semibold">{cacheStats.redis_cache.hits}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Misses</div>
                      <div className="text-lg font-semibold">{cacheStats.redis_cache.misses}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Sets</div>
                      <div className="text-lg font-semibold">{cacheStats.redis_cache.sets}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Deletes</div>
                      <div className="text-lg font-semibold">{cacheStats.redis_cache.deletes}</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card className="md:col-span-2">
                <CardHeader>
                  <CardTitle>Overall Cache Performance</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-3 gap-4">
                    <div>
                      <div className="text-sm text-muted-foreground">Total Hits</div>
                      <div className="text-2xl font-bold">{cacheStats.total_hits}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Total Misses</div>
                      <div className="text-2xl font-bold">{cacheStats.total_misses}</div>
                    </div>
                    <div>
                      <div className="text-sm text-muted-foreground">Overall Hit Rate</div>
                      <div className="text-2xl font-bold">{(cacheStats.overall_hit_rate * 100).toFixed(1)}%</div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        {/* Alerts & Recommendations Tab */}
        <TabsContent value="alerts" className="space-y-4">
          {/* Active Alerts */}
          {performanceData && performanceData.active_alerts.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <AlertTriangle className="h-5 w-5" />
                  <span>Active Alerts</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {performanceData.active_alerts.map((alert) => (
                    <Alert key={alert.alert_id} className={getSeverityColor(alert.severity) === 'destructive' ? 'border-destructive' : ''}>
                      <div className="flex items-center space-x-2">
                        {getSeverityIcon(alert.severity)}
                        <AlertTitle className="capitalize">{alert.severity} Alert</AlertTitle>
                      </div>
                      <AlertDescription>
                        <div className="space-y-2">
                          <p>{alert.message}</p>
                          <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                            <span>Metric: {alert.metric_name}</span>
                            <span>Value: {alert.metric_value.toFixed(2)}</span>
                            <span>Threshold: {alert.threshold}</span>
                            <span>Time: {new Date(alert.timestamp).toLocaleString()}</span>
                          </div>
                        </div>
                      </AlertDescription>
                    </Alert>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Optimization Recommendations */}
          {performanceData && performanceData.optimization_analysis.recommendations.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <TrendingUp className="h-5 w-5" />
                  <span>Optimization Recommendations</span>
                </CardTitle>
                <CardDescription>
                  {performanceData.optimization_analysis.total_recommendations} recommendations available
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {performanceData.optimization_analysis.recommendations.map((rec, index) => (
                    <div key={index} className="flex items-start space-x-3 p-4 border rounded-lg">
                      <Badge variant={getSeverityColor(rec.severity)} className="mt-1">
                        {rec.severity}
                      </Badge>
                      <div className="flex-1">
                        <p className="font-medium">{rec.message}</p>
                        <div className="text-sm text-muted-foreground mt-1">
                          Current: {rec.current_value.toFixed(2)} | Threshold: {rec.threshold}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {(!performanceData || (performanceData.active_alerts.length === 0 && performanceData.optimization_analysis.recommendations.length === 0)) && (
            <Card>
              <CardContent className="flex items-center justify-center py-8">
                <div className="text-center">
                  <CheckCircle className="h-12 w-12 text-green-500 mx-auto mb-4" />
                  <p className="text-muted-foreground">No active alerts or recommendations</p>
                  <p className="text-sm text-muted-foreground">System is performing optimally</p>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      {/* Footer */}
      <div className="text-center text-sm text-muted-foreground">
        Last updated: {lastUpdate.toLocaleString()}
      </div>
    </div>
  )
}
