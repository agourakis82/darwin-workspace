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
  Search, 
  Lightbulb, 
  Target, 
  CheckCircle, 
  XCircle, 
  Clock, 
  Play, 
  Pause, 
  RotateCcw,
  Download,
  Upload,
  Settings,
  BarChart3,
  Activity,
  Brain,
  FlaskConical,
  BookOpen,
  Zap,
  TrendingUp,
  Award,
  FileText
} from "lucide-react";
import Plot from 'react-plotly.js';

interface ResearchQuestion {
  id: string;
  domain: string;
  objective: string;
  constraints: string[];
  metrics: string[];
  context: Record<string, any>;
  created: Date;
}

interface Hypothesis {
  id: string;
  questionId: string;
  description: string;
  parameters: Record<string, any>;
  generatedBy: string;
  generationMethod: string;
  rationale: string;
  scores: Record<string, number>;
  aggregateScore: number;
  created: Date;
}

interface Discovery {
  id: string;
  question: ResearchQuestion;
  status: 'pending' | 'searching' | 'evaluating' | 'verifying' | 'completed' | 'failed';
  hypotheses: Hypothesis[];
  topK: Hypothesis[];
  bestHypothesis: Hypothesis | null;
  confidence: number;
  noveltyLevel: 'incremental' | 'significant' | 'breakthrough' | 'unknown';
  createdAt: Date;
  completedAt: Date | null;
}

interface DiscoveryProgress {
  phase: 'search' | 'evaluate' | 'verify' | 'completed';
  progress: number;
  currentStep: string;
  totalSteps: number;
}

