"use client";

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Brain, 
  Activity, 
  Users, 
  FileText, 
  TrendingUp, 
  AlertTriangle,
  CheckCircle,
  Clock,
  Target,
  BarChart3,
  PieChart,
  LineChart
} from 'lucide-react';

interface AssessmentResult {
  id: string;
  type: string;
  score: number;
  severity: string;
  timestamp: string;
  details: any;
}

interface PatientData {
  id: string;
  name: string;
  age: number;
  gender: string;
  assessments: AssessmentResult[];
  riskLevel: string;
  lastVisit: string;
}

interface PsychiatryStats {
  totalPatients: number;
  activeAssessments: number;
  highRiskPatients: number;
  averageScore: number;
  trends: {
    depression: number;
    anxiety: number;
    bipolar: number;
    schizophrenia: number;
  };
}

export default function PsychiatryDashboard() {
  const [patients, setPatients] = useState<PatientData[]>([]);
  const [stats, setStats] = useState<PsychiatryStats | null>(null);
  const [selectedPatient, setSelectedPatient] = useState<PatientData | null>(null);
  const [newAssessment, setNewAssessment] = useState({
    type: 'PHQ-9',
    responses: Array(9).fill(0),
    notes: ''
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadPsychiatryData();
  }, []);

  const loadPsychiatryData = async () => {
    try {
      setIsLoading(true);
      
      // Mock data - replace with actual API calls
      const mockPatients: PatientData[] = [
        {
          id: '1',
          name: 'John Doe',
          age: 34,
          gender: 'Male',
          assessments: [
            {
              id: '1',
              type: 'PHQ-9',
              score: 12,
              severity: 'Moderate',
              timestamp: '2024-01-15T10:30:00Z',
              details: { responses: [2, 1, 2, 1, 2, 1, 1, 1, 1] }
            },
            {
              id: '2',
              type: 'GAD-7',
              score: 8,
              severity: 'Mild',
              timestamp: '2024-01-15T10:35:00Z',
              details: { responses: [1, 1, 1, 1, 1, 1, 1, 1] }
            }
          ],
          riskLevel: 'Medium',
          lastVisit: '2024-01-15'
        },
        {
          id: '2',
          name: 'Jane Smith',
          age: 28,
          gender: 'Female',
          assessments: [
            {
              id: '3',
              type: 'PHQ-9',
              score: 18,
              severity: 'Moderately Severe',
              timestamp: '2024-01-14T14:20:00Z',
              details: { responses: [3, 2, 3, 2, 3, 2, 2, 1, 0] }
            }
          ],
          riskLevel: 'High',
          lastVisit: '2024-01-14'
        }
      ];

      const mockStats: PsychiatryStats = {
        totalPatients: 156,
        activeAssessments: 89,
        highRiskPatients: 23,
        averageScore: 8.5,
        trends: {
          depression: 45,
          anxiety: 38,
          bipolar: 12,
          schizophrenia: 5
        }
      };

      setPatients(mockPatients);
      setStats(mockStats);
    } catch (error) {
      console.error('Error loading psychiatry data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAssessmentSubmit = async () => {
    if (!selectedPatient) return;

    try {
      // Calculate score based on assessment type
      let score = 0;
      if (newAssessment.type === 'PHQ-9') {
        score = newAssessment.responses.reduce((sum, response) => sum + response, 0);
      } else if (newAssessment.type === 'GAD-7') {
        score = newAssessment.responses.slice(0, 7).reduce((sum, response) => sum + response, 0);
      }

      // Determine severity
      let severity = 'Minimal';
      if (newAssessment.type === 'PHQ-9') {
        if (score >= 20) severity = 'Severe';
        else if (score >= 15) severity = 'Moderately Severe';
        else if (score >= 10) severity = 'Moderate';
        else if (score >= 5) severity = 'Mild';
      } else if (newAssessment.type === 'GAD-7') {
        if (score >= 15) severity = 'Severe';
        else if (score >= 10) severity = 'Moderate';
        else if (score >= 5) severity = 'Mild';
      }

      const newAssessmentResult: AssessmentResult = {
        id: Date.now().toString(),
        type: newAssessment.type,
        score,
        severity,
        timestamp: new Date().toISOString(),
        details: { responses: newAssessment.responses, notes: newAssessment.notes }
      };

      // Update patient data
      setPatients(prev => prev.map(patient => 
        patient.id === selectedPatient.id 
          ? { ...patient, assessments: [...patient.assessments, newAssessmentResult] }
          : patient
      ));

      // Reset form
      setNewAssessment({
        type: 'PHQ-9',
        responses: Array(9).fill(0),
        notes: ''
      });

      // Update risk level
      const updatedPatient = {
        ...selectedPatient,
        assessments: [...selectedPatient.assessments, newAssessmentResult]
      };
      setSelectedPatient(updatedPatient);

    } catch (error) {
      console.error('Error submitting assessment:', error);
    }
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'High': return 'bg-red-500';
      case 'Medium': return 'bg-yellow-500';
      case 'Low': return 'bg-green-500';
      default: return 'bg-gray-500';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'Severe': return 'text-red-600';
      case 'Moderately Severe': return 'text-orange-600';
      case 'Moderate': return 'text-yellow-600';
      case 'Mild': return 'text-blue-600';
      case 'Minimal': return 'text-green-600';
      default: return 'text-gray-600';
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 dark:from-gray-900 dark:via-blue-900 dark:to-purple-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-4">
            <Brain className="h-8 w-8 text-blue-600" />
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Psychiatry Dashboard
            </h1>
          </div>
          <p className="text-gray-600 dark:text-gray-300">
            Comprehensive mental health assessment and monitoring system
          </p>
        </div>

        {/* Stats Overview */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Total Patients</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.totalPatients}</p>
                  </div>
                  <Users className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Active Assessments</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.activeAssessments}</p>
                  </div>
                  <FileText className="h-8 w-8 text-green-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">High Risk</p>
                    <p className="text-2xl font-bold text-red-600">{stats.highRiskPatients}</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-red-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Avg Score</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.averageScore}</p>
                  </div>
                  <BarChart3 className="h-8 w-8 text-purple-600" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Patient List */}
          <div className="lg:col-span-1">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="h-5 w-5" />
                  Patients
                </CardTitle>
                <CardDescription>
                  Select a patient to view assessments
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {patients.map((patient) => (
                    <div
                      key={patient.id}
                      className={`p-4 rounded-lg border cursor-pointer transition-all hover:shadow-md ${
                        selectedPatient?.id === patient.id
                          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                          : 'border-gray-200 dark:border-gray-700 hover:border-gray-300'
                      }`}
                      onClick={() => setSelectedPatient(patient)}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-semibold text-gray-900 dark:text-white">
                          {patient.name}
                        </h3>
                        <div className={`w-3 h-3 rounded-full ${getRiskColor(patient.riskLevel)}`} />
                      </div>
                      <p className="text-sm text-gray-600 dark:text-gray-300">
                        {patient.age} years, {patient.gender}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">
                        Last visit: {patient.lastVisit}
                      </p>
                      <div className="flex gap-2 mt-2">
                        <Badge variant="secondary" className="text-xs">
                          {patient.assessments.length} assessments
                        </Badge>
                        <Badge variant="outline" className="text-xs">
                          {patient.riskLevel} risk
                        </Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Patient Details & Assessments */}
          <div className="lg:col-span-2">
            {selectedPatient ? (
              <Tabs defaultValue="assessments" className="space-y-6">
                <TabsList className="grid w-full grid-cols-3">
                  <TabsTrigger value="assessments">Assessments</TabsTrigger>
                  <TabsTrigger value="new-assessment">New Assessment</TabsTrigger>
                  <TabsTrigger value="analytics">Analytics</TabsTrigger>
                </TabsList>

                <TabsContent value="assessments" className="space-y-6">
                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <FileText className="h-5 w-5" />
                        Assessment History - {selectedPatient.name}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        {selectedPatient.assessments.map((assessment) => (
                          <div key={assessment.id} className="p-4 border rounded-lg">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-semibold text-gray-900 dark:text-white">
                                {assessment.type}
                              </h4>
                              <div className="flex items-center gap-2">
                                <Badge className={getSeverityColor(assessment.severity)}>
                                  {assessment.severity}
                                </Badge>
                                <span className="text-sm text-gray-600 dark:text-gray-300">
                                  Score: {assessment.score}
                                </span>
                              </div>
                            </div>
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                              {new Date(assessment.timestamp).toLocaleString()}
                            </p>
                            {assessment.details.notes && (
                              <p className="text-sm text-gray-600 dark:text-gray-300 mt-2">
                                Notes: {assessment.details.notes}
                              </p>
                            )}
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="new-assessment" className="space-y-6">
                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Target className="h-5 w-5" />
                        New Assessment - {selectedPatient.name}
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-6">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Assessment Type
                        </label>
                        <select
                          value={newAssessment.type}
                          onChange={(e) => setNewAssessment(prev => ({ ...prev, type: e.target.value }))}
                          className="w-full p-2 border rounded-md bg-white dark:bg-gray-800 dark:border-gray-600"
                        >
                          <option value="PHQ-9">PHQ-9 (Depression)</option>
                          <option value="GAD-7">GAD-7 (Anxiety)</option>
                          <option value="YMRS">YMRS (Mania)</option>
                          <option value="PANSS">PANSS (Psychosis)</option>
                        </select>
                      </div>

                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Responses
                        </label>
                        <div className="space-y-3">
                          {newAssessment.responses.map((response, index) => (
                            <div key={index} className="flex items-center gap-3">
                              <span className="text-sm text-gray-600 dark:text-gray-300 w-32">
                                Question {index + 1}:
                              </span>
                              <select
                                value={response}
                                onChange={(e) => {
                                  const newResponses = [...newAssessment.responses];
                                  newResponses[index] = parseInt(e.target.value);
                                  setNewAssessment(prev => ({ ...prev, responses: newResponses }));
                                }}
                                className="flex-1 p-2 border rounded-md bg-white dark:bg-gray-800 dark:border-gray-600"
                              >
                                <option value={0}>Not at all (0)</option>
                                <option value={1}>Several days (1)</option>
                                <option value={2}>More than half the days (2)</option>
                                <option value={3}>Nearly every day (3)</option>
                              </select>
                            </div>
                          ))}
                        </div>
                      </div>

                      <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                          Notes
                        </label>
                        <Textarea
                          value={newAssessment.notes}
                          onChange={(e) => setNewAssessment(prev => ({ ...prev, notes: e.target.value }))}
                          placeholder="Additional notes or observations..."
                          className="w-full"
                          rows={3}
                        />
                      </div>

                      <Button onClick={handleAssessmentSubmit} className="w-full">
                        Submit Assessment
                      </Button>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="analytics" className="space-y-6">
                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <LineChart className="h-5 w-5" />
                        Patient Analytics
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                          <h4 className="font-semibold text-gray-900 dark:text-white mb-3">
                            Score Trends
                          </h4>
                          <div className="space-y-2">
                            {selectedPatient.assessments.map((assessment, index) => (
                              <div key={assessment.id} className="flex items-center gap-3">
                                <span className="text-sm text-gray-600 dark:text-gray-300 w-20">
                                  {assessment.type}
                                </span>
                                <Progress 
                                  value={(assessment.score / 27) * 100} 
                                  className="flex-1"
                                />
                                <span className="text-sm font-medium text-gray-900 dark:text-white w-8">
                                  {assessment.score}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>

                        <div>
                          <h4 className="font-semibold text-gray-900 dark:text-white mb-3">
                            Risk Assessment
                          </h4>
                          <div className="space-y-3">
                            <div className="flex items-center justify-between">
                              <span className="text-sm text-gray-600 dark:text-gray-300">
                                Current Risk Level
                              </span>
                              <Badge className={getRiskColor(selectedPatient.riskLevel)}>
                                {selectedPatient.riskLevel}
                              </Badge>
                            </div>
                            <div className="flex items-center justify-between">
                              <span className="text-sm text-gray-600 dark:text-gray-300">
                                Total Assessments
                              </span>
                              <span className="text-sm font-medium text-gray-900 dark:text-white">
                                {selectedPatient.assessments.length}
                              </span>
                            </div>
                            <div className="flex items-center justify-between">
                              <span className="text-sm text-gray-600 dark:text-gray-300">
                                Last Assessment
                              </span>
                              <span className="text-sm font-medium text-gray-900 dark:text-white">
                                {selectedPatient.assessments.length > 0 
                                  ? new Date(selectedPatient.assessments[selectedPatient.assessments.length - 1].timestamp).toLocaleDateString()
                                  : 'None'
                                }
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>
              </Tabs>
            ) : (
              <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                <CardContent className="p-12 text-center">
                  <Users className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                    Select a Patient
                  </h3>
                  <p className="text-gray-600 dark:text-gray-300">
                    Choose a patient from the list to view their assessments and analytics
                  </p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
