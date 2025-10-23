"use client";

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { 
  Play, 
  Pause, 
  Square, 
  RotateCcw, 
  Download, 
  Settings, 
  BarChart3, 
  Eye,
  Target,
  Zap,
  CheckCircle,
  AlertCircle,
  Clock
} from 'lucide-react';

// Import 3D components
import { ScaffoldViewer } from '@/components/3d/ScaffoldViewer';
import { ParameterEditor } from './ParameterEditor';

// Import hooks
import { useKECOptimization } from '@/hooks/useKECOptimization';
import { useWebSocket } from '@/hooks/useWebSocket';

// Types
interface Mesh3D {
  vertices: number[][];
  faces: number[][];
  normals?: number[][];
  metadata?: Record<string, any>;
}

interface KECParameters {
  mean_curvature_um: number;
  gaussian_curvature_um2: number;
  curvature_anisotropy: number;
  structural_entropy: number;
  pore_entropy: number;
  connectivity_entropy: number;
  entropy_uniformity: number;
  structural_coherence: number;
  pore_coherence: number;
  spatial_coherence: number;
  coherence_consistency: number;
}

interface OptimizationState {
  isRunning: boolean;
  isPaused: boolean;
  currentIteration: number;
  maxIterations: number;
  progress: number;
  convergenceHistory: Array<{
    iteration: number;
    kec_metrics: KECParameters;
    convergence_score: number;
    timestamp: string;
  }>;
  paretoFront: Array<{
    parameters: KECParameters;
    objectives: Record<string, number>;
    rank: number;
  }>;
}

interface OptimizationDashboardProps {
  initialGeometry?: Mesh3D;
  targetKEC?: KECParameters;
  onOptimizationComplete?: (result: any) => void;
  onGeometryUpdate?: (geometry: Mesh3D) => void;
}

