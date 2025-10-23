"use client";

/**
 * Main Dashboard Page
 * Central hub for DARWIN system with real-time status
 * 
 * Features:
 * - System status panel (backend health, plugins)
 * - Resource usage (CPU, RAM, GPU)
 * - Quick actions (launch plugins, upload data)
 * - Recent activity feed
 * - Performance metrics
 * - Real-time updates via WebSocket
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Activity, 
  Cpu, 
  MemoryStick, 
  Zap, 
  Database, 
  Brain, 
  FlaskConical,
  Heart,
  TrendingUp,
  Clock,
  Upload,
  Play,
  Settings,
  BarChart3,
  Network,
  FileText,
  Search,
  Plus
} from 'lucide-react';

// Types
interface SystemStatus {
  backend: 'healthy' | 'degraded' | 'down';
  plugins: PluginStatus[];
  resources: ResourceUsage;
  lastUpdate: string;
}

interface PluginStatus {
  id: string;
  name: string;
  status: 'healthy' | 'degraded' | 'down' | 'loading';
  version: string;
  uptime: string;
  requests: number;
  errors: number;
  features: string[];
}

interface ResourceUsage {
  cpu: number;
  memory: number;
  gpu: number;
  disk: number;
  network: number;
}

interface RecentActivity {
  id: string;
  type: 'analysis' | 'upload' | 'plugin' | 'system';
  title: string;
  description: string;
  timestamp: string;
  status: 'success' | 'warning' | 'error' | 'pending';
}

interface PerformanceMetrics {
  totalQueries: number;
  successRate: number;
  avgResponseTime: number;
  activeUsers: number;
  dataProcessed: number;
}

// Mock data (replace with real API calls)
const mockSystemStatus: SystemStatus = {
  backend: 'healthy',
  plugins: [
    {
      id: 'chemistry',
      name: 'Chemistry & Drug Discovery',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 32m',
      requests: 1247,
      errors: 3,
      features: ['PBPK', 'ADMET', 'Quantum', 'Registry']
    },
    {
      id: 'psychiatry',
      name: 'Psychiatry & Mental Health',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 30m',
      requests: 892,
      errors: 1,
      features: ['PHQ-9', 'GAD-7', 'DSM-5', 'NLP']
    },
    {
      id: 'internal_medicine',
      name: 'Internal Medicine',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 28m',
      requests: 654,
      errors: 0,
      features: ['Diagnosis', 'Lab Analysis', 'DDI']
    },
    {
      id: 'heliobiology',
      name: 'Heliobiology',
      status: 'degraded',
      version: '1.0.0',
      uptime: '1d 8h 15m',
      requests: 234,
      errors: 12,
      features: ['Solar Data', 'Correlations']
    },
    {
      id: 'complex_systems',
      name: 'Complex Systems',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 25m',
      requests: 445,
      errors: 2,
      features: ['Networks', 'Dynamics']
    },
    {
      id: 'philosophy',
      name: 'Philosophy & Ethics',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 20m',
      requests: 178,
      errors: 0,
      features: ['Logic', 'Ethics', 'Arguments']
    },
    {
      id: 'huggingface',
      name: 'HuggingFace Integration',
      status: 'healthy',
      version: '1.0.0',
      uptime: '2d 14h 18m',
      requests: 2156,
      errors: 8,
      features: ['Models', 'Datasets', 'Inference']
    },
    {
      id: 'meta_discovery',
      name: 'Meta-Discovery',
      status: 'loading',
      version: '1.0.0',
      uptime: '0d 0h 5m',
      requests: 0,
      errors: 0,
      features: ['Cross-Domain', 'Hypotheses']
    },
    {
      id: 'q1_scholar',
      name: 'Q1 Scholar',
      status: 'down',
      version: '1.0.0',
      uptime: '0d 0h 0m',
      requests: 0,
      errors: 0,
      features: ['Literature', 'Impact Analysis']
    }
  ],
  resources: {
    cpu: 45,
    memory: 67,
    gpu: 23,
    disk: 34,
    network: 12
  },
  lastUpdate: new Date().toISOString()
};

const mockRecentActivity: RecentActivity[] = [
  {
    id: '1',
    type: 'analysis',
    title: 'PBPK Simulation Completed',
    description: 'Aspirin pharmacokinetics simulation finished successfully',
    timestamp: '2 minutes ago',
    status: 'success'
  },
  {
    id: '2',
    type: 'upload',
    title: 'Dataset Uploaded',
    description: 'ToxCast dataset (9,000 compounds) uploaded and processed',
    timestamp: '15 minutes ago',
    status: 'success'
  },
  {
    id: '3',
    type: 'plugin',
    title: 'Meta-Discovery Plugin Started',
    description: 'Cross-domain hypothesis generation engine initialized',
    timestamp: '1 hour ago',
    status: 'pending'
  },
  {
    id: '4',
    type: 'system',
    title: 'Q1 Scholar Plugin Down',
    description: 'Literature analysis service experiencing connectivity issues',
    timestamp: '2 hours ago',
    status: 'error'
  },
  {
    id: '5',
    type: 'analysis',
    title: 'Network Analysis Completed',
    description: 'Protein-protein interaction network analyzed (1,247 nodes)',
    timestamp: '3 hours ago',
    status: 'success'
  }
];

const mockPerformanceMetrics: PerformanceMetrics = {
  totalQueries: 15647,
  successRate: 98.7,
  avgResponseTime: 245,
  activeUsers: 12,
  dataProcessed: 2.4 // TB
};

export default function DashboardPage() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus>(mockSystemStatus);
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>(mockRecentActivity);
  const [performanceMetrics, setPerformanceMetrics] = useState<PerformanceMetrics>(mockPerformanceMetrics);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate resource usage changes
      setSystemStatus(prev => ({
        ...prev,
        resources: {
          cpu: Math.max(10, Math.min(90, prev.resources.cpu + (Math.random() - 0.5) * 10)),
          memory: Math.max(20, Math.min(85, prev.resources.memory + (Math.random() - 0.5) * 5)),
          gpu: Math.max(5, Math.min(95, prev.resources.gpu + (Math.random() - 0.5) * 15)),
          disk: Math.max(10, Math.min(80, prev.resources.disk + (Math.random() - 0.5) * 2)),
          network: Math.max(0, Math.min(100, prev.resources.network + (Math.random() - 0.5) * 20))
        },
        lastUpdate: new Date().toISOString()
      }));

      // Simulate performance metrics updates
      setPerformanceMetrics(prev => ({
        ...prev,
        totalQueries: prev.totalQueries + Math.floor(Math.random() * 10),
        successRate: Math.max(95, Math.min(100, prev.successRate + (Math.random() - 0.5) * 0.5)),
        avgResponseTime: Math.max(100, Math.min(500, prev.avgResponseTime + (Math.random() - 0.5) * 20)),
        activeUsers: Math.max(1, Math.min(50, prev.activeUsers + Math.floor((Math.random() - 0.5) * 4)))
      }));
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const handleRefresh = async () => {
    setIsRefreshing(true);
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    setIsRefreshing(false);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy': return 'bg-green-500';
      case 'degraded': return 'bg-yellow-500';
      case 'down': return 'bg-red-500';
      case 'loading': return 'bg-blue-500';
      default: return 'bg-gray-500';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy': return <Heart className="h-4 w-4" />;
      case 'degraded': return <Activity className="h-4 w-4" />;
      case 'down': return <Activity className="h-4 w-4" />;
      case 'loading': return <Clock className="h-4 w-4" />;
      default: return <Activity className="h-4 w-4" />;
    }
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'analysis': return <BarChart3 className="h-4 w-4" />;
      case 'upload': return <Upload className="h-4 w-4" />;
      case 'plugin': return <Settings className="h-4 w-4" />;
      case 'system': return <Network className="h-4 w-4" />;
      default: return <FileText className="h-4 w-4" />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-800">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
                DARWIN Dashboard
              </h1>
              <p className="text-slate-600 dark:text-slate-400 mt-2">
                Scientific Research Platform - Real-time System Status
              </p>
            </div>
            <div className="flex gap-3">
              <Button
                variant="outline"
                onClick={handleRefresh}
                disabled={isRefreshing}
                className="glass-button"
              >
                <Activity className={`h-4 w-4 mr-2 ${isRefreshing ? 'animate-spin' : ''}`} />
                Refresh
              </Button>
              <Button className="gradient-primary">
                <Plus className="h-4 w-4 mr-2" />
                New Analysis
              </Button>
            </div>
          </div>
        </div>

        {/* System Status Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card className="glass-card hover-lift-glow">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-400">Backend Status</p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {systemStatus.backend === 'healthy' ? 'Operational' : 'Issues'}
                  </p>
                </div>
                <div className={`p-3 rounded-full ${getStatusColor(systemStatus.backend)}`}>
                  {getStatusIcon(systemStatus.backend)}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="glass-card hover-lift-glow">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-400">Active Plugins</p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {systemStatus.plugins.filter(p => p.status === 'healthy').length}/{systemStatus.plugins.length}
                  </p>
                </div>
                <div className="p-3 rounded-full bg-primary-500">
                  <Brain className="h-4 w-4 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="glass-card hover-lift-glow">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-400">Total Queries</p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {performanceMetrics.totalQueries.toLocaleString()}
                  </p>
                </div>
                <div className="p-3 rounded-full bg-secondary-500">
                  <TrendingUp className="h-4 w-4 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="glass-card hover-lift-glow">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-400">Success Rate</p>
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {performanceMetrics.successRate.toFixed(1)}%
                  </p>
                </div>
                <div className="p-3 rounded-full bg-accent-500">
                  <Zap className="h-4 w-4 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Plugin Status */}
          <div className="lg:col-span-2 space-y-6">
            {/* Plugin Status Grid */}
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Settings className="h-5 w-5" />
                  Plugin Status
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {systemStatus.plugins.map((plugin) => (
                    <div
                      key={plugin.id}
                      className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 hover:border-primary-300 dark:hover:border-primary-600 transition-colors"
                    >
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <div className={`w-3 h-3 rounded-full ${getStatusColor(plugin.status)}`} />
                          <h3 className="font-semibold text-slate-900 dark:text-slate-100">
                            {plugin.name}
                          </h3>
                        </div>
                        <Badge variant="outline" className="text-xs">
                          v{plugin.version}
                        </Badge>
                      </div>
                      
                      <div className="space-y-2 text-sm text-slate-600 dark:text-slate-400">
                        <div className="flex justify-between">
                          <span>Uptime:</span>
                          <span>{plugin.uptime}</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Requests:</span>
                          <span>{plugin.requests.toLocaleString()}</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Errors:</span>
                          <span className={plugin.errors > 0 ? 'text-red-500' : 'text-green-500'}>
                            {plugin.errors}
                          </span>
                        </div>
                      </div>
                      
                      <div className="mt-3 flex flex-wrap gap-1">
                        {plugin.features.map((feature) => (
                          <Badge key={feature} variant="secondary" className="text-xs">
                            {feature}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Recent Activity */}
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Clock className="h-5 w-5" />
                  Recent Activity
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {recentActivity.map((activity) => (
                    <div
                      key={activity.id}
                      className="flex items-start gap-3 p-3 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
                    >
                      <div className={`p-2 rounded-full ${
                        activity.status === 'success' ? 'bg-green-100 dark:bg-green-900' :
                        activity.status === 'warning' ? 'bg-yellow-100 dark:bg-yellow-900' :
                        activity.status === 'error' ? 'bg-red-100 dark:bg-red-900' :
                        'bg-blue-100 dark:bg-blue-900'
                      }`}>
                        {getActivityIcon(activity.type)}
                      </div>
                      <div className="flex-1 min-w-0">
                        <h4 className="font-medium text-slate-900 dark:text-slate-100">
                          {activity.title}
                        </h4>
                        <p className="text-sm text-slate-600 dark:text-slate-400">
                          {activity.description}
                        </p>
                        <p className="text-xs text-slate-500 dark:text-slate-500 mt-1">
                          {activity.timestamp}
                        </p>
                      </div>
                      <Badge
                        variant={
                          activity.status === 'success' ? 'default' :
                          activity.status === 'warning' ? 'secondary' :
                          activity.status === 'error' ? 'destructive' :
                          'outline'
                        }
                        className="text-xs"
                      >
                        {activity.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Right Column - Resources & Quick Actions */}
          <div className="space-y-6">
            {/* Resource Usage */}
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Cpu className="h-5 w-5" />
                  Resource Usage
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span>CPU</span>
                    <span>{systemStatus.resources.cpu.toFixed(1)}%</span>
                  </div>
                  <Progress value={systemStatus.resources.cpu} className="h-2" />
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span>Memory</span>
                    <span>{systemStatus.resources.memory.toFixed(1)}%</span>
                  </div>
                  <Progress value={systemStatus.resources.memory} className="h-2" />
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span>GPU</span>
                    <span>{systemStatus.resources.gpu.toFixed(1)}%</span>
                  </div>
                  <Progress value={systemStatus.resources.gpu} className="h-2" />
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span>Disk</span>
                    <span>{systemStatus.resources.disk.toFixed(1)}%</span>
                  </div>
                  <Progress value={systemStatus.resources.disk} className="h-2" />
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span>Network</span>
                    <span>{systemStatus.resources.network.toFixed(1)}%</span>
                  </div>
                  <Progress value={systemStatus.resources.network} className="h-2" />
                </div>
              </CardContent>
            </Card>

            {/* Quick Actions */}
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Zap className="h-5 w-5" />
                  Quick Actions
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Button className="w-full justify-start" variant="outline">
                  <FlaskConical className="h-4 w-4 mr-2" />
                  Launch Chemistry Plugin
                </Button>
                <Button className="w-full justify-start" variant="outline">
                  <Upload className="h-4 w-4 mr-2" />
                  Upload Dataset
                </Button>
                <Button className="w-full justify-start" variant="outline">
                  <Search className="h-4 w-4 mr-2" />
                  Search Compounds
                </Button>
                <Button className="w-full justify-start" variant="outline">
                  <BarChart3 className="h-4 w-4 mr-2" />
                  Run Analysis
                </Button>
                <Button className="w-full justify-start" variant="outline">
                  <Database className="h-4 w-4 mr-2" />
                  View Registry
                </Button>
              </CardContent>
            </Card>

            {/* Performance Metrics */}
            <Card className="glass-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="h-5 w-5" />
                  Performance
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="text-center">
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {performanceMetrics.avgResponseTime}ms
                  </p>
                  <p className="text-sm text-slate-600 dark:text-slate-400">Avg Response Time</p>
                </div>
                
                <div className="text-center">
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {performanceMetrics.activeUsers}
                  </p>
                  <p className="text-sm text-slate-600 dark:text-slate-400">Active Users</p>
                </div>
                
                <div className="text-center">
                  <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                    {performanceMetrics.dataProcessed}TB
                  </p>
                  <p className="text-sm text-slate-600 dark:text-slate-400">Data Processed</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
