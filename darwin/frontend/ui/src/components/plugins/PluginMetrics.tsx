"use client";

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { 
  Activity, 
  TrendingUp, 
  TrendingDown, 
  Clock, 
  Zap, 
  AlertTriangle,
  CheckCircle,
  XCircle,
  RefreshCw
} from "lucide-react";
import Plot from 'react-plotly.js';

interface MetricData {
  timestamp: Date;
  value: number;
  label?: string;
}

interface PluginMetrics {
  pluginId: string;
  pluginName: string;
  status: 'active' | 'inactive' | 'error' | 'loading';
  uptime: number; // in seconds
  totalRequests: number;
  successfulRequests: number;
  failedRequests: number;
  avgResponseTime: number; // in ms
  cpuUsage: number; // percentage
  memoryUsage: number; // percentage
  lastActivity: Date;
  metrics: {
    requests: MetricData[];
    responseTime: MetricData[];
    errors: MetricData[];
    cpu: MetricData[];
    memory: MetricData[];
  };
}

interface PluginMetricsProps {
  pluginId: string;
  refreshInterval?: number; // in milliseconds
  showDetails?: boolean;
  className?: string;
}

const PluginMetrics: React.FC<PluginMetricsProps> = ({
  pluginId,
  refreshInterval = 30000, // 30 seconds
  showDetails = true,
  className = ""
}) => {
  const [metrics, setMetrics] = useState<PluginMetrics | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date());

  // Fetch metrics data
  const fetchMetrics = async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      // Mock API call - replace with actual API endpoint
      const response = await fetch(`/api/plugins/${pluginId}/metrics`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch metrics: ${response.statusText}`);
      }
      
      const data = await response.json();
      setMetrics(data);
      setLastRefresh(new Date());
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch metrics');
      console.error('Error fetching plugin metrics:', err);
    } finally {
      setIsLoading(false);
    }
  };

  // Auto-refresh metrics
  useEffect(() => {
    fetchMetrics();
    
    const interval = setInterval(fetchMetrics, refreshInterval);
    return () => clearInterval(interval);
  }, [pluginId, refreshInterval]);

  // Format uptime
  const formatUptime = (seconds: number) => {
    const days = Math.floor(seconds / 86400);
    const hours = Math.floor((seconds % 86400) / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    
    if (days > 0) return `${days}d ${hours}h ${minutes}m`;
    if (hours > 0) return `${hours}h ${minutes}m`;
    return `${minutes}m`;
  };

  // Calculate success rate
  const getSuccessRate = () => {
    if (!metrics || metrics.totalRequests === 0) return 0;
    return (metrics.successfulRequests / metrics.totalRequests) * 100;
  };

  // Get status color
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'text-green-600';
      case 'inactive':
        return 'text-gray-600';
      case 'error':
        return 'text-red-600';
      case 'loading':
        return 'text-blue-600';
      default:
        return 'text-gray-600';
    }
  };

  // Generate plot data
  const generatePlotData = (metricData: MetricData[], title: string, color: string) => {
    if (!metricData || metricData.length === 0) {
      return {
        data: [],
        layout: { title, width: '100%', height: 200 }
      };
    }

    const x = metricData.map(d => d.timestamp);
    const y = metricData.map(d => d.value);

    return {
      data: [{
        x,
        y,
        type: 'scatter',
        mode: 'lines',
        name: title,
        line: { color, width: 2 }
      }],
      layout: {
        title,
        xaxis: { title: 'Time' },
        yaxis: { title: title },
        width: '100%',
        height: 200,
        margin: { t: 30, b: 30, l: 40, r: 20 }
      }
    };
  };

  if (isLoading && !metrics) {
    return (
      <Card className={className}>
        <CardContent className="flex items-center justify-center py-8">
          <RefreshCw className="h-6 w-6 animate-spin text-blue-600" />
          <span className="ml-2">Loading metrics...</span>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card className={className}>
        <CardContent className="flex items-center justify-center py-8">
          <AlertTriangle className="h-6 w-6 text-red-600" />
          <span className="ml-2 text-red-600">{error}</span>
        </CardContent>
      </Card>
    );
  }

  if (!metrics) {
    return (
      <Card className={className}>
        <CardContent className="flex items-center justify-center py-8">
          <XCircle className="h-6 w-6 text-gray-400" />
          <span className="ml-2 text-gray-400">No metrics available</span>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5" />
              {metrics.pluginName} Metrics
            </CardTitle>
            <CardDescription>
              Real-time performance and health metrics
            </CardDescription>
          </div>
          <div className="flex items-center gap-2">
            <Badge 
              variant="outline" 
              className={getStatusColor(metrics.status)}
            >
              {metrics.status}
            </Badge>
            <Button 
              onClick={fetchMetrics} 
              variant="ghost" 
              size="sm"
              disabled={isLoading}
            >
              <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
            </Button>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Key Metrics */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="text-center p-3 bg-blue-50 rounded-lg">
            <div className="text-2xl font-bold text-blue-600">
              {metrics.totalRequests.toLocaleString()}
            </div>
            <div className="text-sm text-muted-foreground">Total Requests</div>
          </div>
          
          <div className="text-center p-3 bg-green-50 rounded-lg">
            <div className="text-2xl font-bold text-green-600">
              {getSuccessRate().toFixed(1)}%
            </div>
            <div className="text-sm text-muted-foreground">Success Rate</div>
          </div>
          
          <div className="text-center p-3 bg-purple-50 rounded-lg">
            <div className="text-2xl font-bold text-purple-600">
              {metrics.avgResponseTime.toFixed(0)}ms
            </div>
            <div className="text-sm text-muted-foreground">Avg Response</div>
          </div>
          
          <div className="text-center p-3 bg-orange-50 rounded-lg">
            <div className="text-2xl font-bold text-orange-600">
              {formatUptime(metrics.uptime)}
            </div>
            <div className="text-sm text-muted-foreground">Uptime</div>
          </div>
        </div>

        {/* System Resources */}
        <div className="grid grid-cols-2 gap-4">
          <div className="p-3 border rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium">CPU Usage</span>
              <span className="text-sm text-muted-foreground">
                {metrics.cpuUsage.toFixed(1)}%
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full transition-all duration-300 ${
                  metrics.cpuUsage > 80 ? 'bg-red-500' :
                  metrics.cpuUsage > 60 ? 'bg-yellow-500' : 'bg-green-500'
                }`}
                style={{ width: `${Math.min(metrics.cpuUsage, 100)}%` }}
              />
            </div>
          </div>
          
          <div className="p-3 border rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium">Memory Usage</span>
              <span className="text-sm text-muted-foreground">
                {metrics.memoryUsage.toFixed(1)}%
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full transition-all duration-300 ${
                  metrics.memoryUsage > 80 ? 'bg-red-500' :
                  metrics.memoryUsage > 60 ? 'bg-yellow-500' : 'bg-green-500'
                }`}
                style={{ width: `${Math.min(metrics.memoryUsage, 100)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Detailed Metrics */}
        {showDetails && (
          <div className="space-y-4">
            <h4 className="text-sm font-medium">Performance Trends</h4>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Requests Chart */}
              <div className="border rounded-lg p-3">
                <Plot
                  {...generatePlotData(
                    metrics.metrics.requests, 
                    'Requests per Minute', 
                    'blue'
                  )}
                  config={{ responsive: true, displayModeBar: false }}
                />
              </div>
              
              {/* Response Time Chart */}
              <div className="border rounded-lg p-3">
                <Plot
                  {...generatePlotData(
                    metrics.metrics.responseTime, 
                    'Response Time (ms)', 
                    'green'
                  )}
                  config={{ responsive: true, displayModeBar: false }}
                />
              </div>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* CPU Usage Chart */}
              <div className="border rounded-lg p-3">
                <Plot
                  {...generatePlotData(
                    metrics.metrics.cpu, 
                    'CPU Usage (%)', 
                    'orange'
                  )}
                  config={{ responsive: true, displayModeBar: false }}
                />
              </div>
              
              {/* Memory Usage Chart */}
              <div className="border rounded-lg p-3">
                <Plot
                  {...generatePlotData(
                    metrics.metrics.memory, 
                    'Memory Usage (%)', 
                    'purple'
                  )}
                  config={{ responsive: true, displayModeBar: false }}
                />
              </div>
            </div>
          </div>
        )}

        {/* Last Updated */}
        <div className="text-xs text-muted-foreground text-center">
          Last updated: {lastRefresh.toLocaleTimeString()}
        </div>
      </CardContent>
    </Card>
  );
};

export default PluginMetrics;



