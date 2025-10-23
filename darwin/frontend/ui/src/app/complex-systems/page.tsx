"use client";

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Network, 
  Activity, 
  TrendingUp, 
  AlertTriangle,
  CheckCircle,
  Clock,
  Target,
  BarChart3,
  PieChart,
  LineChart,
  Zap,
  Globe,
  Cloud,
  Wind,
  Thermometer,
  GitBranch,
  Share2,
  Layers
} from 'lucide-react';

interface NetworkNode {
  id: string;
  label: string;
  type: string;
  size: number;
  color: string;
  connections: number;
  centrality: number;
}

interface NetworkEdge {
  id: string;
  source: string;
  target: string;
  weight: number;
  type: string;
}

interface NetworkMetrics {
  nodes: number;
  edges: number;
  density: number;
  clusteringCoefficient: number;
  averagePathLength: number;
  diameter: number;
  modularity: number;
}

interface SystemDynamics {
  timestamp: string;
  state: string;
  variables: Record<string, number>;
  stability: number;
  resilience: number;
  adaptability: number;
}

interface ComplexSystemsStats {
  totalNetworks: number;
  activeSimulations: number;
  criticalNodes: number;
  systemStability: number;
  networkTypes: {
    biological: number;
    social: number;
    technological: number;
    economic: number;
  };
}