export function OptimizationDashboard({
  initialGeometry,
  targetKEC,
  onOptimizationComplete,
  onGeometryUpdate
}: OptimizationDashboardProps) {
  // State management
  const [optimizationState, setOptimizationState] = useState<OptimizationState>({
    isRunning: false,
    isPaused: false,
    currentIteration: 0,
    maxIterations: 100,
    progress: 0,
    convergenceHistory: [],
    paretoFront: []
  });

  const [currentGeometry, setCurrentGeometry] = useState<Mesh3D | null>(initialGeometry || null);
  const [targetParameters, setTargetParameters] = useState<KECParameters>(
    targetKEC || {
      mean_curvature_um: 0.01,
      gaussian_curvature_um2: 0.001,
      curvature_anisotropy: 0.5,
      structural_entropy: 4.0,
      pore_entropy: 3.5,
      connectivity_entropy: 2.5,
      entropy_uniformity: 0.7,
      structural_coherence: 0.8,
      pore_coherence: 0.75,
      spatial_coherence: 0.85,
      coherence_consistency: 0.8
    }
  );

  const [selectedView, setSelectedView] = useState<'3d' | 'pareto' | 'convergence'>('3d');
  const [showComparison, setShowComparison] = useState(false);
  const [optimizationConfig, setOptimizationConfig] = useState({
    algorithm: 'nsga2',
    populationSize: 50,
    convergenceTolerance: 1e-4,
    enableVisualization: true
  });

  // Hooks
  const { 
    startOptimization, 
    pauseOptimization, 
    resumeOptimization, 
    stopOptimization,
    optimizationResult,
    isLoading,
    error 
  } = useKECOptimization();

  const { 
    lastMessage, 
    connectionStatus, 
    sendMessage 
  } = useWebSocket('/ws/optimization');

  // Refs
  const optimizationRef = useRef<string | null>(null);
  const animationFrameRef = useRef<number | null>(null);

  // WebSocket message handling
  useEffect(() => {
    if (lastMessage) {
      try {
        const data = JSON.parse(lastMessage);
        
        switch (data.type) {
          case 'optimization_update':
            handleOptimizationUpdate(data);
            break;
          case 'geometry_update':
            handleGeometryUpdate(data);
            break;
          case 'convergence_update':
            handleConvergenceUpdate(data);
            break;
          case 'pareto_update':
            handleParetoUpdate(data);
            break;
          case 'optimization_complete':
            handleOptimizationComplete(data);
            break;
        }
      } catch (err) {
        console.error('Error parsing WebSocket message:', err);
      }
    }
  }, [lastMessage]);

  // Handle optimization updates
  const handleOptimizationUpdate = useCallback((data: any) => {
    setOptimizationState(prev => ({
      ...prev,
      currentIteration: data.iteration,
      progress: (data.iteration / prev.maxIterations) * 100,
      convergenceHistory: [...prev.convergenceHistory, {
        iteration: data.iteration,
        kec_metrics: data.kec_metrics,
        convergence_score: data.convergence_score,
        timestamp: new Date().toISOString()
      }]
    }));
  }, []);

  // Handle geometry updates
  const handleGeometryUpdate = useCallback((data: any) => {
    if (data.geometry) {
      const newGeometry: Mesh3D = {
        vertices: data.geometry.vertices,
        faces: data.geometry.faces,
        normals: data.geometry.normals,
        metadata: data.geometry.metadata
      };
      
      setCurrentGeometry(newGeometry);
      onGeometryUpdate?.(newGeometry);
    }
  }, [onGeometryUpdate]);

  // Handle convergence updates
  const handleConvergenceUpdate = useCallback((data: any) => {
    setOptimizationState(prev => ({
      ...prev,
      convergenceHistory: [...prev.convergenceHistory, {
        iteration: data.iteration,
        kec_metrics: data.kec_metrics,
        convergence_score: data.convergence_score,
        timestamp: new Date().toISOString()
      }]
    }));
  }, []);

  // Handle Pareto front updates
  const handleParetoUpdate = useCallback((data: any) => {
    setOptimizationState(prev => ({
      ...prev,
      paretoFront: data.pareto_points || []
    }));
  }, []);

  // Handle optimization completion
  const handleOptimizationComplete = useCallback((data: any) => {
    setOptimizationState(prev => ({
      ...prev,
      isRunning: false,
      isPaused: false,
      progress: 100
    }));
    
    onOptimizationComplete?.(data.result);
  }, [onOptimizationComplete]);

  // Control functions
  const handleStartOptimization = async () => {
    try {
      const jobId = await startOptimization({
        initialGeometry: currentGeometry,
        targetKEC: targetParameters,
        config: optimizationConfig
      });
      
      optimizationRef.current = jobId;
      
      setOptimizationState(prev => ({
        ...prev,
        isRunning: true,
        isPaused: false,
        currentIteration: 0,
        progress: 0,
        convergenceHistory: [],
        paretoFront: []
      }));
    } catch (err) {
      console.error('Failed to start optimization:', err);
    }
  };

  const handlePauseOptimization = async () => {
    if (optimizationRef.current) {
      await pauseOptimization(optimizationRef.current);
      setOptimizationState(prev => ({
        ...prev,
        isPaused: true
      }));
    }
  };

  const handleResumeOptimization = async () => {
    if (optimizationRef.current) {
      await resumeOptimization(optimizationRef.current);
      setOptimizationState(prev => ({
        ...prev,
        isPaused: false
      }));
    }
  };

  const handleStopOptimization = async () => {
    if (optimizationRef.current) {
      await stopOptimization(optimizationRef.current);
      optimizationRef.current = null;
      
      setOptimizationState(prev => ({
        ...prev,
        isRunning: false,
        isPaused: false
      }));
    }
  };

  const handleResetOptimization = () => {
    setOptimizationState({
      isRunning: false,
      isPaused: false,
      currentIteration: 0,
      maxIterations: 100,
      progress: 0,
      convergenceHistory: [],
      paretoFront: []
    });
    
    if (initialGeometry) {
      setCurrentGeometry(initialGeometry);
    }
  };

  // Export functions
  const handleExportGeometry = () => {
    if (currentGeometry) {
      const dataStr = JSON.stringify(currentGeometry, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(dataBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `optimized_scaffold_${Date.now()}.json`;
      link.click();
      URL.revokeObjectURL(url);
    }
  };

  const handleExportResults = () => {
    const results = {
      optimizationState,
      targetParameters,
      optimizationConfig,
      timestamp: new Date().toISOString()
    };
    
    const dataStr = JSON.stringify(results, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `optimization_results_${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  // Render optimization controls
  const renderOptimizationControls = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Zap className="h-5 w-5" />
          Optimization Controls
        </CardTitle>
        <CardDescription>
          Control the optimization process and monitor progress
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Progress */}
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span>Progress</span>
            <span>{optimizationState.currentIteration} / {optimizationState.maxIterations}</span>
          </div>
          <Progress value={optimizationState.progress} className="w-full" />
        </div>

        {/* Control buttons */}
        <div className="flex gap-2">
          {!optimizationState.isRunning ? (
            <Button 
              onClick={handleStartOptimization}
              disabled={isLoading}
              className="flex-1"
            >
              <Play className="h-4 w-4 mr-2" />
              Start
            </Button>
          ) : (
            <>
              {optimizationState.isPaused ? (
                <Button 
                  onClick={handleResumeOptimization}
                  className="flex-1"
                >
                  <Play className="h-4 w-4 mr-2" />
                  Resume
                </Button>
              ) : (
                <Button 
                  onClick={handlePauseOptimization}
                  variant="outline"
                  className="flex-1"
                >
                  <Pause className="h-4 w-4 mr-2" />
                  Pause
                </Button>
              )}
              <Button 
                onClick={handleStopOptimization}
                variant="destructive"
                className="flex-1"
              >
                <Square className="h-4 w-4 mr-2" />
                Stop
              </Button>
            </>
          )}
          <Button 
            onClick={handleResetOptimization}
            variant="outline"
            disabled={optimizationState.isRunning}
          >
            <RotateCcw className="h-4 w-4" />
          </Button>
        </div>

        {/* Status indicators */}
        <div className="flex gap-2">
          <Badge variant={optimizationState.isRunning ? "default" : "secondary"}>
            {optimizationState.isRunning ? "Running" : "Stopped"}
          </Badge>
          {optimizationState.isPaused && (
            <Badge variant="outline">Paused</Badge>
          )}
          <Badge variant={connectionStatus === 'connected' ? "default" : "destructive"}>
            {connectionStatus === 'connected' ? "Connected" : "Disconnected"}
          </Badge>
        </div>
      </CardContent>
    </Card>
  );

  // Render KEC metrics
  const renderKECMetrics = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Target className="h-5 w-5" />
          KEC Metrics
        </CardTitle>
        <CardDescription>
          Current and target KEC parameter values
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {Object.entries(targetParameters).map(([key, value]) => (
          <div key={key} className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="capitalize">{key.replace(/_/g, ' ')}</span>
              <span className="font-mono">{value.toFixed(4)}</span>
            </div>
            <Slider
              value={[value]}
              onValueChange={([newValue]) => {
                setTargetParameters(prev => ({
                  ...prev,
                  [key]: newValue
                }));
              }}
              min={0}
              max={key.includes('curvature') ? 0.1 : key.includes('entropy') ? 8 : 1}
              step={0.001}
              className="w-full"
            />
          </div>
        ))}
      </CardContent>
    </Card>
  );

  // Render convergence history
  const renderConvergenceHistory = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <BarChart3 className="h-5 w-5" />
          Convergence History
        </CardTitle>
        <CardDescription>
          Optimization progress over iterations
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          {optimizationState.convergenceHistory.slice(-10).map((entry, index) => (
            <div key={index} className="flex justify-between items-center p-2 bg-muted rounded">
              <span className="text-sm">Iteration {entry.iteration}</span>
              <div className="flex items-center gap-2">
                <span className="text-sm font-mono">
                  {(entry.convergence_score * 100).toFixed(1)}%
                </span>
                <Badge variant={entry.convergence_score > 0.9 ? "default" : "secondary"}>
                  {entry.convergence_score > 0.9 ? "Converged" : "Optimizing"}
                </Badge>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );

  // Render Pareto front
  const renderParetoFront = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <BarChart3 className="h-5 w-5" />
          Pareto Front
        </CardTitle>
        <CardDescription>
          Multi-objective optimization solutions
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-2">
          {optimizationState.paretoFront.slice(0, 10).map((point, index) => (
            <div key={index} className="flex justify-between items-center p-2 bg-muted rounded">
              <span className="text-sm">Solution {index + 1}</span>
              <div className="flex items-center gap-2">
                <span className="text-sm font-mono">
                  Rank: {point.rank}
                </span>
                <Badge variant="outline">
                  {Object.keys(point.objectives).length} objectives
                </Badge>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );

  // Render export controls
  const renderExportControls = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Download className="h-5 w-5" />
          Export Results
        </CardTitle>
        <CardDescription>
          Export optimized geometry and results
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-2">
        <Button 
          onClick={handleExportGeometry}
          disabled={!currentGeometry}
          className="w-full"
        >
          <Download className="h-4 w-4 mr-2" />
          Export Geometry (JSON)
        </Button>
        <Button 
          onClick={handleExportResults}
          variant="outline"
          className="w-full"
        >
          <Download className="h-4 w-4 mr-2" />
          Export Results (JSON)
        </Button>
      </CardContent>
    </Card>
  );

  return (
    <div className="h-full flex flex-col gap-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold">KEC Optimization Dashboard</h1>
          <p className="text-muted-foreground">
            Interactive scaffold geometry optimization with real-time visualization
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            onClick={() => setShowComparison(!showComparison)}
          >
            <Eye className="h-4 w-4 mr-2" />
            {showComparison ? "Hide" : "Show"} Comparison
          </Button>
          <Button variant="outline">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Left sidebar - Controls */}
        <div className="space-y-4">
          {renderOptimizationControls()}
          {renderKECMetrics()}
          {renderExportControls()}
        </div>

        {/* Center - 3D Visualization */}
        <div className="lg:col-span-2">
          <Card className="h-full">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Eye className="h-5 w-5" />
                3D Visualization
              </CardTitle>
            </CardHeader>
            <CardContent className="h-full p-0">
              {currentGeometry ? (
                <ScaffoldViewer
                  mesh={currentGeometry}
                  showComparison={showComparison}
                  comparisonMesh={initialGeometry}
                  kecParameters={targetParameters}
                  optimizationState={optimizationState}
                />
              ) : (
                <div className="h-full flex items-center justify-center text-muted-foreground">
                  No geometry loaded
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right sidebar - Analysis */}
        <div className="space-y-4">
          <Tabs value={selectedView} onValueChange={(value) => setSelectedView(value as any)}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="3d">3D</TabsTrigger>
              <TabsTrigger value="pareto">Pareto</TabsTrigger>
              <TabsTrigger value="convergence">Convergence</TabsTrigger>
            </TabsList>
            
            <TabsContent value="3d" className="mt-4">
              <ParameterEditor
                parameters={targetParameters}
                onParametersChange={setTargetParameters}
                disabled={optimizationState.isRunning}
              />
            </TabsContent>
            
            <TabsContent value="pareto" className="mt-4">
              {renderParetoFront()}
            </TabsContent>
            
            <TabsContent value="convergence" className="mt-4">
              {renderConvergenceHistory()}
            </TabsContent>
          </Tabs>
        </div>
      </div>

      {/* Error display */}
      {error && (
        <Card className="border-destructive">
          <CardContent className="pt-6">
            <div className="flex items-center gap-2 text-destructive">
              <AlertCircle className="h-4 w-4" />
              <span className="font-medium">Optimization Error</span>
            </div>
            <p className="text-sm text-muted-foreground mt-1">{error}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
