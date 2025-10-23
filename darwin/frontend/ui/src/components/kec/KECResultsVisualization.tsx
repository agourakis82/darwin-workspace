'use client';

import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  TrendingUp, 
  TrendingDown, 
  Target, 
  Zap, 
  Activity, 
  Brain,
  CheckCircle,
  XCircle,
  AlertTriangle,
  BarChart3,
  PieChart,
  LineChart
} from 'lucide-react';

interface KECResults {
  curvature: {
    mean_curvature_um: number;
    gaussian_curvature_um2: number;
    curvature_anisotropy: number;
    validation_status: 'excellent' | 'good' | 'acceptable' | 'needs_improvement';
    rmse: number;
    correlation: number;
  };
  entropy: {
    structural_entropy: number;
    pore_entropy: number;
    connectivity_entropy: number;
    entropy_uniformity: number;
    validation_status: 'excellent' | 'good' | 'acceptable' | 'needs_improvement';
    rmse: number;
    correlation: number;
  };
  coherence: {
    structural_coherence: number;
    pore_coherence: number;
    spatial_coherence: number;
    coherence_consistency: number;
    validation_status: 'excellent' | 'good' | 'acceptable' | 'needs_improvement';
    rmse: number;
    correlation: number;
  };
  overall_accuracy: number;
  kec_validation_status: string;
  validation_status: string;
}

interface KECResultsVisualizationProps {
  results: KECResults;
  sampleId: string;
  materialType: string;
}

