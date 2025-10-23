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
  Atom, 
  Zap, 
  Cpu, 
  Beaker, 
  Play, 
  Pause, 
  RotateCcw,
  Download,
  Upload,
  Settings,
  BarChart3,
  Activity,
  CircuitBoard,
  FlaskConical,
  Lightbulb
} from "lucide-react";
import Plot from 'react-plotly.js';

interface QuantumCircuit {
  id: string;
  name: string;
  gates: QuantumGate[];
  qubits: number;
  depth: number;
  created: Date;
}

interface QuantumGate {
  id: string;
  type: 'H' | 'X' | 'Y' | 'Z' | 'CNOT' | 'T' | 'S' | 'RX' | 'RY' | 'RZ';
  qubit: number;
  target?: number;
  angle?: number;
}

interface QuantumSimulation {
  id: string;
  circuit: QuantumCircuit;
  results: {
    statevector: number[];
    probabilities: number[];
    measurements: number[];
  };
  timestamp: Date;
}

interface QuantumAlgorithm {
  name: string;
  description: string;
  qubits: number;
  gates: number;
  category: 'search' | 'factorization' | 'optimization' | 'simulation';
}

const QuantumDashboard: React.FC = () => {
  const [circuits, setCircuits] = useState<QuantumCircuit[]>([]);
  const [simulations, setSimulations] = useState<QuantumSimulation[]>([]);
  const [selectedCircuit, setSelectedCircuit] = useState<QuantumCircuit | null>(null);
  const [isSimulating, setIsSimulating] = useState(false);

  // Quantum Computing State
  const [quantumParams, setQuantumParams] = useState({
    qubits: 2,
    shots: 1024,
    backend: 'simulator',
    optimization: 1
  });

  // Quantum Simulation State
  const [simulationParams, setSimulationParams] = useState({
    system: 'hydrogen',
    basis: 'sto-3g',
    method: 'hf',
    geometry: 'linear'
  });

  const [results, setResults] = useState({
    computing: {},
    simulation: {}
  });

  const [plotData, setPlotData] = useState<any>({
    computing: { x: [], y: [] },
    simulation: { x: [], y: [] }
  });

  // Predefined quantum algorithms
  const quantumAlgorithms: QuantumAlgorithm[] = [
    {
      name: "Grover's Search",
      description: "Quantum search algorithm for unstructured databases",
      qubits: 3,
      gates: 8,
      category: 'search'
    },
    {
      name: "Shor's Algorithm",
      description: "Quantum factorization algorithm",
      qubits: 5,
      gates: 20,
      category: 'factorization'
    },
    {
      name: "VQE (Variational Quantum Eigensolver)",
      description: "Quantum algorithm for finding ground state energies",
      qubits: 4,
      gates: 12,
      category: 'optimization'
    },
    {
      name: "Quantum Phase Estimation",
      description: "Algorithm for estimating eigenvalues of unitary operators",
      qubits: 3,
      gates: 15,
      category: 'simulation'
    }
  ];

  // Initialize with a simple circuit
  useEffect(() => {
    const initialCircuit: QuantumCircuit = {
      id: '1',
      name: 'Bell State Circuit',
      qubits: 2,
      depth: 2,
      gates: [
        { id: '1', type: 'H', qubit: 0 },
        { id: '2', type: 'CNOT', qubit: 0, target: 1 }
      ],
      created: new Date()
    };
    setCircuits([initialCircuit]);
    setSelectedCircuit(initialCircuit);
  }, []);

  // Quantum Computing Functions
  const runQuantumCircuit = async () => {
    if (!selectedCircuit) return;

    setIsSimulating(true);
    try {
      const response = await fetch('/api/quantum_mechanics/quantum_computing', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          circuit: selectedCircuit,
          parameters: quantumParams
        })
      });
      
      const data = await response.json();
      
      const newSimulation: QuantumSimulation = {
        id: Date.now().toString(),
        circuit: selectedCircuit,
        results: data.results,
        timestamp: new Date()
      };
      
      setSimulations(prev => [newSimulation, ...prev]);
      setResults(prev => ({ ...prev, computing: data.results }));
      
      // Generate probability plot
      const probData = generateProbabilityPlot(data.results.probabilities);
      setPlotData(prev => ({ ...prev, computing: probData }));
      
    } catch (error) {
      console.error('Error running quantum circuit:', error);
    } finally {
      setIsSimulating(false);
    }
  };

  // Quantum Simulation Functions
  const runQuantumSimulation = async () => {
    setIsSimulating(true);
    try {
      const response = await fetch('/api/quantum_mechanics/quantum_simulation', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(simulationParams)
      });
      
      const data = await response.json();
      
      setResults(prev => ({ ...prev, simulation: data.results }));
      
      // Generate energy plot
      const energyData = generateEnergyPlot(data.results);
      setPlotData(prev => ({ ...prev, simulation: energyData }));
      
    } catch (error) {
      console.error('Error running quantum simulation:', error);
    } finally {
      setIsSimulating(false);
    }
  };

  // Helper functions for plot generation
  const generateProbabilityPlot = (probabilities: number[]) => {
    const states = [];
    const probs = [];
    
    for (let i = 0; i < probabilities.length; i++) {
      const binary = i.toString(2).padStart(Math.log2(probabilities.length), '0');
      states.push(`|${binary}⟩`);
      probs.push(probabilities[i]);
    }
    
    return { x: states, y: probs };
  };

  const generateEnergyPlot = (results: any) => {
    const energies = results.energies || [0, -0.5, -0.8, -1.0];
    const levels = energies.map((_: any, i: number) => `n=${i}`);
    
    return { x: levels, y: energies };
  };

  // Circuit manipulation functions
  const addGate = (gateType: QuantumGate['type'], qubit: number, target?: number) => {
    if (!selectedCircuit) return;

    const newGate: QuantumGate = {
      id: Date.now().toString(),
      type: gateType,
      qubit,
      target
    };

    const updatedCircuit = {
      ...selectedCircuit,
      gates: [...selectedCircuit.gates, newGate],
      depth: selectedCircuit.depth + 1
    };

    setSelectedCircuit(updatedCircuit);
    setCircuits(prev => prev.map(c => c.id === selectedCircuit.id ? updatedCircuit : c));
  };

  const removeGate = (gateId: string) => {
    if (!selectedCircuit) return;

    const updatedCircuit = {
      ...selectedCircuit,
      gates: selectedCircuit.gates.filter(g => g.id !== gateId),
      depth: selectedCircuit.depth - 1
    };

    setSelectedCircuit(updatedCircuit);
    setCircuits(prev => prev.map(c => c.id === selectedCircuit.id ? updatedCircuit : c));
  };

  const createNewCircuit = () => {
    const newCircuit: QuantumCircuit = {
      id: Date.now().toString(),
      name: `Circuit ${circuits.length + 1}`,
      qubits: 2,
      depth: 0,
      gates: [],
      created: new Date()
    };

    setCircuits(prev => [newCircuit, ...prev]);
    setSelectedCircuit(newCircuit);
  };

  const loadAlgorithm = (algorithm: QuantumAlgorithm) => {
    const circuit: QuantumCircuit = {
      id: Date.now().toString(),
      name: algorithm.name,
      qubits: algorithm.qubits,
      depth: algorithm.gates,
      gates: generateAlgorithmGates(algorithm),
      created: new Date()
    };

    setCircuits(prev => [circuit, ...prev]);
    setSelectedCircuit(circuit);
  };

  const generateAlgorithmGates = (algorithm: QuantumAlgorithm): QuantumGate[] => {
    // Simplified gate generation for different algorithms
    switch (algorithm.name) {
      case "Grover's Search":
        return [
          { id: '1', type: 'H', qubit: 0 },
          { id: '2', type: 'H', qubit: 1 },
          { id: '3', type: 'X', qubit: 0 },
          { id: '4', type: 'CNOT', qubit: 0, target: 1 },
          { id: '5', type: 'X', qubit: 0 },
          { id: '6', type: 'H', qubit: 0 },
          { id: '7', type: 'H', qubit: 1 }
        ];
      case "Bell State Circuit":
        return [
          { id: '1', type: 'H', qubit: 0 },
          { id: '2', type: 'CNOT', qubit: 0, target: 1 }
        ];
      default:
        return [];
    }
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Atom className="h-8 w-8 text-purple-600" />
            Quantum Mechanics Dashboard
          </h1>
          <p className="text-muted-foreground">
            Quantum computing, simulation, and algorithm development
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="flex items-center gap-1">
            <Activity className="h-3 w-3" />
            {circuits.length} Circuits
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <BarChart3 className="h-3 w-3" />
            {simulations.length} Simulations
          </Badge>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Main Content */}
      <Tabs defaultValue="computing" className="space-y-4">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="computing" className="flex items-center gap-2">
            <CircuitBoard className="h-4 w-4" />
            Quantum Computing
          </TabsTrigger>
          <TabsTrigger value="simulation" className="flex items-center gap-2">
            <FlaskConical className="h-4 w-4" />
            Quantum Simulation
          </TabsTrigger>
        </TabsList>

        {/* Quantum Computing Tab */}
        <TabsContent value="computing" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Circuit Builder */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Quantum Circuit Builder</CardTitle>
                    <CardDescription>
                      Build and visualize quantum circuits
                    </CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button onClick={createNewCircuit} variant="outline" size="sm">
                      New Circuit
                    </Button>
                    <Button onClick={runQuantumCircuit} disabled={isSimulating || !selectedCircuit}>
                      <Play className="h-4 w-4 mr-2" />
                      {isSimulating ? 'Running...' : 'Run Circuit'}
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {/* Circuit Selection */}
                <div className="mb-4">
                  <Label>Select Circuit</Label>
                  <div className="flex gap-2 mt-2">
                    {circuits.map((circuit) => (
                      <Button
                        key={circuit.id}
                        variant={selectedCircuit?.id === circuit.id ? "default" : "outline"}
                        size="sm"
                        onClick={() => setSelectedCircuit(circuit)}
                      >
                        {circuit.name}
                      </Button>
                    ))}
                  </div>
                </div>

                {/* Circuit Visualization */}
                {selectedCircuit && (
                  <div className="border rounded-lg p-4 mb-4">
                    <h4 className="font-medium mb-2">{selectedCircuit.name}</h4>
                    <div className="space-y-2">
                      <div className="flex items-center gap-4 text-sm text-muted-foreground">
                        <span>Qubits: {selectedCircuit.qubits}</span>
                        <span>Depth: {selectedCircuit.depth}</span>
                        <span>Gates: {selectedCircuit.gates.length}</span>
                      </div>
                      
                      {/* Circuit Gates */}
                      <div className="space-y-1">
                        {selectedCircuit.gates.map((gate, index) => (
                          <div key={gate.id} className="flex items-center gap-2 p-2 bg-gray-50 rounded">
                            <Badge variant="outline">{gate.type}</Badge>
                            <span className="text-sm">Q{gate.qubit}</span>
                            {gate.target !== undefined && (
                              <span className="text-sm">→ Q{gate.target}</span>
                            )}
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => removeGate(gate.id)}
                              className="ml-auto h-6 w-6 p-0"
                            >
                              ×
                            </Button>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {/* Gate Controls */}
                <div className="space-y-4">
                  <div>
                    <Label>Add Gates</Label>
                    <div className="grid grid-cols-4 gap-2 mt-2">
                      {['H', 'X', 'Y', 'Z', 'CNOT', 'T', 'S', 'RX'].map((gateType) => (
                        <Button
                          key={gateType}
                          variant="outline"
                          size="sm"
                          onClick={() => addGate(gateType as QuantumGate['type'], 0)}
                          disabled={!selectedCircuit}
                        >
                          {gateType}
                        </Button>
                      ))}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Parameters and Results */}
            <div className="space-y-4">
              {/* Parameters */}
              <Card>
                <CardHeader>
                  <CardTitle>Simulation Parameters</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label htmlFor="qubits">Number of Qubits</Label>
                    <Input
                      id="qubits"
                      type="number"
                      min="1"
                      max="10"
                      value={quantumParams.qubits}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        qubits: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="shots">Number of Shots</Label>
                    <Input
                      id="shots"
                      type="number"
                      value={quantumParams.shots}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        shots: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="backend">Backend</Label>
                    <select
                      id="backend"
                      className="w-full p-2 border rounded-md"
                      value={quantumParams.backend}
                      onChange={(e) => setQuantumParams(prev => ({
                        ...prev,
                        backend: e.target.value
                      }))}
                    >
                      <option value="simulator">Simulator</option>
                      <option value="qasm_simulator">QASM Simulator</option>
                      <option value="statevector_simulator">Statevector Simulator</option>
                    </select>
                  </div>
                </CardContent>
              </Card>

              {/* Results */}
              <Card>
                <CardHeader>
                  <CardTitle>Results</CardTitle>
                </CardHeader>
                <CardContent>
                  {Object.keys(results.computing).length > 0 ? (
                    <div className="space-y-2">
                      {Object.entries(results.computing).map(([key, value]) => (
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
          </div>

          {/* Probability Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Measurement Probabilities</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.computing.x,
                    y: plotData.computing.y,
                    type: 'bar',
                    name: 'Probability',
                    marker: { color: 'purple' }
                  }
                ]}
                layout={{
                  title: 'Quantum State Measurement Probabilities',
                  xaxis: { title: 'Quantum State' },
                  yaxis: { title: 'Probability' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Quantum Simulation Tab */}
        <TabsContent value="simulation" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Parameters */}
            <Card>
              <CardHeader>
                <CardTitle>Quantum Simulation Parameters</CardTitle>
                <CardDescription>
                  Configure parameters for quantum system simulation
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="system">Quantum System</Label>
                  <select
                    id="system"
                    className="w-full p-2 border rounded-md"
                    value={simulationParams.system}
                    onChange={(e) => setSimulationParams(prev => ({
                      ...prev,
                      system: e.target.value
                    }))}
                  >
                    <option value="hydrogen">Hydrogen Atom</option>
                    <option value="helium">Helium Atom</option>
                    <option value="h2">H₂ Molecule</option>
                    <option value="h2o">H₂O Molecule</option>
                  </select>
                </div>
                <div>
                  <Label htmlFor="basis">Basis Set</Label>
                  <select
                    id="basis"
                    className="w-full p-2 border rounded-md"
                    value={simulationParams.basis}
                    onChange={(e) => setSimulationParams(prev => ({
                      ...prev,
                      basis: e.target.value
                    }))}
                  >
                    <option value="sto-3g">STO-3G</option>
                    <option value="6-31g">6-31G</option>
                    <option value="cc-pvdz">cc-pVDZ</option>
                    <option value="cc-pvtz">cc-pVTZ</option>
                  </select>
                </div>
                <div>
                  <Label htmlFor="method">Method</Label>
                  <select
                    id="method"
                    className="w-full p-2 border rounded-md"
                    value={simulationParams.method}
                    onChange={(e) => setSimulationParams(prev => ({
                      ...prev,
                      method: e.target.value
                    }))}
                  >
                    <option value="hf">Hartree-Fock</option>
                    <option value="mp2">MP2</option>
                    <option value="ccsd">CCSD</option>
                    <option value="dft">DFT</option>
                  </select>
                </div>
                <Button onClick={runQuantumSimulation} className="w-full" disabled={isSimulating}>
                  <FlaskConical className="h-4 w-4 mr-2" />
                  {isSimulating ? 'Running Simulation...' : 'Run Simulation'}
                </Button>
              </CardContent>
            </Card>

            {/* Results */}
            <Card>
              <CardHeader>
                <CardTitle>Simulation Results</CardTitle>
              </CardHeader>
              <CardContent>
                {Object.keys(results.simulation).length > 0 ? (
                  <div className="space-y-2">
                    {Object.entries(results.simulation).map(([key, value]) => (
                      <div key={key} className="flex justify-between">
                        <span className="font-medium capitalize">
                          {key.replace(/([A-Z])/g, ' $1').trim()}:
                        </span>
                        <span className="text-green-600">
                          {typeof value === 'number' ? value.toExponential(3) : String(value)}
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

          {/* Energy Level Plot */}
          <Card>
            <CardHeader>
              <CardTitle>Energy Levels</CardTitle>
            </CardHeader>
            <CardContent>
              <Plot
                data={[
                  {
                    x: plotData.simulation.x,
                    y: plotData.simulation.y,
                    type: 'bar',
                    name: 'Energy',
                    marker: { color: 'green' }
                  }
                ]}
                layout={{
                  title: 'Quantum Energy Levels',
                  xaxis: { title: 'Energy Level' },
                  yaxis: { title: 'Energy (Hartree)' },
                  width: '100%',
                  height: 400
                }}
                config={{ responsive: true }}
              />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Quantum Algorithms */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Lightbulb className="h-5 w-5" />
            Predefined Quantum Algorithms
          </CardTitle>
          <CardDescription>
            Load and run famous quantum algorithms
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {quantumAlgorithms.map((algorithm) => (
              <Card key={algorithm.name} className="cursor-pointer hover:shadow-md transition-shadow">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">{algorithm.name}</CardTitle>
                  <CardDescription className="text-xs">
                    {algorithm.description}
                  </CardDescription>
                </CardHeader>
                <CardContent className="pt-0">
                  <div className="flex items-center justify-between text-xs text-muted-foreground mb-2">
                    <span>{algorithm.qubits} qubits</span>
                    <span>{algorithm.gates} gates</span>
                  </div>
                  <Badge variant="outline" className="text-xs mb-2">
                    {algorithm.category}
                  </Badge>
                  <Button 
                    size="sm" 
                    className="w-full"
                    onClick={() => loadAlgorithm(algorithm)}
                  >
                    Load Algorithm
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Recent Simulations */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            Recent Simulations
          </CardTitle>
        </CardHeader>
        <CardContent>
          {simulations.length > 0 ? (
            <div className="space-y-2">
              {simulations.slice(0, 5).map((sim) => (
                <div key={sim.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    <Badge variant="outline">{sim.circuit.name}</Badge>
                    <span className="text-sm text-muted-foreground">
                      {sim.timestamp.toLocaleTimeString()}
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
              No simulations performed yet. Build a circuit and run it to see results.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default QuantumDashboard;



