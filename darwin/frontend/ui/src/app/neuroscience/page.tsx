"use client";

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { 
  Brain, 
  Activity, 
  Zap, 
  Cpu, 
  Play, 
  Pause, 
  RotateCcw,
  Download,
  Upload,
  Settings,
  BarChart3,
  Eye,
  Headphones,
  Network,
  Microscope,
  Target
} from "lucide-react";
import Plot from 'react-plotly.js';

interface NeuralData {
  id: string;
  type: 'eeg' | 'fmri' | 'spike' | 'lfp';
  channels: number;
  samplingRate: number;
  duration: number;
  timestamp: Date;
}

interface NeuralAnalysis {
  id: string;
  dataId: string;
  type: 'connectivity' | 'activation' | 'oscillations' | 'plasticity';
  results: Record<string, any>;
  timestamp: Date;
}

interface NeuralNetwork {
  id: string;
  name: string;
  neurons: number;
  connections: number;
  topology: 'random' | 'small_world' | 'scale_free' | 'layered';
  model: 'lif' | 'izhikevich' | 'wilson_cowan';
  created: Date;
}

interface SimulationResult {
  id: string;
  networkId: string;
  duration: number;
  results: {
    spikeTimes: number[][];
    firingRates: number[];
    connectivity: number[][];
    synchrony: number;
  };
  timestamp: Date;
}

