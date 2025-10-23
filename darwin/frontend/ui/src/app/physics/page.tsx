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
  Calculator, 
  Zap, 
  Thermometer, 
  Atom, 
  Play, 
  Pause, 
  RotateCcw,
  Download,
  Upload,
  Settings,
  BarChart3,
  Activity
} from "lucide-react";
import Plot from 'react-plotly.js';

interface PhysicsCalculation {
  id: string;
  type: 'classical' | 'thermodynamics' | 'quantum';
  parameters: Record<string, number>;
  results: Record<string, number>;
  timestamp: Date;
}

interface SimulationState {
  isRunning: boolean;
  progress: number;
  currentStep: number;
  totalSteps: number;
}

const PhysicsDashboard: React.FC = () => {
  const [calculations, setCalculations] = useState<PhysicsCalculation[]>([]);
  const [simulationState, setSimulationState] = useState<SimulationState>({
    isRunning: false,
    progress: 0,
    currentStep: 0,
    totalSteps: 100
  });

  // Classical Mechanics State
  const [classicalParams, setClassicalParams] = useState({
    mass: 1.0,
    velocity: 10.0,
    angle: 45.0,
    gravity: 9.81,
    time: 2.0
  });

  // Thermodynamics State
  const [thermoParams, setThermoParams] = useState({
    temperature: 300.0,
    pressure: 101325.0,
    volume: 0.001,
    moles: 1.0,
    specificHeat: 1000.0
  });

  // Quantum Mechanics State
  const [quantumParams, setQuantumParams] = useState({
    n: 1,
    l: 0,
    m: 0,
    potential: 0.0,
    mass: 9.109e-31
  });

  const [results, setResults] = useState({
    classical: {},
    thermodynamics: {},
    quantum: {}
  });

  const [plotData, setPlotData] = useState<any>({
    classical: { x: [], y: [], z: [] },
    thermodynamics: { x: [], y: [] },
    quantum: { x: [], y: [] }
  });

  // Classical Mechanics Calculations
  const calculateClassicalMechanics = async () => {
    try {
      const response = await fetch('/api/physics/classical_mechanics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(classicalParams)
      });
      
      const data = await response.json();
      
      const newCalculation: PhysicsCalculation = {
        id: Date.now().toString(),
        type: 'classical',
        parameters: classicalParams,
        results: data.results,
        timestamp: new Date()
      };
      
      setCalculations(prev => [newCalculation, ...prev]);
      setResults(prev => ({ ...prev, classical: data.results }));
      
      // Generate trajectory plot
      const trajectory = generateProjectileTrajectory(classicalParams);
      setPlotData(prev => ({ ...prev, classical: trajectory }));
      
    } catch (error) {
      console.error('Error calculating classical mechanics:', error);
    }
  };

  // Thermodynamics Calculations
  const calculateThermodynamics = async () => {
    try {
      const response = await fetch('/api/physics/thermodynamics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(thermoParams)
      });
      
      const data = await response.json();
      
      const newCalculation: PhysicsCalculation = {
        id: Date.now().toString(),
        type: 'thermodynamics',
        parameters: thermoParams,
        results: data.results,
        timestamp: new Date()
      };
      
      setCalculations(prev => [newCalculation, ...prev]);
      setResults(prev => ({ ...prev, thermodynamics: data.results }));
      
      // Generate PV diagram
      const pvData = generatePVDiagram(thermoParams);
      setPlotData(prev => ({ ...prev, thermodynamics: pvData }));
      
    } catch (error) {
      console.error('Error calculating thermodynamics:', error);
    }
  };

  // Quantum Mechanics Calculations
  const calculateQuantumMechanics = async () => {
    try {
      const response = await fetch('/api/physics/quantum_mechanics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(quantumParams)
      });
      
      const data = await response.json();
      
      const newCalculation: PhysicsCalculation = {
        id: Date.now().toString(),
        type: 'quantum',
        parameters: quantumParams,
        results: data.results,
        timestamp: new Date()
      };
      
      setCalculations(prev => [newCalculation, ...prev]);
      setResults(prev => ({ ...prev, quantum: data.results }));
      
      // Generate wave function plot
      const waveData = generateWaveFunction(quantumParams);
      setPlotData(prev => ({ ...prev, quantum: waveData }));
      
    } catch (error) {
      console.error('Error calculating quantum mechanics:', error);
    }
  };

  // Helper functions for plot generation
  const generateProjectileTrajectory = (params: any) => {
    const { velocity, angle, gravity, time } = params;
    const angleRad = (angle * Math.PI) / 180;
    const vx = velocity * Math.cos(angleRad);
    const vy = velocity * Math.sin(angleRad);
    
    const x = [];
    const y = [];
    const z = [];
    
    for (let t = 0; t <= time; t += 0.1) {
      x.push(vx * t);
      y.push(vy * t - 0.5 * gravity * t * t);
      z.push(0);
    }
    
    return { x, y, z };
  };

  const generatePVDiagram = (params: any) => {
    const { pressure, volume, temperature } = params;
    const volumes = [];
    const pressures = [];
    
    for (let v = volume * 0.5; v <= volume * 2; v += volume * 0.01) {
      volumes.push(v);
      pressures.push((pressure * volume) / v); // Isothermal process
    }
    
    return { x: volumes, y: pressures };
  };

  const generateWaveFunction = (params: any) => {
    const { n } = params;
    const x = [];
    const y = [];
    
    for (let i = -5; i <= 5; i += 0.1) {
      x.push(i);
      // Simple harmonic oscillator wave function
      const psi = Math.exp(-i * i / 2) * Math.pow(i, n);
      y.push(psi * psi); // Probability density
    }
    
    return { x, y };
  };

  // Simulation controls
  const startSimulation = () => {
    setSimulationState(prev => ({ ...prev, isRunning: true }));
    // Simulate progress
    const interval = setInterval(() => {
      setSimulationState(prev => {
        if (prev.currentStep >= prev.totalSteps) {
          clearInterval(interval);
          return { ...prev, isRunning: false, progress: 100 };
        }
        const newStep = prev.currentStep + 1;
        return {
          ...prev,
          currentStep: newStep,
          progress: (newStep / prev.totalSteps) * 100
        };
      });
    }, 50);
  };

  const stopSimulation = () => {
    setSimulationState(prev => ({ ...prev, isRunning: false }));
  };

  const resetSimulation = () => {
    setSimulationState({
      isRunning: false,
      progress: 0,
      currentStep: 0,
      totalSteps: 100
    });
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Atom className="h-8 w-8 text-blue-600" />
            Physics Dashboard
          </h1>
          <p className="text-muted-foreground">
            Advanced physics calculations and simulations
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="flex items-center gap-1">
            <Activity className="h-3 w-3" />
            {calculations.length} Calculations
          </Badge>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Simulation Controls */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Play className="h-5 w-5" />
            Simulation Controls
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <Button 
              onClick={startSimulation} 
              disabled={simulationState.isRunning}
              className="flex items-center gap-2"
            >
              <Play className="h-4 w-4" />
              Start
            </Button>
            <Button 
              onClick={stopSimulation} 
              disabled={!simulationState.isRunning}
              variant="outline"
              className="flex items-center gap-2"
            >
              <Pause className="h-4 w-4" />
              Pause
            </Button>
            <Button 
              onClick={resetSimulation}
              variant="outline"
              className="flex items-center gap-2"
            >
              <RotateCcw className="h-4 w-4" />
              Reset
            </Button>
            <div className="flex-1">
              <div className="flex items-center justify-between text-sm mb-1">
                <span>Progress</span>
                <span>{simulationState.progress.toFixed(1)}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${simulationState.progress}%` }}
                />
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Main Content */}
      <Tabs defaultValue="classical" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="classical" className="flex items-center gap-2">
            <Calculator className="h-4 w-4" />
            Classical Mechanics
          </TabsTrigger>
          <TabsTrigger value="thermodynamics" className="flex items-center gap-2">
            <Thermometer className="h-4 w-4" />
            Thermodynamics
          </TabsTrigger>
          <TabsTrigger value="quantum" className="flex items-center gap-2">
            <Zap className="h-4 w-4" />
            Quantum Mechanics
          </TabsTrigger>
        </TabsList>

        {/* Classical Mechanics Tab */}
        <TabsContent value="classical" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Parameters */}
            <Card>
              <CardHeader>
                <CardTitle>Projectile Motion Parameters</CardTitle>
                <CardDescription>
                  Configure parameters for projectile motion calculations
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="mass">Mass (kg)</Label>
                    <Input
                      id="mass"
                      type="number"
                      value={classicalParams.mass}
                      onChange={(e) => setClassicalParams(prev => ({
                        ...prev,
                        mass: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="velocity">Initial Velocity (m/s)</Label>
                    <Input
                      id="velocity"
                      type="number"
                      value={classicalParams.velocity}
                      onChange={(e) => setClassicalParams(prev => ({
                        ...prev,
                        velocity: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="angle">Launch Angle (degrees)</Label>
                    <Input
                      id="angle"
                      type="number"
                      value={classicalParams.angle}
                      onChange={(e) => setClassicalParams(prev => ({
                        ...prev,
                        angle: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="gravity">Gravity (m/s²)</Label>
                    <Input
                      id="gravity"
                      type="number"
                      value={classicalParams.gravity}
                      onChange={(e) => setClassicalParams(prev => ({
                        ...prev,
                        gravity: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                </div>
                <Button onClick={calculateClassicalMechanics} className="w-full">
                  <Calculator className="h-4 w-4 mr-2" />
                  Calculate Trajectory
                </Button>
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.classical).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.classical).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-blue-600">
                          {typeof value === 'number' ? value.toFixed(3) : value}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No calculations performed yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Trajectory Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Projectile Trajectory</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.classical.x,
                    y: plotData.classical.y,
                    type: 'scatter',
                    mode: 'lines+markers',
                    name: 'Trajectory',
                    line: { color: 'blue', width: 3 },
                    marker: { size: 6 }
                  }
                ]}
                layout={{
                  title: 'Projectile Motion Trajectory',
                  xaxis: { title: 'Distance (m)' },
                  yaxis: { title: 'Height (m)' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Thermodynamics Tab */}
        <TabsContent value="thermodynamics" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Parameters */}
            <Card>
              <CardHeader>
                <CardTitle>Thermodynamic Parameters</CardTitle>
                <CardDescription>
                  Configure parameters for thermodynamic calculations
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="temp">Temperature (K)</Label>
                    <Input
                      id="temp"
                      type="number"
                      value={thermoParams.temperature}
                      onChange={(e) => setThermoParams(prev => ({
                        ...prev,
                        temperature: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="pressure">Pressure (Pa)</Label>
                    <Input
                      id="pressure"
                      type="number"
                      value={thermoParams.pressure}
                      onChange={(e) => setThermoParams(prev => ({
                        ...prev,
                        pressure: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="volume">Volume (m³)</Label>
                    <Input
                      id="volume"
                      type="number"
                      value={thermoParams.volume}
                      onChange={(e) => setThermoParams(prev => ({
                        ...prev,
                        volume: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="moles">Moles</Label>
                    <Input
                      id="moles"
                      type="number"
                      value={thermoParams.moles}
                      onChange={(e) => setThermoParams(prev => ({
                        ...prev,
                        moles: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                </div>
                <Button onClick={calculateThermodynamics} className="w-full">
                  <Thermometer className="h-4 w-4 mr-2" />
                  Calculate Properties
                </Button>
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Thermodynamic Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.thermodynamics).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.thermodynamics).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-green-600">
                          {typeof value === 'number' ? value.toFixed(3) : value}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No calculations performed yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* PV Diagram */}
          <Card>
            <CardHeader>
              <CardTitle>Pressure-Volume Diagram</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.thermodynamics.x,
                    y: plotData.thermodynamics.y,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Isothermal Process',
                    line: { color: 'green', width: 3 }
                  }
                ]}
                layout={{
                  title: 'Pressure vs Volume',
                  xaxis: { title: 'Volume (m³)' },
                  yaxis: { title: 'Pressure (Pa)' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Quantum Mechanics Tab */}
        <TabsContent value="quantum" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Parameters */}
            <Card>
              <CardHeader>
                <CardTitle>Quantum Parameters</CardTitle>
                <CardDescription>
                  Configure parameters for quantum mechanical calculations
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="n">Principal Quantum Number (n)</Label>
                    <Input
                      id="n"
                      type="number"
                      min="1"
                      value={quantumParams.n}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        n: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="l">Angular Momentum (l)</Label>
                    <Input
                      id="l"
                      type="number"
                      min="0"
                      max={quantumParams.n - 1}
                      value={quantumParams.l}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        l: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="m">Magnetic Quantum Number (m)</Label>
                    <Input
                      id="m"
                      type="number"
                      min={-quantumParams.l}
                      max={quantumParams.l}
                      value={quantumParams.m}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        m: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="mass">Particle Mass (kg)</Label>
                    <Input
                      id="mass"
                      type="number"
                      step="1e-31"
                      value={quantumParams.mass}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        mass: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                </div>
                <Button onClick={calculateQuantumMechanics} className="w-full">
                  <Zap className="h-4 w-4 mr-2" />
                  Calculate Wave Function
                </Button>
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Quantum Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.quantum).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.quantum).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-purple-600">
                          {typeof value === 'number' ? value.toExponential(3) : value}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-muted-foreground">
                    No calculations performed yet
                  </p>
                )}
              </CardContent>
            </Card>
          </div>

          {/* Wave Function Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Wave Function Probability Density</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.quantum.x,
                    y: plotData.quantum.y,
                    type: 'scatter',
                    mode: 'lines',
                    name: '|ψ|²',
                    line: { color: 'purple', width: 3 },
                    fill: 'tonexty'
                  }
                ]}
                layout={{
                  title: 'Quantum Wave Function Probability Density',
                  xaxis: { title: 'Position' },
                  yaxis: { title: 'Probability Density |ψ|²' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Recent Calculations */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Recent Calculations
          </CardTitle>
        </CardHeader>
        <CardContent>
          {calculations.length > 0 ? (
            <div className="space-y-2">
              {calculations.slice(0, 5).map((calc) => (
                <div key={calc.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    <Badge variant={
                      calc.type === 'classical' ? 'default' :
                      calc.type === 'thermodynamics' ? 'secondary' : 'outline'
                    }>
                      {calc.type}
                    </Badge>
                    <span className="text-sm text-muted-foreground">
                      {calc.timestamp.toLocaleTimeString()}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button variant="ghost" size="sm">
                      <Download className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm">
                      View Details
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-muted-foreground text-center py-8">
              No calculations performed yet. Start by configuring parameters and running calculations.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default PhysicsDashboard;