export default function ComplexSystemsDashboard() {
  const [networks, setNetworks] = useState<NetworkNode[]>([]);
  const [edges, setEdges] = useState<NetworkEdge[]>([]);
  const [metrics, setMetrics] = useState<NetworkMetrics | null>(null);
  const [dynamics, setDynamics] = useState<SystemDynamics[]>([]);
  const [stats, setStats] = useState<ComplexSystemsStats | null>(null);
  const [selectedNetwork, setSelectedNetwork] = useState<string>('biological');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadComplexSystemsData();
  }, [selectedNetwork]);

  const loadComplexSystemsData = async () => {
    try {
      setIsLoading(true);
      
      // Mock network data - replace with actual API calls
      const mockNetworks: NetworkNode[] = [
        {
          id: '1',
          label: 'Protein A',
          type: 'protein',
          size: 15,
          color: '#3B82F6',
          connections: 8,
          centrality: 0.85
        },
        {
          id: '2',
          label: 'Gene B',
          type: 'gene',
          size: 12,
          color: '#10B981',
          connections: 6,
          centrality: 0.72
        },
        {
          id: '3',
          label: 'Metabolite C',
          type: 'metabolite',
          size: 10,
          color: '#F59E0B',
          connections: 4,
          centrality: 0.58
        },
        {
          id: '4',
          label: 'Enzyme D',
          type: 'enzyme',
          size: 14,
          color: '#EF4444',
          connections: 7,
          centrality: 0.79
        },
        {
          id: '5',
          label: 'Receptor E',
          type: 'receptor',
          size: 11,
          color: '#8B5CF6',
          connections: 5,
          centrality: 0.65
        }
      ];

      const mockEdges: NetworkEdge[] = [
        { id: '1', source: '1', target: '2', weight: 0.8, type: 'interaction' },
        { id: '2', source: '1', target: '3', weight: 0.6, type: 'regulation' },
        { id: '3', source: '2', target: '4', weight: 0.9, type: 'expression' },
        { id: '4', source: '3', target: '4', weight: 0.7, type: 'metabolism' },
        { id: '5', source: '4', target: '5', weight: 0.5, type: 'signaling' },
        { id: '6', source: '1', target: '5', weight: 0.4, type: 'binding' }
      ];

      const mockMetrics: NetworkMetrics = {
        nodes: mockNetworks.length,
        edges: mockEdges.length,
        density: 0.6,
        clusteringCoefficient: 0.45,
        averagePathLength: 2.3,
        diameter: 4,
        modularity: 0.32
      };

      const mockDynamics: SystemDynamics[] = [
        {
          timestamp: '2024-01-15T00:00:00Z',
          state: 'stable',
          variables: { activity: 0.7, connectivity: 0.8, efficiency: 0.6 },
          stability: 0.85,
          resilience: 0.72,
          adaptability: 0.68
        },
        {
          timestamp: '2024-01-15T06:00:00Z',
          state: 'transition',
          variables: { activity: 0.8, connectivity: 0.7, efficiency: 0.7 },
          stability: 0.78,
          resilience: 0.75,
          adaptability: 0.72
        },
        {
          timestamp: '2024-01-15T12:00:00Z',
          state: 'stable',
          variables: { activity: 0.6, connectivity: 0.9, efficiency: 0.8 },
          stability: 0.88,
          resilience: 0.80,
          adaptability: 0.75
        }
      ];

      const mockStats: ComplexSystemsStats = {
        totalNetworks: 24,
        activeSimulations: 8,
        criticalNodes: 12,
        systemStability: 0.82,
        networkTypes: {
          biological: 8,
          social: 6,
          technological: 5,
          economic: 5
        }
      };

      setNetworks(mockNetworks);
      setEdges(mockEdges);
      setMetrics(mockMetrics);
      setDynamics(mockDynamics);
      setStats(mockStats);
    } catch (error) {
      console.error('Error loading complex systems data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getNodeTypeColor = (type: string) => {
    switch (type) {
      case 'protein': return 'bg-blue-100 text-blue-800';
      case 'gene': return 'bg-green-100 text-green-800';
      case 'metabolite': return 'bg-yellow-100 text-yellow-800';
      case 'enzyme': return 'bg-red-100 text-red-800';
      case 'receptor': return 'bg-purple-100 text-purple-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStateColor = (state: string) => {
    switch (state) {
      case 'stable': return 'text-green-600 bg-green-100';
      case 'transition': return 'text-yellow-600 bg-yellow-100';
      case 'unstable': return 'text-red-600 bg-red-100';
      case 'chaotic': return 'text-purple-600 bg-purple-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getCentralityLevel = (centrality: number) => {
    if (centrality >= 0.8) return 'Critical';
    if (centrality >= 0.6) return 'Important';
    if (centrality >= 0.4) return 'Moderate';
    return 'Peripheral';
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-purple-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-indigo-50 to-blue-50 dark:from-gray-900 dark:via-purple-900 dark:to-indigo-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-4">
            <Network className="h-8 w-8 text-purple-600" />
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Complex Systems Dashboard
            </h1>
          </div>
          <p className="text-gray-600 dark:text-gray-300">
            Network analysis and system dynamics modeling
          </p>
        </div>

        {/* Network Type Selector */}
        <div className="mb-6">
          <div className="flex gap-2">
            {['biological', 'social', 'technological', 'economic'].map((type) => (
              <Button
                key={type}
                variant={selectedNetwork === type ? 'default' : 'outline'}
                size="sm"
                onClick={() => setSelectedNetwork(type)}
                className="capitalize"
              >
                {type}
              </Button>
            ))}
          </div>
        </div>

        {/* Stats Overview */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Total Networks</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.totalNetworks}</p>
                  </div>
                  <Network className="h-8 w-8 text-purple-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Active Simulations</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.activeSimulations}</p>
                  </div>
                  <Activity className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Critical Nodes</p>
                    <p className="text-2xl font-bold text-orange-600">{stats.criticalNodes}</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-orange-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">System Stability</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">
                      {Math.round(stats.systemStability * 100)}%
                    </p>
                  </div>
                  <BarChart3 className="h-8 w-8 text-green-600" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Network Visualization */}
          <div className="space-y-6">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <GitBranch className="h-5 w-5" />
                  Network Topology
                </CardTitle>
                <CardDescription>
                  {selectedNetwork.charAt(0).toUpperCase() + selectedNetwork.slice(1)} network structure
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {networks.map((node) => (
                    <div key={node.id} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-semibold text-gray-900 dark:text-white">
                          {node.label}
                        </h4>
                        <Badge className={getNodeTypeColor(node.type)}>
                          {node.type}
                        </Badge>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Connections:</p>
                          <p className="font-medium text-gray-900 dark:text-white">{node.connections}</p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Centrality:</p>
                          <p className="font-medium text-gray-900 dark:text-white">{node.centrality.toFixed(2)}</p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Importance:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {getCentralityLevel(node.centrality)}
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Size:</p>
                          <p className="font-medium text-gray-900 dark:text-white">{node.size}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Share2 className="h-5 w-5" />
                  Network Connections
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {edges.map((edge) => {
                    const sourceNode = networks.find(n => n.id === edge.source);
                    const targetNode = networks.find(n => n.id === edge.target);
                    return (
                      <div key={edge.id} className="flex items-center gap-3 p-3 border rounded-lg">
                        <div className="flex-1">
                          <p className="font-medium text-gray-900 dark:text-white">
                            {sourceNode?.label} → {targetNode?.label}
                          </p>
                          <p className="text-sm text-gray-600 dark:text-gray-300 capitalize">
                            {edge.type} (weight: {edge.weight})
                          </p>
                        </div>
                        <Badge variant="outline">
                          {edge.weight.toFixed(1)}
                        </Badge>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Network Metrics & Dynamics */}
          <div className="space-y-6">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="h-5 w-5" />
                  Network Metrics
                </CardTitle>
                <CardDescription>
                  Quantitative analysis of network properties
                </CardDescription>
              </CardHeader>
              <CardContent>
                {metrics && (
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div className="text-center p-3 border rounded-lg">
                        <p className="text-2xl font-bold text-gray-900 dark:text-white">{metrics.nodes}</p>
                        <p className="text-sm text-gray-600 dark:text-gray-300">Nodes</p>
                      </div>
                      <div className="text-center p-3 border rounded-lg">
                        <p className="text-2xl font-bold text-gray-900 dark:text-white">{metrics.edges}</p>
                        <p className="text-sm text-gray-600 dark:text-gray-300">Edges</p>
                      </div>
                    </div>
                    
                    <div className="space-y-3">
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-gray-600 dark:text-gray-300">Density</span>
                          <span className="text-gray-900 dark:text-white">{metrics.density.toFixed(2)}</span>
                        </div>
                        <Progress value={metrics.density * 100} className="h-2" />
                      </div>
                      
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-gray-600 dark:text-gray-300">Clustering Coefficient</span>
                          <span className="text-gray-900 dark:text-white">{metrics.clusteringCoefficient.toFixed(2)}</span>
                        </div>
                        <Progress value={metrics.clusteringCoefficient * 100} className="h-2" />
                      </div>
                      
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="text-gray-600 dark:text-gray-300">Modularity</span>
                          <span className="text-gray-900 dark:text-white">{metrics.modularity.toFixed(2)}</span>
                        </div>
                        <Progress value={metrics.modularity * 100} className="h-2" />
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <p className="text-gray-600 dark:text-gray-300">Average Path Length:</p>
                        <p className="font-medium text-gray-900 dark:text-white">{metrics.averagePathLength}</p>
                      </div>
                      <div>
                        <p className="text-gray-600 dark:text-gray-300">Diameter:</p>
                        <p className="font-medium text-gray-900 dark:text-white">{metrics.diameter}</p>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="h-5 w-5" />
                  System Dynamics
                </CardTitle>
                <CardDescription>
                  Temporal evolution of system properties
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {dynamics.map((dynamic, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-3">
                        <h4 className="font-semibold text-gray-900 dark:text-white">
                          {new Date(dynamic.timestamp).toLocaleString()}
                        </h4>
                        <Badge className={getStateColor(dynamic.state)}>
                          {dynamic.state}
                        </Badge>
                      </div>
                      
                      <div className="grid grid-cols-3 gap-4 text-sm">
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Stability:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {Math.round(dynamic.stability * 100)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Resilience:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {Math.round(dynamic.resilience * 100)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Adaptability:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {Math.round(dynamic.adaptability * 100)}%
                          </p>
                        </div>
                      </div>
                      
                      <div className="mt-3">
                        <p className="text-sm text-gray-600 dark:text-gray-300 mb-2">System Variables:</p>
                        <div className="space-y-1">
                          {Object.entries(dynamic.variables).map(([key, value]) => (
                            <div key={key} className="flex justify-between text-sm">
                              <span className="text-gray-600 dark:text-gray-300 capitalize">{key}:</span>
                              <span className="font-medium text-gray-900 dark:text-white">
                                {value.toFixed(2)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Network Type Distribution */}
        <div className="mt-8">
          <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Layers className="h-5 w-5" />
                Network Type Distribution
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                {stats && Object.entries(stats.networkTypes).map(([type, count]) => (
                  <div key={type} className="text-center p-4 border rounded-lg">
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{count}</p>
                    <p className="text-sm text-gray-600 dark:text-gray-300 capitalize">{type}</p>
                    <Progress 
                      value={(count / stats.totalNetworks) * 100} 
                      className="mt-2 h-2"
                    />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
