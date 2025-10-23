'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Microscope, 
  FlaskConical, 
  Activity, 
  BarChart3, 
  Settings, 
  CheckCircle, 
  XCircle, 
  AlertTriangle,
  Brain,
  Zap,
  Target,
  TrendingUp,
  Database,
  Play,
  Download,
  Upload
} from 'lucide-react';

interface KECParameters {
  // Curvatura
  mean_curvature_um: number;
  gaussian_curvature_um2: number;
  curvature_anisotropy: number;
  
  // Entropia
  structural_entropy: number;
  pore_entropy: number;
  connectivity_entropy: number;
  entropy_uniformity: number;
  
  // Coerência
  structural_coherence: number;
  pore_coherence: number;
  spatial_coherence: number;
  coherence_consistency: number;
}

interface ValidationResult {
  success: boolean;
  message: string;
  data?: any;
  error?: string;
}

interface SystemStatus {
  status: string;
  service: string;
  version: string;
  modules: Record<string, string>;
}

export default function KECValidationDashboard() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [activeTab, setActiveTab] = useState('microct');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<Record<string, ValidationResult>>({});
  
  // Form states
  const [microctData, setMicroctData] = useState({
    sample_id: '',
    material_type: 'PCL',
    voxel_size_um: 10.0,
    image_dimensions: [512, 512, 512],
    bit_depth: 16,
    threshold_method: 'Otsu',
    porosity_percent: 75.0,
    connectivity_percent: 85.0,
    tortuosity_mean: 1.5,
    aspect_ratio_mean: 1.8,
    sphericity_mean: 0.65,
    surface_area_mm2: 1250.0,
    ...getDefaultKECParameters()
  });

  const [scaffoldData, setScaffoldData] = useState({
    sample_id: '',
    material_type: 'PCL',
    youngs_modulus_mpa: 12.5,
    compressive_strength_mpa: 2.8,
    tensile_strength_mpa: 1.2,
    degradation_rate_percent_day: 5.2,
    mass_loss_50_percent_days: 15.8,
    cell_viability_percent: 95.2,
    cell_adhesion_percent: 88.5,
    inflammatory_response_score: 0.1,
    ...getDefaultKECParameters()
  });

  const [cfdData, setCfdData] = useState({
    sample_id: '',
    material_type: 'PCL',
    velocity_magnitude_ms: 0.025,
    pressure_drop_pa: 1250.0,
    permeability_m2: 1.2e-10,
    tortuosity: 1.45,
    ...getDefaultKECParameters()
  });

  const [pbpkData, setPbpkData] = useState({
    sample_id: '',
    material_type: 'PCL',
    cmax_mg_l: 4.5,
    tmax_h: 0.75,
    auc_mg_h_l: 12.3,
    half_life_h: 0.3,
    clearance_l_h: 35.0,
    vd_l: 170.0,
    ...getDefaultKECParameters()
  });

  function getDefaultKECParameters(): KECParameters {
    return {
      mean_curvature_um: 0.012,
      gaussian_curvature_um2: 0.0008,
      curvature_anisotropy: 0.25,
      structural_entropy: 4.2,
      pore_entropy: 3.8,
      connectivity_entropy: 2.9,
      entropy_uniformity: 0.75,
      structural_coherence: 0.82,
      pore_coherence: 0.78,
      spatial_coherence: 0.85,
      coherence_consistency: 0.80
    };
  }

  useEffect(() => {
    checkSystemStatus();
  }, []);

  const checkSystemStatus = async () => {
    try {
      const response = await fetch('/api/v1/kec-validation/health');
      const data = await response.json();
      setSystemStatus(data);
    } catch (error) {
      console.error('Error checking system status:', error);
    }
  };

  const runValidation = async (type: string, data: any) => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/v1/kec-validation/${type}/validate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      
      const result = await response.json();
      setResults(prev => ({ ...prev, [type]: result }));
    } catch (error) {
      setResults(prev => ({ 
        ...prev, 
        [type]: { 
          success: false, 
          message: 'Validation failed', 
          error: error instanceof Error ? error.message : 'Unknown error' 
        } 
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy':
      case 'available':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'unavailable':
        return <XCircle className="h-4 w-4 text-red-500" />;
      default:
        return <AlertTriangle className="h-4 w-4 text-yellow-500" />;
    }
  };

  const getResultIcon = (result: ValidationResult) => {
    if (result.success) {
      return <CheckCircle className="h-5 w-5 text-green-500" />;
    } else {
      return <XCircle className="h-5 w-5 text-red-500" />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center space-y-4">
          <div className="flex items-center justify-center space-x-3">
            <Brain className="h-8 w-8 text-indigo-600" />
            <h1 className="text-4xl font-bold text-gray-900">
              KEC Validation Dashboard
            </h1>
          </div>
          <p className="text-xl text-gray-600">
            Curvatura, Entropia e Coerência - Validação de Scaffolds Biomédicos
          </p>
          <div className="flex justify-center space-x-2">
            <Badge variant="outline" className="bg-blue-100 text-blue-800">
              <Zap className="h-3 w-3 mr-1" />
              Curvatura
            </Badge>
            <Badge variant="outline" className="bg-green-100 text-green-800">
              <Activity className="h-3 w-3 mr-1" />
              Entropia
            </Badge>
            <Badge variant="outline" className="bg-purple-100 text-purple-800">
              <Target className="h-3 w-3 mr-1" />
              Coerência
            </Badge>
          </div>
        </div>

        {/* System Status */}
        {systemStatus && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Database className="h-5 w-5" />
                <span>System Status</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="flex items-center space-x-2">
                  {getStatusIcon(systemStatus.status)}
                  <span className="font-medium">Status: {systemStatus.status}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="font-medium">Version: {systemStatus.version}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="font-medium">Service: {systemStatus.service}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="font-medium">
                    Modules: {Object.keys(systemStatus.modules).length}
                  </span>
                </div>
              </div>
              <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-2">
                {Object.entries(systemStatus.modules).map(([module, status]) => (
                  <div key={module} className="flex items-center space-x-2 text-sm">
                    {getStatusIcon(status)}
                    <span className="capitalize">{module.replace(/_/g, ' ')}</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Main Validation Interface */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="microct" className="flex items-center space-x-2">
              <Microscope className="h-4 w-4" />
              <span>MicroCT</span>
            </TabsTrigger>
            <TabsTrigger value="scaffolds" className="flex items-center space-x-2">
              <FlaskConical className="h-4 w-4" />
              <span>Scaffolds</span>
            </TabsTrigger>
            <TabsTrigger value="cfd" className="flex items-center space-x-2">
              <Activity className="h-4 w-4" />
              <span>CFD</span>
            </TabsTrigger>
            <TabsTrigger value="pbpk" className="flex items-center space-x-2">
              <BarChart3 className="h-4 w-4" />
              <span>PBPK</span>
            </TabsTrigger>
          </TabsList>

          {/* MicroCT Validation */}
          <TabsContent value="microct" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Microscope className="h-5 w-5" />
                  <span>MicroCT Validation</span>
                </CardTitle>
                <CardDescription>
                  Validação de análise MicroCT com parâmetros KEC
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Basic Parameters */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Parâmetros Básicos</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="microct-sample-id">Sample ID</Label>
                        <Input
                          id="microct-sample-id"
                          value={microctData.sample_id}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, sample_id: e.target.value }))}
                          placeholder="Enter sample ID"
                        />
                      </div>
                      <div>
                        <Label htmlFor="microct-material">Material Type</Label>
                        <Input
                          id="microct-material"
                          value={microctData.material_type}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, material_type: e.target.value }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="microct-porosity">Porosity (%)</Label>
                        <Input
                          id="microct-porosity"
                          type="number"
                          value={microctData.porosity_percent}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, porosity_percent: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="microct-connectivity">Connectivity (%)</Label>
                        <Input
                          id="microct-connectivity"
                          type="number"
                          value={microctData.connectivity_percent}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, connectivity_percent: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>

                  {/* KEC Parameters */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Parâmetros KEC</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="microct-curvature">Mean Curvature (μm⁻¹)</Label>
                        <Input
                          id="microct-curvature"
                          type="number"
                          step="0.001"
                          value={microctData.mean_curvature_um}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, mean_curvature_um: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="microct-entropy">Structural Entropy (bits)</Label>
                        <Input
                          id="microct-entropy"
                          type="number"
                          step="0.1"
                          value={microctData.structural_entropy}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, structural_entropy: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="microct-coherence">Structural Coherence</Label>
                        <Input
                          id="microct-coherence"
                          type="number"
                          step="0.01"
                          min="0"
                          max="1"
                          value={microctData.structural_coherence}
                          onChange={(e) => setMicroctData(prev => ({ ...prev, structural_coherence: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex space-x-4">
                  <Button 
                    onClick={() => runValidation('microct', microctData)}
                    disabled={isLoading}
                    className="flex items-center space-x-2"
                  >
                    <Play className="h-4 w-4" />
                    <span>Run Validation</span>
                  </Button>
                  <Button variant="outline" onClick={checkSystemStatus}>
                    <Settings className="h-4 w-4 mr-2" />
                    Refresh Status
                  </Button>
                </div>

                {/* Results */}
                {results.microct && (
                  <Alert className={results.microct.success ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}>
                    <div className="flex items-center space-x-2">
                      {getResultIcon(results.microct)}
                      <AlertDescription>
                        <strong>{results.microct.message}</strong>
                        {results.microct.error && (
                          <div className="mt-2 text-sm text-red-600">
                            Error: {results.microct.error}
                          </div>
                        )}
                      </AlertDescription>
                    </div>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Scaffolds Validation */}
          <TabsContent value="scaffolds" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <FlaskConical className="h-5 w-5" />
                  <span>Scaffolds Validation</span>
                </CardTitle>
                <CardDescription>
                  Validação de propriedades de scaffolds com parâmetros KEC
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {/* Mechanical Properties */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Propriedades Mecânicas</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="scaffold-sample-id">Sample ID</Label>
                        <Input
                          id="scaffold-sample-id"
                          value={scaffoldData.sample_id}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, sample_id: e.target.value }))}
                          placeholder="Enter sample ID"
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-modulus">Young's Modulus (MPa)</Label>
                        <Input
                          id="scaffold-modulus"
                          type="number"
                          value={scaffoldData.youngs_modulus_mpa}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, youngs_modulus_mpa: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-strength">Compressive Strength (MPa)</Label>
                        <Input
                          id="scaffold-strength"
                          type="number"
                          value={scaffoldData.compressive_strength_mpa}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, compressive_strength_mpa: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>

                  {/* Biocompatibility */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Biocompatibilidade</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="scaffold-viability">Cell Viability (%)</Label>
                        <Input
                          id="scaffold-viability"
                          type="number"
                          value={scaffoldData.cell_viability_percent}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, cell_viability_percent: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-adhesion">Cell Adhesion (%)</Label>
                        <Input
                          id="scaffold-adhesion"
                          type="number"
                          value={scaffoldData.cell_adhesion_percent}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, cell_adhesion_percent: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-inflammation">Inflammatory Response</Label>
                        <Input
                          id="scaffold-inflammation"
                          type="number"
                          step="0.1"
                          value={scaffoldData.inflammatory_response_score}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, inflammatory_response_score: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>

                  {/* KEC Parameters */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Parâmetros KEC</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="scaffold-curvature">Mean Curvature (μm⁻¹)</Label>
                        <Input
                          id="scaffold-curvature"
                          type="number"
                          step="0.001"
                          value={scaffoldData.mean_curvature_um}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, mean_curvature_um: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-entropy">Structural Entropy (bits)</Label>
                        <Input
                          id="scaffold-entropy"
                          type="number"
                          step="0.1"
                          value={scaffoldData.structural_entropy}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, structural_entropy: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="scaffold-coherence">Structural Coherence</Label>
                        <Input
                          id="scaffold-coherence"
                          type="number"
                          step="0.01"
                          min="0"
                          max="1"
                          value={scaffoldData.structural_coherence}
                          onChange={(e) => setScaffoldData(prev => ({ ...prev, structural_coherence: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex space-x-4">
                  <Button 
                    onClick={() => runValidation('scaffolds', scaffoldData)}
                    disabled={isLoading}
                    className="flex items-center space-x-2"
                  >
                    <Play className="h-4 w-4" />
                    <span>Run Validation</span>
                  </Button>
                </div>

                {/* Results */}
                {results.scaffolds && (
                  <Alert className={results.scaffolds.success ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}>
                    <div className="flex items-center space-x-2">
                      {getResultIcon(results.scaffolds)}
                      <AlertDescription>
                        <strong>{results.scaffolds.message}</strong>
                        {results.scaffolds.error && (
                          <div className="mt-2 text-sm text-red-600">
                            Error: {results.scaffolds.error}
                          </div>
                        )}
                      </AlertDescription>
                    </div>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* CFD Validation */}
          <TabsContent value="cfd" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Activity className="h-5 w-5" />
                  <span>CFD Validation</span>
                </CardTitle>
                <CardDescription>
                  Validação de simulações CFD com correlação KEC
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* CFD Results */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Resultados CFD</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="cfd-sample-id">Sample ID</Label>
                        <Input
                          id="cfd-sample-id"
                          value={cfdData.sample_id}
                          onChange={(e) => setCfdData(prev => ({ ...prev, sample_id: e.target.value }))}
                          placeholder="Enter sample ID"
                        />
                      </div>
                      <div>
                        <Label htmlFor="cfd-velocity">Velocity Magnitude (m/s)</Label>
                        <Input
                          id="cfd-velocity"
                          type="number"
                          step="0.001"
                          value={cfdData.velocity_magnitude_ms}
                          onChange={(e) => setCfdData(prev => ({ ...prev, velocity_magnitude_ms: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="cfd-pressure">Pressure Drop (Pa)</Label>
                        <Input
                          id="cfd-pressure"
                          type="number"
                          value={cfdData.pressure_drop_pa}
                          onChange={(e) => setCfdData(prev => ({ ...prev, pressure_drop_pa: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="cfd-permeability">Permeability (m²)</Label>
                        <Input
                          id="cfd-permeability"
                          type="number"
                          step="1e-12"
                          value={cfdData.permeability_m2}
                          onChange={(e) => setCfdData(prev => ({ ...prev, permeability_m2: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>

                  {/* KEC Parameters */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Parâmetros KEC</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="cfd-curvature">Mean Curvature (μm⁻¹)</Label>
                        <Input
                          id="cfd-curvature"
                          type="number"
                          step="0.001"
                          value={cfdData.mean_curvature_um}
                          onChange={(e) => setCfdData(prev => ({ ...prev, mean_curvature_um: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="cfd-entropy">Structural Entropy (bits)</Label>
                        <Input
                          id="cfd-entropy"
                          type="number"
                          step="0.1"
                          value={cfdData.structural_entropy}
                          onChange={(e) => setCfdData(prev => ({ ...prev, structural_entropy: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="cfd-coherence">Structural Coherence</Label>
                        <Input
                          id="cfd-coherence"
                          type="number"
                          step="0.01"
                          min="0"
                          max="1"
                          value={cfdData.structural_coherence}
                          onChange={(e) => setCfdData(prev => ({ ...prev, structural_coherence: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex space-x-4">
                  <Button 
                    onClick={() => runValidation('cfd', cfdData)}
                    disabled={isLoading}
                    className="flex items-center space-x-2"
                  >
                    <Play className="h-4 w-4" />
                    <span>Run Validation</span>
                  </Button>
                </div>

                {/* Results */}
                {results.cfd && (
                  <Alert className={results.cfd.success ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}>
                    <div className="flex items-center space-x-2">
                      {getResultIcon(results.cfd)}
                      <AlertDescription>
                        <strong>{results.cfd.message}</strong>
                        {results.cfd.error && (
                          <div className="mt-2 text-sm text-red-600">
                            Error: {results.cfd.error}
                          </div>
                        )}
                      </AlertDescription>
                    </div>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* PBPK Validation */}
          <TabsContent value="pbpk" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <BarChart3 className="h-5 w-5" />
                  <span>PBPK Validation</span>
                </CardTitle>
                <CardDescription>
                  Validação de modelos PBPK para liberação de fármacos
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* PBPK Results */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Resultados PBPK</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="pbpk-sample-id">Sample ID</Label>
                        <Input
                          id="pbpk-sample-id"
                          value={pbpkData.sample_id}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, sample_id: e.target.value }))}
                          placeholder="Enter sample ID"
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-cmax">Cmax (mg/L)</Label>
                        <Input
                          id="pbpk-cmax"
                          type="number"
                          step="0.1"
                          value={pbpkData.cmax_mg_l}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, cmax_mg_l: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-tmax">Tmax (h)</Label>
                        <Input
                          id="pbpk-tmax"
                          type="number"
                          step="0.1"
                          value={pbpkData.tmax_h}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, tmax_h: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-auc">AUC (mg·h/L)</Label>
                        <Input
                          id="pbpk-auc"
                          type="number"
                          step="0.1"
                          value={pbpkData.auc_mg_h_l}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, auc_mg_h_l: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-half-life">Half-life (h)</Label>
                        <Input
                          id="pbpk-half-life"
                          type="number"
                          step="0.1"
                          value={pbpkData.half_life_h}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, half_life_h: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>

                  {/* KEC Parameters */}
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">Parâmetros KEC</h3>
                    <div className="space-y-3">
                      <div>
                        <Label htmlFor="pbpk-curvature">Mean Curvature (μm⁻¹)</Label>
                        <Input
                          id="pbpk-curvature"
                          type="number"
                          step="0.001"
                          value={pbpkData.mean_curvature_um}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, mean_curvature_um: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-entropy">Structural Entropy (bits)</Label>
                        <Input
                          id="pbpk-entropy"
                          type="number"
                          step="0.1"
                          value={pbpkData.structural_entropy}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, structural_entropy: parseFloat(e.target.value) }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="pbpk-coherence">Structural Coherence</Label>
                        <Input
                          id="pbpk-coherence"
                          type="number"
                          step="0.01"
                          min="0"
                          max="1"
                          value={pbpkData.structural_coherence}
                          onChange={(e) => setPbpkData(prev => ({ ...prev, structural_coherence: parseFloat(e.target.value) }))}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex space-x-4">
                  <Button 
                    onClick={() => runValidation('pbpk', pbpkData)}
                    disabled={isLoading}
                    className="flex items-center space-x-2"
                  >
                    <Play className="h-4 w-4" />
                    <span>Run Validation</span>
                  </Button>
                </div>

                {/* Results */}
                {results.pbpk && (
                  <Alert className={results.pbpk.success ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}>
                    <div className="flex items-center space-x-2">
                      {getResultIcon(results.pbpk)}
                      <AlertDescription>
                        <strong>{results.pbpk.message}</strong>
                        {results.pbpk.error && (
                          <div className="mt-2 text-sm text-red-600">
                            Error: {results.pbpk.error}
                          </div>
                        )}
                      </AlertDescription>
                    </div>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Loading Indicator */}
        {isLoading && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="flex items-center space-x-3">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-indigo-600"></div>
                <span className="text-lg font-medium">Running Validation...</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