export default function KECResultsVisualization({ 
  results, 
  sampleId, 
  materialType 
}: KECResultsVisualizationProps) {
  
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'excellent':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'good':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      case 'acceptable':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'needs_improvement':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'excellent':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'good':
        return <CheckCircle className="h-4 w-4 text-blue-600" />;
      case 'acceptable':
        return <AlertTriangle className="h-4 w-4 text-yellow-600" />;
      case 'needs_improvement':
        return <XCircle className="h-4 w-4 text-red-600" />;
      default:
        return <AlertTriangle className="h-4 w-4 text-gray-600" />;
    }
  };

  const getAccuracyColor = (accuracy: number) => {
    if (accuracy >= 95) return 'text-green-600';
    if (accuracy >= 85) return 'text-blue-600';
    if (accuracy >= 75) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Brain className="h-6 w-6 text-indigo-600" />
            <span>KEC Validation Results</span>
          </CardTitle>
          <CardDescription>
            Sample: {sampleId} | Material: {materialType}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className={`text-3xl font-bold ${getAccuracyColor(results.overall_accuracy)}`}>
                {results.overall_accuracy.toFixed(1)}%
              </div>
              <div className="text-sm text-gray-600">Overall Accuracy</div>
            </div>
            <div className="text-center">
              <Badge className={getStatusColor(results.kec_validation_status)}>
                {getStatusIcon(results.kec_validation_status)}
                <span className="ml-1 capitalize">{results.kec_validation_status}</span>
              </Badge>
              <div className="text-sm text-gray-600 mt-1">KEC Status</div>
            </div>
            <div className="text-center">
              <Badge className={getStatusColor(results.validation_status)}>
                {getStatusIcon(results.validation_status)}
                <span className="ml-1 capitalize">{results.validation_status}</span>
              </Badge>
              <div className="text-sm text-gray-600 mt-1">Validation Status</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* KEC Parameters Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Curvatura */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Zap className="h-5 w-5 text-blue-600" />
              <span>Curvatura</span>
            </CardTitle>
            <CardDescription>
              Análise de curvatura local e global
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Mean Curvature</span>
                <span className="text-sm text-gray-600">
                  {results.curvature.mean_curvature_um.toFixed(3)} μm⁻¹
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Gaussian Curvature</span>
                <span className="text-sm text-gray-600">
                  {results.curvature.gaussian_curvature_um2.toFixed(6)} μm⁻²
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Anisotropy</span>
                <span className="text-sm text-gray-600">
                  {results.curvature.curvature_anisotropy.toFixed(3)}
                </span>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>RMSE</span>
                <span>{results.curvature.rmse.toFixed(3)}</span>
              </div>
              <Progress 
                value={(1 - results.curvature.rmse / 10) * 100} 
                className="h-2"
              />
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Correlation</span>
                <span>{results.curvature.correlation.toFixed(3)}</span>
              </div>
              <Progress 
                value={results.curvature.correlation * 100} 
                className="h-2"
              />
            </div>
            
            <Badge className={getStatusColor(results.curvature.validation_status)}>
              {getStatusIcon(results.curvature.validation_status)}
              <span className="ml-1 capitalize">{results.curvature.validation_status}</span>
            </Badge>
          </CardContent>
        </Card>

        {/* Entropia */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5 text-green-600" />
              <span>Entropia</span>
            </CardTitle>
            <CardDescription>
              Medição da complexidade e desordem estrutural
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Structural Entropy</span>
                <span className="text-sm text-gray-600">
                  {results.entropy.structural_entropy.toFixed(2)} bits
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Pore Entropy</span>
                <span className="text-sm text-gray-600">
                  {results.entropy.pore_entropy.toFixed(2)} bits
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Connectivity Entropy</span>
                <span className="text-sm text-gray-600">
                  {results.entropy.connectivity_entropy.toFixed(2)} bits
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Uniformity</span>
                <span className="text-sm text-gray-600">
                  {results.entropy.entropy_uniformity.toFixed(3)}
                </span>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>RMSE</span>
                <span>{results.entropy.rmse.toFixed(3)}</span>
              </div>
              <Progress 
                value={(1 - results.entropy.rmse / 10) * 100} 
                className="h-2"
              />
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Correlation</span>
                <span>{results.entropy.correlation.toFixed(3)}</span>
              </div>
              <Progress 
                value={results.entropy.correlation * 100} 
                className="h-2"
              />
            </div>
            
            <Badge className={getStatusColor(results.entropy.validation_status)}>
              {getStatusIcon(results.entropy.validation_status)}
              <span className="ml-1 capitalize">{results.entropy.validation_status}</span>
            </Badge>
          </CardContent>
        </Card>

        {/* Coerência */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Target className="h-5 w-5 text-purple-600" />
              <span>Coerência</span>
            </CardTitle>
            <CardDescription>
              Avaliação da consistência e homogeneidade estrutural
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Structural Coherence</span>
                <span className="text-sm text-gray-600">
                  {results.coherence.structural_coherence.toFixed(3)}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Pore Coherence</span>
                <span className="text-sm text-gray-600">
                  {results.coherence.pore_coherence.toFixed(3)}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Spatial Coherence</span>
                <span className="text-sm text-gray-600">
                  {results.coherence.spatial_coherence.toFixed(3)}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium">Consistency</span>
                <span className="text-sm text-gray-600">
                  {results.coherence.coherence_consistency.toFixed(3)}
                </span>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>RMSE</span>
                <span>{results.coherence.rmse.toFixed(3)}</span>
              </div>
              <Progress 
                value={(1 - results.coherence.rmse / 10) * 100} 
                className="h-2"
              />
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Correlation</span>
                <span>{results.coherence.correlation.toFixed(3)}</span>
              </div>
              <Progress 
                value={results.coherence.correlation * 100} 
                className="h-2"
              />
            </div>
            
            <Badge className={getStatusColor(results.coherence.validation_status)}>
              {getStatusIcon(results.coherence.validation_status)}
              <span className="ml-1 capitalize">{results.coherence.validation_status}</span>
            </Badge>
          </CardContent>
        </Card>
      </div>

      {/* Summary Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* KEC Parameters Comparison */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <BarChart3 className="h-5 w-5" />
              <span>KEC Parameters Comparison</span>
            </CardTitle>
            <CardDescription>
              Comparação dos parâmetros KEC com valores de referência
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Curvatura Accuracy</span>
                  <span>{((1 - results.curvature.rmse / 10) * 100).toFixed(1)}%</span>
                </div>
                <Progress 
                  value={(1 - results.curvature.rmse / 10) * 100} 
                  className="h-2"
                />
              </div>
              
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Entropia Accuracy</span>
                  <span>{((1 - results.entropy.rmse / 10) * 100).toFixed(1)}%</span>
                </div>
                <Progress 
                  value={(1 - results.entropy.rmse / 10) * 100} 
                  className="h-2"
                />
              </div>
              
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Coerência Accuracy</span>
                  <span>{((1 - results.coherence.rmse / 10) * 100).toFixed(1)}%</span>
                </div>
                <Progress 
                  value={(1 - results.coherence.rmse / 10) * 100} 
                  className="h-2"
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Validation Metrics */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <PieChart className="h-5 w-5" />
              <span>Validation Metrics</span>
            </CardTitle>
            <CardDescription>
              Métricas de validação e qualidade
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">
                    {results.curvature.correlation.toFixed(3)}
                  </div>
                  <div className="text-sm text-gray-600">Curvatura R²</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">
                    {results.entropy.correlation.toFixed(3)}
                  </div>
                  <div className="text-sm text-gray-600">Entropia R²</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600">
                    {results.coherence.correlation.toFixed(3)}
                  </div>
                  <div className="text-sm text-gray-600">Coerência R²</div>
                </div>
                <div className="text-center">
                  <div className={`text-2xl font-bold ${getAccuracyColor(results.overall_accuracy)}`}>
                    {results.overall_accuracy.toFixed(1)}%
                  </div>
                  <div className="text-sm text-gray-600">Overall</div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recommendations */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <TrendingUp className="h-5 w-5" />
            <span>Recommendations</span>
          </CardTitle>
          <CardDescription>
            Sugestões para melhoria baseadas na análise KEC
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {results.overall_accuracy >= 95 && (
              <div className="flex items-start space-x-2 p-3 bg-green-50 rounded-lg">
                <CheckCircle className="h-5 w-5 text-green-600 mt-0.5" />
                <div>
                  <div className="font-medium text-green-800">Excellent Performance</div>
                  <div className="text-sm text-green-700">
                    All KEC parameters are within excellent ranges. The scaffold shows optimal 
                    curvature, entropy, and coherence characteristics.
                  </div>
                </div>
              </div>
            )}
            
            {results.overall_accuracy >= 85 && results.overall_accuracy < 95 && (
              <div className="flex items-start space-x-2 p-3 bg-blue-50 rounded-lg">
                <CheckCircle className="h-5 w-5 text-blue-600 mt-0.5" />
                <div>
                  <div className="font-medium text-blue-800">Good Performance</div>
                  <div className="text-sm text-blue-700">
                    KEC parameters are within acceptable ranges. Consider minor optimizations 
                    for improved performance.
                  </div>
                </div>
              </div>
            )}
            
            {results.overall_accuracy >= 75 && results.overall_accuracy < 85 && (
              <div className="flex items-start space-x-2 p-3 bg-yellow-50 rounded-lg">
                <AlertTriangle className="h-5 w-5 text-yellow-600 mt-0.5" />
                <div>
                  <div className="font-medium text-yellow-800">Acceptable Performance</div>
                  <div className="text-sm text-yellow-700">
                    KEC parameters are within acceptable ranges but could benefit from 
                    optimization. Review manufacturing parameters.
                  </div>
                </div>
              </div>
            )}
            
            {results.overall_accuracy < 75 && (
              <div className="flex items-start space-x-2 p-3 bg-red-50 rounded-lg">
                <XCircle className="h-5 w-5 text-red-600 mt-0.5" />
                <div>
                  <div className="font-medium text-red-800">Needs Improvement</div>
                  <div className="text-sm text-red-700">
                    KEC parameters indicate significant issues. Review manufacturing process, 
                    material composition, and structural design.
                  </div>
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