const DiscoveryDashboard: React.FC = () => {
  const [discoveries, setDiscoveries] = useState<Discovery[]>([]);
  const [currentDiscovery, setCurrentDiscovery] = useState<Discovery | null>(null);
  const [progress, setProgress] = useState<DiscoveryProgress>({
    phase: 'search',
    progress: 0,
    currentStep: 'Initializing...',
    totalSteps: 100
  });

  // Research Question State
  const [questionParams, setQuestionParams] = useState({
    domain: 'biomaterials',
    objective: '',
    constraints: [] as string[],
    metrics: [] as string[],
    context: {} as Record<string, any>
  });

  // Discovery Configuration
  const [discoveryConfig, setDiscoveryConfig] = useState({
    maxHypotheses: 100,
    topK: 10,
    generations: 3,
    minScoreThreshold: 0.6
  });

  const [results, setResults] = useState({
    search: {},
    evaluation: {},
    verification: {}
  });

  const [plotData, setPlotData] = useState<any>({
    search: { x: [], y: [] },
    evaluation: { x: [], y: [] },
    verification: { x: [], y: [] }
  });

  // Initialize with sample data
  useEffect(() => {
    const sampleQuestion: ResearchQuestion = {
      id: '1',
      domain: 'biomaterials',
      objective: 'Find scaffold topology maximizing neural tissue regeneration',
      constraints: ['biocompatible', 'degradable', '3D-printable'],
      metrics: ['axon_growth_rate', 'synapse_density', 'vascularization'],
      context: { tissue_type: 'neural', target_species: 'human' },
      created: new Date()
    };

    const sampleDiscovery: Discovery = {
      id: '1',
      question: sampleQuestion,
      status: 'completed',
      hypotheses: [],
      topK: [],
      bestHypothesis: null,
      confidence: 0.85,
      noveltyLevel: 'significant',
      createdAt: new Date(),
      completedAt: new Date()
    };

    setDiscoveries([sampleDiscovery]);
  }, []);

  // Discovery Functions
  const startDiscovery = async () => {
    if (!questionParams.objective.trim()) {
      alert('Please provide a research objective');
      return;
    }

    const newQuestion: ResearchQuestion = {
      id: Date.now().toString(),
      domain: questionParams.domain,
      objective: questionParams.objective,
      constraints: questionParams.constraints,
      metrics: questionParams.metrics,
      context: questionParams.context,
      created: new Date()
    };

    const newDiscovery: Discovery = {
      id: Date.now().toString(),
      question: newQuestion,
      status: 'searching',
      hypotheses: [],
      topK: [],
      bestHypothesis: null,
      confidence: 0,
      noveltyLevel: 'unknown',
      createdAt: new Date(),
      completedAt: null
    };

    setDiscoveries(prev => [newDiscovery, ...prev]);
    setCurrentDiscovery(newDiscovery);

    // Start discovery process
    await runDiscoveryProcess(newDiscovery);
  };

  const runDiscoveryProcess = async (discovery: Discovery) => {
    try {
      // Phase 1: Search
      setProgress({
        phase: 'search',
        progress: 0,
        currentStep: 'Generating hypotheses...',
        totalSteps: 100
      });

      const searchResponse = await fetch('/api/discovery/discover', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: discovery.question,
          config: discoveryConfig
        })
      });

      const searchData = await searchResponse.json();
      
      // Update discovery with search results
      const updatedDiscovery = {
        ...discovery,
        status: 'evaluating' as const,
        hypotheses: searchData.hypotheses || []
      };

      setCurrentDiscovery(updatedDiscovery);
      setDiscoveries(prev => prev.map(d => d.id === discovery.id ? updatedDiscovery : d));

      // Phase 2: Evaluation
      setProgress({
        phase: 'evaluate',
        progress: 33,
        currentStep: 'Evaluating hypotheses...',
        totalSteps: 100
      });

      // Simulate evaluation progress
      for (let i = 0; i < 100; i++) {
        setProgress(prev => ({
          ...prev,
          progress: 33 + (i / 100) * 33,
          currentStep: `Evaluating hypothesis ${i + 1}/100...`
        }));
        await new Promise(resolve => setTimeout(resolve, 50));
      }

      // Phase 3: Verification
      setProgress({
        phase: 'verify',
        progress: 66,
        currentStep: 'Verifying top hypotheses...',
        totalSteps: 100
      });

      // Simulate verification progress
      for (let i = 0; i < 100; i++) {
        setProgress(prev => ({
          ...prev,
          progress: 66 + (i / 100) * 34,
          currentStep: `Verifying hypothesis ${i + 1}/10...`
        }));
        await new Promise(resolve => setTimeout(resolve, 100));
      }

      // Complete discovery
      const finalDiscovery = {
        ...updatedDiscovery,
        status: 'completed' as const,
        topK: generateMockTopK(),
        bestHypothesis: generateMockBestHypothesis(),
        confidence: 0.85,
        noveltyLevel: 'significant' as const,
        completedAt: new Date()
      };

      setCurrentDiscovery(finalDiscovery);
      setDiscoveries(prev => prev.map(d => d.id === discovery.id ? finalDiscovery : d));

      setProgress({
        phase: 'completed',
        progress: 100,
        currentStep: 'Discovery completed!',
        totalSteps: 100
      });

      // Generate results plots
      generateResultsPlots(finalDiscovery);

    } catch (error) {
      console.error('Error in discovery process:', error);
      setCurrentDiscovery(prev => prev ? { ...prev, status: 'failed' } : null);
    }
  };

  // Helper functions
  const generateMockTopK = (): Hypothesis[] => {
    return Array.from({ length: 10 }, (_, i) => ({
      id: `hyp-${i}`,
      questionId: '1',
      description: `Hypothesis ${i + 1}: Optimized scaffold design with enhanced neural regeneration properties`,
      parameters: {
        porosity: 0.7 + i * 0.02,
        pore_size: 100 + i * 10,
        material: ['PLA', 'PCL', 'GelMA'][i % 3]
      },
      generatedBy: 'meta_discovery_agent',
      generationMethod: 'evolutionary_search',
      rationale: `This hypothesis combines optimal porosity with biocompatible materials for enhanced neural growth`,
      scores: {
        feasibility: 0.8 - i * 0.05,
        novelty: 0.7 + i * 0.02,
        impact: 0.9 - i * 0.03
      },
      aggregateScore: 0.8 - i * 0.02,
      created: new Date()
    }));
  };

  const generateMockBestHypothesis = (): Hypothesis => {
    return {
      id: 'best-hyp',
      questionId: '1',
      description: 'Optimal scaffold design with hierarchical porosity and bioactive coating',
      parameters: {
        porosity: 0.75,
        pore_size: 150,
        material: 'PLA-GelMA composite',
        coating: 'laminin'
      },
      generatedBy: 'meta_discovery_agent',
      generationMethod: 'multi_objective_optimization',
      rationale: 'This design maximizes neural regeneration through optimal porosity, biocompatible materials, and bioactive surface modification',
      scores: {
        feasibility: 0.85,
        novelty: 0.78,
        impact: 0.92
      },
      aggregateScore: 0.85,
      created: new Date()
    };
  };

  const generateResultsPlots = (discovery: Discovery) => {
    // Generate hypothesis scores plot
    const hypothesisScores = discovery.topK.map((h, i) => ({
      x: i + 1,
      y: h.aggregateScore,
      name: `Hypothesis ${i + 1}`
    }));

    setPlotData(prev => ({
      ...prev,
      search: {
        x: hypothesisScores.map(h => h.x),
        y: hypothesisScores.map(h => h.y)
      }
    }));

    // Generate evaluation metrics plot
    const metrics = ['feasibility', 'novelty', 'impact'];
    const bestScores = discovery.bestHypothesis?.scores || {};
    
    setPlotData(prev => ({
      ...prev,
      evaluation: {
        x: metrics,
        y: metrics.map(m => bestScores[m] || 0)
      }
    }));

    // Generate verification results
    setPlotData(prev => ({
      ...prev,
      verification: {
        x: ['Formal', 'Empirical', 'Epistemic'],
        y: [0.9, 0.85, 0.8]
      }
    }));
  };

  const addConstraint = () => {
    const constraint = prompt('Enter constraint:');
    if (constraint) {
      setQuestionParams(prev => ({
        ...prev,
        constraints: [...prev.constraints, constraint]
      }));
    }
  };

  const addMetric = () => {
    const metric = prompt('Enter metric:');
    if (metric) {
      setQuestionParams(prev => ({
        ...prev,
        metrics: [...prev.metrics, metric]
      }));
    }
  };

  const removeConstraint = (index: number) => {
    setQuestionParams(prev => ({
      ...prev,
      constraints: prev.constraints.filter((_, i) => i !== index)
    }));
  };

  const removeMetric = (index: number) => {
    setQuestionParams(prev => ({
      ...prev,
      metrics: prev.metrics.filter((_, i) => i !== index)
    }));
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Search className="h-8 w-8 text-orange-600" />
            Discovery Dashboard
          </h1>
          <p className="text-muted-foreground">
            Universal scientific discovery engine for cross-domain research
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline" className="flex items-center gap-1">
            <Activity className="h-3 w-3" />
            {discoveries.length} Discoveries
          </Badge>
          <Badge variant="outline" className="flex items-center gap-1">
            <Lightbulb className="h-3 w-3" />
            {discoveries.reduce((acc, d) => acc + d.hypotheses.length, 0)} Hypotheses
          </Badge>
          <Button variant="outline" size="sm">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </div>
      </div>

      {/* Discovery Progress */}
      {currentDiscovery && currentDiscovery.status !== 'completed' && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Discovery Progress
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="font-medium capitalize">{progress.phase} Phase</span>
                <span className="text-sm text-muted-foreground">
                  {progress.progress.toFixed(1)}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-orange-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${progress.progress}%` }}
                />
              </div>
              <p className="text-sm text-muted-foreground">{progress.currentStep}</p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Main Content */}
      <Tabs defaultValue="create" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="create" className="flex items-center gap-2">
            <Target className="h-4 w-4" />
            Create Discovery
          </TabsTrigger>
          <TabsTrigger value="results" className="flex items-center gap-2">
            <BarChart3 className="h-4 w-4" />
            Results
          </TabsTrigger>
          <TabsTrigger value="history" className="flex items-center gap-2">
            <Clock className="h-4 w-4" />
            History
          </TabsTrigger>
        </TabsList>

        {/* Create Discovery Tab */}
        <TabsContent value="create" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Research Question */}
            <Card>
              <CardHeader>
                <CardTitle>Research Question</CardTitle>
                <CardDescription>
                  Define your scientific research question
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="domain">Domain</Label>
                  <select
                    id="domain"
                    className="w-full p-2 border rounded-md"
                    value={questionParams.domain}
                    onChange={(e) => setQuestionParams(prev => ({
                      ...prev,
                      domain: e.target.value
                    }))}
                  >
                    <option value="biomaterials">Biomaterials</option>
                    <option value="neuroscience">Neuroscience</option>
                    <option value="medicine">Medicine</option>
                    <option value="philosophy">Philosophy</option>
                    <option value="complex_systems">Complex Systems</option>
                    <option value="meta_science">Meta Science</option>
                  </select>
                </div>

                <div>
                  <Label htmlFor="objective">Research Objective</Label>
                  <textarea
                    id="objective"
                    className="w-full p-2 border rounded-md h-20"
                    placeholder="Describe your research objective clearly..."
                    value={questionParams.objective}
                    onChange={(e) => setQuestionParams(prev => ({
                      ...prev,
                      objective: e.target.value
                    }))}
                  />
                </div>

                <div>
                  <Label>Constraints</Label>
                  <div className="space-y-2 mt-2">
                    {questionParams.constraints.map((constraint, index) => (
                      <div key={index} className="flex items-center gap-2">
                        <Badge variant="outline">{constraint}</Badge>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeConstraint(index)}
                          className="h-6 w-6 p-0"
                        >
                          ×
                        </Button>
                      </div>
                    ))}
                    <Button onClick={addConstraint} variant="outline" size="sm">
                      + Add Constraint
                    </Button>
                  </div>
                </div>

                <div>
                  <Label>Success Metrics</Label>
                  <div className="space-y-2 mt-2">
                    {questionParams.metrics.map((metric, index) => (
                      <div key={index} className="flex items-center gap-2">
                        <Badge variant="secondary">{metric}</Badge>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeMetric(index)}
                          className="h-6 w-6 p-0"
                        >
                          ×
                        </Button>
                      </div>
                    ))}
                    <Button onClick={addMetric} variant="outline" size="sm">
                      + Add Metric
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Discovery Configuration */}
            <Card>
              <CardHeader>
                <CardTitle>Discovery Configuration</CardTitle>
                <CardDescription>
                  Configure the discovery process parameters
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="maxHypotheses">Max Hypotheses</Label>
                    <Input
                      id="maxHypotheses"
                      type="number"
                      value={discoveryConfig.maxHypotheses}
                      onChange={(e) => setDiscoveryConfig(prev => ({
                        ...prev,
                        maxHypotheses: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="topK">Top K</Label>
                    <Input
                      id="topK"
                      type="number"
                      value={discoveryConfig.topK}
                      onChange={(e) => setDiscoveryConfig(prev => ({
                        ...prev,
                        topK: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="generations">Generations</Label>
                    <Input
                      id="generations"
                      type="number"
                      value={discoveryConfig.generations}
                      onChange={(e) => setDiscoveryConfig(prev => ({
                        ...prev,
                        generations: parseInt(e.target.value)
                      }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="threshold">Min Score Threshold</Label>
                    <Input
                      id="threshold"
                      type="number"
                      step="0.1"
                      min="0"
                      max="1"
                      value={discoveryConfig.minScoreThreshold}
                      onChange={(e) => setDiscoveryConfig(prev => ({
                        ...prev,
                        minScoreThreshold: parseFloat(e.target.value)
                      }))}
                    />
                  </div>
                </div>

                <Button onClick={startDiscovery} className="w-full" size="lg">
                  <Search className="h-4 w-4 mr-2" />
                  Start Discovery
                </Button>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* Results Tab */}
        <TabsContent value="results" className="space-y-4">
          {currentDiscovery && currentDiscovery.status === 'completed' ? (
            <>
              {/* Best Hypothesis */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Award className="h-5 w-5" />
                    Best Hypothesis
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {currentDiscovery.bestHypothesis ? (
                    <div className="space-y-4">
                      <div>
                        <h4 className="font-medium">Description</h4>
                        <p className="text-muted-foreground">
                          {currentDiscovery.bestHypothesis.description}
                        </p>
                      </div>
                      <div>
                        <h4 className="font-medium">Parameters</h4>
                        <div className="grid grid-cols-2 gap-4">
                          {Object.entries(currentDiscovery.bestHypothesis.parameters).map(([key, value]) => (
                            <div key={key} className="flex justify-between">
                              <span className="capitalize">{key}:</span>
                              <span className="font-medium">{String(value)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                      <div>
                        <h4 className="font-medium">Scores</h4>
                        <div className="grid grid-cols-3 gap-4">
                          {Object.entries(currentDiscovery.bestHypothesis.scores).map(([key, value]) => (
                            <div key={key} className="text-center">
                              <div className="text-2xl font-bold text-orange-600">
                                {(value * 100).toFixed(0)}%
                              </div>
                              <div className="text-sm text-muted-foreground capitalize">
                                {key}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <p className="text-muted-foreground">No best hypothesis available</p>
                  )}
                </CardContent>
              </Card>

              {/* Results Plots */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Hypothesis Scores</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Plot
                      data={[
                        {
                          x: plotData.search.x,
                          y: plotData.search.y,
                          type: 'scatter',
                          mode: 'lines+markers',
                          name: 'Scores',
                          line: { color: 'orange', width: 3 },
                          marker: { size: 8 }
                        }
                      ]}
                      layout={{
                        title: 'Hypothesis Ranking',
                        xaxis: { title: 'Rank' },
                        yaxis: { title: 'Score' },
                        width: '100%',
                        height: 300
                      }}
                      config={{ responsive: true }}
                    />
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Evaluation Metrics</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Plot
                      data={[
                        {
                          x: plotData.evaluation.x,
                          y: plotData.evaluation.y,
                          type: 'bar',
                          name: 'Metrics',
                          marker: { color: 'green' }
                        }
                      ]}
                      layout={{
                        title: 'Best Hypothesis Metrics',
                        xaxis: { title: 'Metric' },
                        yaxis: { title: 'Score' },
                        width: '100%',
                        height: 300
                      }}
                      config={{ responsive: true }}
                    />
                  </CardContent>
                </Card>
              </div>

              {/* Top K Hypotheses */}
              <Card>
                <CardHeader>
                  <CardTitle>Top K Hypotheses</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {currentDiscovery.topK.map((hypothesis, index) => (
                      <div key={hypothesis.id} className="p-4 border rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <Badge variant="outline">#{index + 1}</Badge>
                            <span className="font-medium">Score: {(hypothesis.aggregateScore * 100).toFixed(1)}%</span>
                          </div>
                          <div className="flex gap-2">
                            <Button variant="ghost" size="sm">
                              <FileText className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="sm">
                              <Download className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                        <p className="text-sm text-muted-foreground mb-2">
                          {hypothesis.description}
                        </p>
                        <div className="flex gap-2">
                          {Object.entries(hypothesis.scores).map(([key, value]) => (
                            <Badge key={key} variant="secondary" className="text-xs">
                              {key}: {(value * 100).toFixed(0)}%
                            </Badge>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </>
          ) : (
            <Card>
              <CardContent className="text-center py-12">
                <Search className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium mb-2">No Discovery Results</h3>
                <p className="text-muted-foreground">
                  Start a new discovery process to see results here.
                </p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* History Tab */}
        <TabsContent value="history" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Discovery History</CardTitle>
            </CardHeader>
            <CardContent>
              {discoveries.length > 0 ? (
                <div className="space-y-4">
                  {discoveries.map((discovery) => (
                    <div key={discovery.id} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <Badge variant={
                            discovery.status === 'completed' ? 'default' :
                            discovery.status === 'failed' ? 'destructive' : 'secondary'
                          }>
                            {discovery.status}
                          </Badge>
                          <Badge variant="outline">{discovery.noveltyLevel}</Badge>
                          <span className="text-sm text-muted-foreground">
                            {discovery.createdAt.toLocaleDateString()}
                          </span>
                        </div>
                        <div className="flex gap-2">
                          <Button variant="ghost" size="sm">
                            <FileText className="h-4 w-4" />
                          </Button>
                          <Button variant="ghost" size="sm">
                            <Download className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                      <h4 className="font-medium mb-1">{discovery.question.objective}</h4>
                      <p className="text-sm text-muted-foreground mb-2">
                        Domain: {discovery.question.domain} | 
                        Hypotheses: {discovery.hypotheses.length} | 
                        Confidence: {discovery.confidence ? `${(discovery.confidence * 100).toFixed(1)}%` : 'N/A'}
                      </p>
                      {discovery.bestHypothesis && (
                        <p className="text-sm">
                          Best: {discovery.bestHypothesis.description.substring(0, 100)}...
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-muted-foreground text-center py-8">
                  No discovery history available. Create your first discovery to get started.
                </p>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default DiscoveryDashboard;