const NeuroscienceDashboard: React.FC = () => {
  const [neuralData, setNeuralData] = useState<NeuralData[]>([]);
  const [analyses, setAnalyses] = useState<NeuralAnalysis[]>([]);
  const [networks, setNetworks] = useState<NeuralNetwork[]>([]);
  const [simulations, setSimulations] = useState<SimulationResult[]>([]);
  const [selectedData, setSelectedData] = useState<NeuralData | null>(null);
  const [selectedNetwork, setSelectedNetwork] = useState<NeuralNetwork | null>(null);

  // EEG Analysis State
  const [eegParams, setEegParams] = useState({
    channels: 64,
    samplingRate: 250,
    duration: 10,
    frequencyBands: {
      delta: [0.5, 4],
      theta: [4, 8],
      alpha: [8, 13],
      beta: [13, 30],
      gamma: [30, 100]
    }
  });

  // fMRI Analysis State
  const [fmriParams, setFmriParams] = useState({
    tr: 2.0,
    voxelSize: [3, 3, 3],
    volumes: 200,
    preprocessing: {
      motionCorrection: true,
      sliceTiming: true,
      normalization: true,
      smoothing: true
    }
  });

  // Neural Network State
  const [networkParams, setNetworkParams] = useState({
    neurons: 100,
    topology: 'small_world' as const,
    model: 'lif' as const,
    connectivity: 0.1,
    simulationTime: 1000,
    timeStep: 0.1
  });

  const [results, setResults] = useState({
    eeg: {},
    fmri: {},
    network: {}
  });

  const [plotData, setPlotData] = useState<any>({
    eeg: { x: [], y: [] },
    fmri: { x: [], y: [] },
    network: { x: [], y: [] }
  });

  // Initialize with sample data
  useEffect(() => {
    const sampleData: NeuralData = {
      id: '1',
      type: 'eeg',
      channels: 64,
      samplingRate: 250,
      duration: 10,
      timestamp: new Date()
    };

    const sampleNetwork: NeuralNetwork = {
      id: '1',
      name: 'Default Network',
      neurons: 100,
      connections: 500,
      topology: 'small_world',
      model: 'lif',
      created: new Date()
    };

    setNeuralData([sampleData]);
    setNetworks([sampleNetwork]);
    setSelectedData(sampleData);
    setSelectedNetwork(sampleNetwork);
  }, []);

  // EEG Analysis Functions
  const analyzeEEG = async () => {
    if (!selectedData) return;

    try {
      const response = await fetch('/api/neuroscience/analyze_eeg', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          data: selectedData,
          parameters: eegParams
        })
      });
      
      const data = await response.json();
      
      const newAnalysis: NeuralAnalysis = {
        id: Date.now().toString(),
        dataId: selectedData.id,
        type: 'connectivity',
        results: data.results,
        timestamp: new Date()
      };
      
      setAnalyses(prev => [newAnalysis, ...prev]);
      setResults(prev => ({ ...prev, eeg: data.results }));
      
      // Generate power spectrum plot
      const powerData = generatePowerSpectrum(data.results);
      setPlotData(prev => ({ ...prev, eeg: powerData }));
      
    } catch (error) {
      console.error('Error analyzing EEG:', error);
    }
  };

  // fMRI Analysis Functions
  const analyzeFMRI = async () => {
    try {
      const response = await fetch('/api/neuroscience/analyze_fmri', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          parameters: fmriParams
        })
      });
      
      const data = await response.json();
      
      const newAnalysis: NeuralAnalysis = {
        id: Date.now().toString(),
        dataId: 'fmri',
        type: 'activation',
        results: data.results,
        timestamp: new Date()
      };
      
      setAnalyses(prev => [newAnalysis, ...prev]);
      setResults(prev => ({ ...prev, fmri: data.results }));
      
      // Generate activation map
      const activationData = generateActivationMap(data.results);
      setPlotData(prev => ({ ...prev, fmri: activationData }));
      
    } catch (error) {
      console.error('Error analyzing fMRI:', error);
    }
  };

  // Neural Network Simulation Functions
  const simulateNetwork = async () => {
    if (!selectedNetwork) return;

    try {
      const response = await fetch('/api/neuroscience/simulate_neural_network', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          network: selectedNetwork,
          parameters: networkParams
        })
      });
      
      const data = await response.json();
      
      const newSimulation: SimulationResult = {
        id: Date.now().toString(),
        networkId: selectedNetwork.id,
        duration: networkParams.simulationTime,
        results: data.results,
        timestamp: new Date()
      };
      
      setSimulations(prev => [newSimulation, ...prev]);
      setResults(prev => ({ ...prev, network: data.results }));
      
      // Generate raster plot
      const rasterData = generateRasterPlot(data.results.spikeTimes);
      setPlotData(prev => ({ ...prev, network: rasterData }));
      
    } catch (error) {
      console.error('Error simulating network:', error);
    }
  };

  // Helper functions for plot generation
  const generatePowerSpectrum = (results: any) => {
    const frequencies = results.frequencies || Array.from({length: 50}, (_, i) => i * 2);
    const power = results.power || frequencies.map((f: number) => Math.exp(-f/20) * Math.random());
    
    return { x: frequencies, y: power };
  };

  const generateActivationMap = (results: any) => {
    const regions = results.regions || ['Prefrontal', 'Motor', 'Sensory', 'Visual', 'Auditory'];
    const activation = results.activation || regions.map(() => Math.random() * 2 - 1);
    
    return { x: regions, y: activation };
  };

  const generateRasterPlot = (spikeTimes: number[][]) => {
    const x = [];
    const y = [];
    
    spikeTimes.forEach((neuronSpikes, neuronId) => {
      neuronSpikes.forEach(spikeTime => {
        x.push(spikeTime);
        y.push(neuronId);
      });
    });
    
    return { x, y };
  };

  // Network manipulation functions
  const createNetwork = () => {
    const newNetwork: NeuralNetwork = {
      id: Date.now().toString(),
      name: `Network ${networks.length + 1}`,
      neurons: networkParams.neurons,
      connections: Math.floor(networkParams.neurons * networkParams.neurons * networkParams.connectivity),
      topology: networkParams.topology,
      model: networkParams.model,
      created: new Date()
    };

    setNetworks(prev => [newNetwork, ...prev]);
    setSelectedNetwork(newNetwork);
  };

  const uploadData = (type: NeuralData['type']) => {
    const newData: NeuralData = {
      id: Date.now().toString(),
      type,
      channels: type === 'eeg' ? 64 : type === 'fmri' ? 1 : 1,
      samplingRate: type === 'eeg' ? 250 : type === 'fmri' ? 0.5 : 1000,
      duration: 10,
      timestamp: new Date()
    };

    setNeuralData(prev => [newData, ...prev]);
    setSelectedData(newData);
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Brain className="h-8 w-8 text-green-600" />
            Neuroscience Dashboard
          </h1>
          <p className="text-muted-foreground">
            Neural data analysis, brain imaging, and computational neuroscience
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="flex items-center gap-1">
            <Activity className="h-3 w-3" />
            {neuralData.length} Datasets
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <Network className="h-3 w-3" />
            {networks.length} Networks
          </Badge>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Main Content */}
      <Tabs defaultValue="data" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="data" className="flex items-center gap-2">
            <Microscope className="h-4 w-4" />
            Neural Data Analysis
          </TabsTrigger>
          <TabsTrigger value="imaging" className="flex items-center gap-2">
            <Eye className="h-4 w-4" />
            Brain Imaging
          </TabsTrigger>
          <TabsTrigger value="modeling" className="flex items-center gap-2">
            <Cpu className="h-4 w-4" />
            Neural Modeling
          </TabsTrigger>
        </TabsList>

        {/* Neural Data Analysis Tab */}
        <TabsContent value="data" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Data Selection */}
            <Card>
              <CardHeader>
                <CardTitle>Neural Data</CardTitle>
                <CardDescription>
                  Select and analyze neural data
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Data Upload */}
                <div>
                  <Label>Upload New Data</Label>
                  <div className="flex gap-2 mt-2">
                    <Button onClick={() => uploadData('eeg')} variant="outline" size="sm">
                      <Headphones className="h-4 w-4 mr-2" />
                      EEG
                    </Button>
                    <Button onClick={() => uploadData('spike')} variant="outline" size="sm">
                      <Zap className="h-4 w-4 mr-2" />
                      Spike
                    </Button>
                    <Button onClick={() => uploadData('lfp')} variant="outline" size="sm">
                      <Activity className="h-4 w-4 mr-2" />
                      LFP
                    </Button>
                  </div>
                </div>

                {/* Data Selection */}
                <div>
                  <Label>Select Dataset</Label>
                  <div className="space-y-2 mt-2">
                    {neuralData.map((data) => (
                      <div
                        key={data.id}
                        className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                          selectedData?.id === data.id ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'
                        }`}
                        onClick={() => setSelectedData(data)}
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="font-medium">{data.type.toUpperCase()}</div>
                            <div className="text-sm text-muted-foreground">
                              {data.channels} channels, {data.samplingRate}Hz, {data.duration}s
                            </div>
                          </div>
                          <Badge variant="outline">{data.type}</Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Analysis Controls */}
                {selectedData && (
                  <div className="space-y-4">
                    <Separator />
                    <div>
                      <Label>Analysis Parameters</Label>
                      <div className="grid grid-cols-2 gap-4 mt-2">
                        <div>
                          <Label htmlFor="channels">Channels</Label>
                          <Input
                            id="channels"
                            type="number"
                            value={eegParams.channels}
                            onChange={(e) => setEegParams(prev => ({
                              ...prev,
                              channels: parseInt(e.target.value)
                            }))}
                          />
                        </div>
                        <div>
                          <Label htmlFor="samplingRate">Sampling Rate (Hz)</Label>
                          <Input
                            id="samplingRate"
                            type="number"
                            value={eegParams.samplingRate}
                            onChange={(e) => setEegParams(prev => ({
                              ...prev,
                              samplingRate: parseInt(e.target.value)
                            }))}
                          />
                        </div>
                      </div>
                    </div>
                    <Button onClick={analyzeEEG} className="w-full">
                      <Activity className="h-4 w-4 mr-2" />
                      Analyze Data
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Analysis Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.eeg).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.eeg).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-green-600">
                          {Array.isArray(value) ? `${value.length} items` : 
                           typeof value === 'number' ? value.toFixed(3) : 
                           String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No analysis results yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Power Spectrum Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Power Spectrum</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.eeg.x,
                    y: plotData.eeg.y,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Power',
                    line: { color: 'green', width: 2 }
                  }
                ]}
                layout={{
                  title: 'EEG Power Spectrum',
                  xaxis: { title: 'Frequency (Hz)' },
                  yaxis: { title: 'Power (μV²/Hz)' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Brain Imaging Tab */}
        <TabsContent value="imaging" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Parameters */}
            <Card>
              <CardHeader>
                <CardTitle>fMRI Analysis Parameters</CardTitle>
                <CardDescription>
                  Configure fMRI preprocessing and analysis
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="tr">TR (s)</Label>
                    <Input
                      id="tr"
                      type="number"
                      step="0.1"
                      value={fmriParams.tr}
                      onChange={(e) => setFmriParams(prev => ({
                        ...prev,
                        tr: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="volumes">Volumes</Label>
                    <Input
                      id="volumes"
                      type="number"
                      value={fmriParams.volumes}
                      onChange={(e) => setFmriParams(prev => ({
                        ...prev,
                        volumes: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                </div>
                
                <div>
                  <Label>Preprocessing Steps</Label>
                  <div className="space-y-2 mt-2">
                    {Object.entries(fmriParams.preprocessing).map(([key, value]) => (
                      <div key={key} className="flex items-center space-x-2">
                        <input
                          type="checkbox"
                          id={key}
                          checked={value}
                          onChange={(e) => setFmriParams(prev => ({
                            ...prev,
                            preprocessing: {
                              ...prev.preprocessing,
                              [key]: e.target.checked
                            }
                          }))}
                        />
                        <Label htmlFor={key} className="capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}
                        </Label>
                      </div>
                    ))}
                  </div>
                </div>

                <Button onClick={analyzeFMRI} className="w-full">
                  <Eye className="h-4 w-4 mr-2" />
                  Analyze fMRI
                </Button>
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>fMRI Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.fmri).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.fmri).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-blue-600">
                          {Array.isArray(value) ? `${value.length} items` : 
                           typeof value === 'number' ? value.toFixed(3) : 
                           String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No fMRI results yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Activation Map */}
          <Card>
            <CardHeader>
              <CardTitle>Brain Activation Map</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.fmri.x,
                    y: plotData.fmri.y,
                    type: 'bar',
                    name: 'Activation',
                    marker: { color: 'blue' }
                  }
                ]}
                layout={{
                  title: 'Regional Brain Activation',
                  xaxis: { title: 'Brain Region' },
                  yaxis: { title: 'Activation (Z-score)' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Neural Modeling Tab */}
        <TabsContent value="modeling" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Network Builder */}
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Neural Network Builder</CardTitle>
                    <CardDescription>
                      Create and configure neural networks
                    </CardDescription>
                  </div>
                  <Button onClick={createNetwork} variant="outline" size="sm">
                    New Network
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Network Selection */}
                <div>
                  <Label>Select Network</Label>
                  <div className="space-y-2 mt-2">
                    {networks.map((network) => (
                      <div
                        key={network.id}
                        className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                          selectedNetwork?.id === network.id ? 'border-purple-500 bg-purple-50' : 'hover:bg-gray-50'
                        }`}
                        onClick={() => setSelectedNetwork(network)}
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="font-medium">{network.name}</div>
                            <div className="text-sm text-muted-foreground">
                              {network.neurons} neurons, {network.connections} connections
                            </div>
                          </div>
                          <div className="flex gap-1">
                            <Badge variant="outline">{network.topology}</Badge>
                            <Badge variant="outline">{network.model}</Badge>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Network Parameters */}
                {selectedNetwork && (
                  <div className="space-y-4">
                    <Separator />
                    <div>
                      <Label>Network Parameters</Label>
                      <div className="grid grid-cols-2 gap-4 mt-2">
                        <div>
                          <Label htmlFor="neurons">Neurons</Label>
                          <Input
                            id="neurons"
                            type="number"
                            value={networkParams.neurons}
                            onChange={(e) => setNetworkParams(prev => ({
                              ...prev,
                              neurons: parseInt(e.target.value)
                            }))}
                          />
                        </div>
                        <div>
                          <Label htmlFor="connectivity">Connectivity</Label>
                          <Input
                            id="connectivity"
                            type="number"
                            step="0.01"
                            min="0"
                            max="1"
                            value={networkParams.connectivity}
                            onChange={(e) => setNetworkParams(prev => ({
                              ...prev,
                              connectivity: parseFloat(e.target.value)
                            }))}
                          />
                        </div>
                        <div>
                          <Label htmlFor="topology">Topology</Label>
                          <select
                            id="topology"
                            className="w-full p-2 border rounded-md"
                            value={networkParams.topology}
                            onChange={(e) => setNetworkParams(prev => ({
                              ...prev,
                              topology: e.target.value as any
                            }))}
                          >
                            <option value="random">Random</option>
                            <option value="small_world">Small World</option>
                            <option value="scale_free">Scale Free</option>
                            <option value="layered">Layered</option>
                          </select>
                        </div>
                        <div>
                          <Label htmlFor="model">Neuron Model</Label>
                          <select
                            id="model"
                            className="w-full p-2 border rounded-md"
                            value={networkParams.model}
                            onChange={(e) => setNetworkParams(prev => ({
                              ...prev,
                              model: e.target.value as any
                            }))}
                          >
                            <option value="lif">Leaky Integrate-and-Fire</option>
                            <option value="izhikevich">Izhikevich</option>
                            <option value="wilson_cowan">Wilson-Cowan</option>
                          </select>
                        </div>
                      </div>
                    </div>
                    <Button onClick={simulateNetwork} className="w-full">
                      <Cpu className="h-4 w-4 mr-2" />
                      Simulate Network
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Simulation Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.network).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.network).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-purple-600">
                          {Array.isArray(value) ? `${value.length} items` : 
                           typeof value === 'number' ? value.toFixed(3) : 
                           String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No simulation results yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Raster Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Neural Activity Raster Plot</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.network.x,
                    y: plotData.network.y,
                    type: 'scatter',
                    mode: 'markers',
                    name: 'Spikes',
                    marker: { size: 2, color: 'purple' }
                  }
                ]}
                layout={{
                  title: 'Neural Spike Times',
                  xaxis: { title: 'Time (ms)' },
                  yaxis: { title: 'Neuron ID' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Recent Analyses */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Recent Analyses
          </CardTitle>
        </CardHeader>
        <CardContent>
          {analyses.length > 0 ? (
            <div className="space-y-2">
              {analyses.slice(0, 5).map((analysis) => (
                <div key={analysis.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    <Badge variant="outline">{analysis.type}</Badge>
                    <span className="text-sm text-muted-foreground">
                      {analysis.timestamp.toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button variant="ghost" size="sm">
                      <Download className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      View Results
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">
              No analyses performed yet. Upload data and run analyses to see results.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default NeuroscienceDashboard;



