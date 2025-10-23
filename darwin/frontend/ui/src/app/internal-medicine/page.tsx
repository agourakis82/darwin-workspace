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
  Stethoscope, 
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
  LineChart,
  Heart,
  Zap,
  Droplets,
  Thermometer
} from 'lucide-react';

interface LabResult {
  id: string;
  test: string;
  value: number;
  unit: string;
  reference: string;
  status: 'normal' | 'high' | 'low' | 'critical';
  timestamp: string;
}

interface VitalSign {
  id: string;
  type: string;
  value: number;
  unit: string;
  timestamp: string;
}

interface Diagnosis {
  id: string;
  condition: string;
  confidence: number;
  symptoms: string[];
  recommendations: string[];
  timestamp: string;
}

interface PatientData {
  id: string;
  name: string;
  age: number;
  gender: string;
  labResults: LabResult[];
  vitalSigns: VitalSign[];
  diagnoses: Diagnosis[];
  riskLevel: string;
  lastVisit: string;
}

interface InternalMedicineStats {
  totalPatients: number;
  activeCases: number;
  criticalAlerts: number;
  averageAge: number;
  conditions: {
    cardiovascular: number;
    diabetes: number;
    hypertension: number;
    respiratory: number;
    gastrointestinal: number;
  };
}

export default function InternalMedicineDashboard() {
  const [patients, setPatients] = useState<PatientData[]>([]);
  const [stats, setStats] = useState<InternalMedicineStats | null>(null);
  const [selectedPatient, setSelectedPatient] = useState<PatientData | null>(null);
  const [newVitalSign, setNewVitalSign] = useState({
    type: 'blood_pressure',
    systolic: '',
    diastolic: '',
    heartRate: '',
    temperature: '',
    notes: ''
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadInternalMedicineData();
  }, []);

  const loadInternalMedicineData = async () => {
    try {
      setIsLoading(true);
      
      // Mock data - replace with actual API calls
      const mockPatients: PatientData[] = [
        {
          id: '1',
          name: 'Robert Johnson',
          age: 65,
          gender: 'Male',
          labResults: [
            {
              id: '1',
              test: 'Glucose',
              value: 145,
              unit: 'mg/dL',
              reference: '70-100',
              status: 'high',
              timestamp: '2024-01-15T09:00:00Z'
            },
            {
              id: '2',
              test: 'Cholesterol',
              value: 220,
              unit: 'mg/dL',
              reference: '<200',
              status: 'high',
              timestamp: '2024-01-15T09:00:00Z'
            },
            {
              id: '3',
              test: 'Creatinine',
              value: 1.1,
              unit: 'mg/dL',
              reference: '0.6-1.2',
              status: 'normal',
              timestamp: '2024-01-15T09:00:00Z'
            }
          ],
          vitalSigns: [
            {
              id: '1',
              type: 'blood_pressure',
              value: 150,
              unit: 'mmHg',
              timestamp: '2024-01-15T10:00:00Z'
            },
            {
              id: '2',
              type: 'heart_rate',
              value: 85,
              unit: 'bpm',
              timestamp: '2024-01-15T10:00:00Z'
            },
            {
              id: '3',
              type: 'temperature',
              value: 98.6,
              unit: '°F',
              timestamp: '2024-01-15T10:00:00Z'
            }
          ],
          diagnoses: [
            {
              id: '1',
              condition: 'Type 2 Diabetes',
              confidence: 0.85,
              symptoms: ['Elevated glucose', 'Polyuria', 'Weight loss'],
              recommendations: ['Diet modification', 'Metformin', 'Regular monitoring'],
              timestamp: '2024-01-15T11:00:00Z'
            },
            {
              id: '2',
              condition: 'Hypertension',
              confidence: 0.78,
              symptoms: ['Elevated BP', 'Headaches'],
              recommendations: ['ACE inhibitor', 'Lifestyle changes', 'BP monitoring'],
              timestamp: '2024-01-15T11:00:00Z'
            }
          ],
          riskLevel: 'High',
          lastVisit: '2024-01-15'
        },
        {
          id: '2',
          name: 'Maria Garcia',
          age: 42,
          gender: 'Female',
          labResults: [
            {
              id: '4',
              test: 'Hemoglobin',
              value: 12.5,
              unit: 'g/dL',
              reference: '12-16',
              status: 'normal',
              timestamp: '2024-01-14T14:00:00Z'
            }
          ],
          vitalSigns: [
            {
              id: '4',
              type: 'blood_pressure',
              value: 120,
              unit: 'mmHg',
              timestamp: '2024-01-14T14:30:00Z'
            }
          ],
          diagnoses: [
            {
              id: '3',
              condition: 'Iron Deficiency Anemia',
              confidence: 0.72,
              symptoms: ['Fatigue', 'Pale skin', 'Low hemoglobin'],
              recommendations: ['Iron supplements', 'Diet rich in iron', 'Follow-up in 3 months'],
              timestamp: '2024-01-14T15:00:00Z'
            }
          ],
          riskLevel: 'Low',
          lastVisit: '2024-01-14'
        }
      ];

      const mockStats: InternalMedicineStats = {
        totalPatients: 234,
        activeCases: 156,
        criticalAlerts: 8,
        averageAge: 58.5,
        conditions: {
          cardiovascular: 45,
          diabetes: 38,
          hypertension: 67,
          respiratory: 23,
          gastrointestinal: 34
        }
      };

      setPatients(mockPatients);
      setStats(mockStats);
    } catch (error) {
      console.error('Error loading internal medicine data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleVitalSignSubmit = async () => {
    if (!selectedPatient) return;

    try {
      const newVitalSigns: VitalSign[] = [];
      
      if (newVitalSign.systolic && newVitalSign.diastolic) {
        newVitalSigns.push({
          id: Date.now().toString(),
          type: 'blood_pressure',
          value: parseInt(newVitalSign.systolic),
          unit: 'mmHg',
          timestamp: new Date().toISOString()
        });
      }
      
      if (newVitalSign.heartRate) {
        newVitalSigns.push({
          id: (Date.now() + 1).toString(),
          type: 'heart_rate',
          value: parseInt(newVitalSign.heartRate),
          unit: 'bpm',
          timestamp: new Date().toISOString()
        });
      }
      
      if (newVitalSign.temperature) {
        newVitalSigns.push({
          id: (Date.now() + 2).toString(),
          type: 'temperature',
          value: parseFloat(newVitalSign.temperature),
          unit: '°F',
          timestamp: new Date().toISOString()
        });
      }

      // Update patient data
      setPatients(prev => prev.map(patient => 
        patient.id === selectedPatient.id 
          ? { ...patient, vitalSigns: [...patient.vitalSigns, ...newVitalSigns] }
          : patient
      ));

      // Reset form
      setNewVitalSign({
        type: 'blood_pressure',
        systolic: '',
        diastolic: '',
        heartRate: '',
        temperature: '',
        notes: ''
      });

      // Update selected patient
      const updatedPatient = {
        ...selectedPatient,
        vitalSigns: [...selectedPatient.vitalSigns, ...newVitalSigns]
      };
      setSelectedPatient(updatedPatient);

    } catch (error) {
      console.error('Error submitting vital signs:', error);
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

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'critical': return 'text-red-600 bg-red-100';
      case 'high': return 'text-orange-600 bg-orange-100';
      case 'low': return 'text-blue-600 bg-blue-100';
      case 'normal': return 'text-green-600 bg-green-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getVitalIcon = (type: string) => {
    switch (type) {
      case 'blood_pressure': return <Activity className="h-4 w-4" />;
      case 'heart_rate': return <Heart className="h-4 w-4" />;
      case 'temperature': return <Thermometer className="h-4 w-4" />;
      default: return <Activity className="h-4 w-4" />;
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
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-blue-50 to-indigo-50 dark:from-gray-900 dark:via-green-900 dark:to-blue-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-4">
            <Stethoscope className="h-8 w-8 text-green-600" />
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Internal Medicine Dashboard
            </h1>
          </div>
          <p className="text-gray-600 dark:text-gray-300">
            Comprehensive internal medicine diagnosis and monitoring system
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
                  <Users className="h-8 w-8 text-green-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Active Cases</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.activeCases}</p>
                  </div>
                  <FileText className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Critical Alerts</p>
                    <p className="text-2xl font-bold text-red-600">{stats.criticalAlerts}</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-red-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Avg Age</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.averageAge}</p>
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
                  Select a patient to view medical data
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {patients.map((patient) => (
                    <div
                      key={patient.id}
                      className={`p-4 rounded-lg border cursor-pointer transition-all hover:shadow-md ${
                        selectedPatient?.id === patient.id
                          ? 'border-green-500 bg-green-50 dark:bg-green-900/20'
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
                          {patient.diagnoses.length} diagnoses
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

          {/* Patient Details & Medical Data */}
          <div className="lg:col-span-2">
            {selectedPatient ? (
              <Tabs defaultValue="overview" className="space-y-6">
                <TabsList className="grid w-full grid-cols-4">
                  <TabsTrigger value="overview">Overview</TabsTrigger>
                  <TabsTrigger value="lab-results">Lab Results</TabsTrigger>
                  <TabsTrigger value="vital-signs">Vital Signs</TabsTrigger>
                  <TabsTrigger value="diagnoses">Diagnoses</TabsTrigger>
                </TabsList>

                <TabsContent value="overview" className="space-y-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <Droplets className="h-5 w-5" />
                          Recent Lab Results
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {selectedPatient.labResults.slice(0, 3).map((result) => (
                            <div key={result.id} className="flex items-center justify-between p-3 border rounded-lg">
                              <div>
                                <p className="font-medium text-gray-900 dark:text-white">{result.test}</p>
                                <p className="text-sm text-gray-600 dark:text-gray-300">
                                  {result.value} {result.unit}
                                </p>
                              </div>
                              <Badge className={getStatusColor(result.status)}>
                                {result.status}
                              </Badge>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <Activity className="h-5 w-5" />
                          Recent Vital Signs
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {selectedPatient.vitalSigns.slice(0, 3).map((vital) => (
                            <div key={vital.id} className="flex items-center gap-3 p-3 border rounded-lg">
                              {getVitalIcon(vital.type)}
                              <div className="flex-1">
                                <p className="font-medium text-gray-900 dark:text-white capitalize">
                                  {vital.type.replace('_', ' ')}
                                </p>
                                <p className="text-sm text-gray-600 dark:text-gray-300">
                                  {vital.value} {vital.unit}
                                </p>
                              </div>
                              <span className="text-xs text-gray-500 dark:text-gray-400">
                                {new Date(vital.timestamp).toLocaleDateString()}
                              </span>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  </div>

                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Target className="h-5 w-5" />
                        Active Diagnoses
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        {selectedPatient.diagnoses.map((diagnosis) => (
                          <div key={diagnosis.id} className="p-4 border rounded-lg">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-semibold text-gray-900 dark:text-white">
                                {diagnosis.condition}
                              </h4>
                              <Badge variant="outline">
                                {Math.round(diagnosis.confidence * 100)}% confidence
                              </Badge>
                            </div>
                            <div className="mb-3">
                              <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                                Symptoms:
                              </p>
                              <div className="flex flex-wrap gap-1">
                                {diagnosis.symptoms.map((symptom, index) => (
                                  <Badge key={index} variant="secondary" className="text-xs">
                                    {symptom}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                            <div>
                              <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                                Recommendations:
                              </p>
                              <ul className="text-sm text-gray-600 dark:text-gray-300 list-disc list-inside">
                                {diagnosis.recommendations.map((rec, index) => (
                                  <li key={index}>{rec}</li>
                                ))}
                              </ul>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="lab-results" className="space-y-6">
                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Droplets className="h-5 w-5" />
                        Laboratory Results
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        {selectedPatient.labResults.map((result) => (
                          <div key={result.id} className="p-4 border rounded-lg">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-semibold text-gray-900 dark:text-white">
                                {result.test}
                              </h4>
                              <Badge className={getStatusColor(result.status)}>
                                {result.status}
                              </Badge>
                            </div>
                            <div className="grid grid-cols-2 gap-4 text-sm">
                              <div>
                                <p className="text-gray-600 dark:text-gray-300">Value:</p>
                                <p className="font-medium text-gray-900 dark:text-white">
                                  {result.value} {result.unit}
                                </p>
                              </div>
                              <div>
                                <p className="text-gray-600 dark:text-gray-300">Reference:</p>
                                <p className="font-medium text-gray-900 dark:text-white">
                                  {result.reference}
                                </p>
                              </div>
                            </div>
                            <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                              {new Date(result.timestamp).toLocaleString()}
                            </p>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="vital-signs" className="space-y-6">
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <Activity className="h-5 w-5" />
                          Vital Signs History
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          {selectedPatient.vitalSigns.map((vital) => (
                            <div key={vital.id} className="flex items-center gap-3 p-3 border rounded-lg">
                              {getVitalIcon(vital.type)}
                              <div className="flex-1">
                                <p className="font-medium text-gray-900 dark:text-white capitalize">
                                  {vital.type.replace('_', ' ')}
                                </p>
                                <p className="text-sm text-gray-600 dark:text-gray-300">
                                  {vital.value} {vital.unit}
                                </p>
                              </div>
                              <span className="text-xs text-gray-500 dark:text-gray-400">
                                {new Date(vital.timestamp).toLocaleString()}
                              </span>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <Target className="h-5 w-5" />
                          Add New Vital Signs
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                              Systolic BP
                            </label>
                            <Input
                              value={newVitalSign.systolic}
                              onChange={(e) => setNewVitalSign(prev => ({ ...prev, systolic: e.target.value }))}
                              placeholder="120"
                              type="number"
                            />
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                              Diastolic BP
                            </label>
                            <Input
                              value={newVitalSign.diastolic}
                              onChange={(e) => setNewVitalSign(prev => ({ ...prev, diastolic: e.target.value }))}
                              placeholder="80"
                              type="number"
                            />
                          </div>
                        </div>
                        
                        <div>
                          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                            Heart Rate (bpm)
                          </label>
                          <Input
                            value={newVitalSign.heartRate}
                            onChange={(e) => setNewVitalSign(prev => ({ ...prev, heartRate: e.target.value }))}
                            placeholder="72"
                            type="number"
                          />
                        </div>
                        
                        <div>
                          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                            Temperature (°F)
                          </label>
                          <Input
                            value={newVitalSign.temperature}
                            onChange={(e) => setNewVitalSign(prev => ({ ...prev, temperature: e.target.value }))}
                            placeholder="98.6"
                            type="number"
                            step="0.1"
                          />
                        </div>
                        
                        <div>
                          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                            Notes
                          </label>
                          <Textarea
                            value={newVitalSign.notes}
                            onChange={(e) => setNewVitalSign(prev => ({ ...prev, notes: e.target.value }))}
                            placeholder="Additional observations..."
                            rows={2}
                          />
                        </div>
                        
                        <Button onClick={handleVitalSignSubmit} className="w-full">
                          Add Vital Signs
                        </Button>
                      </CardContent>
                    </Card>
                  </div>
                </TabsContent>

                <TabsContent value="diagnoses" className="space-y-6">
                  <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Target className="h-5 w-5" />
                        Medical Diagnoses
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-6">
                        {selectedPatient.diagnoses.map((diagnosis) => (
                          <div key={diagnosis.id} className="p-6 border rounded-lg">
                            <div className="flex items-center justify-between mb-4">
                              <h4 className="text-lg font-semibold text-gray-900 dark:text-white">
                                {diagnosis.condition}
                              </h4>
                              <div className="flex items-center gap-2">
                                <Badge variant="outline">
                                  {Math.round(diagnosis.confidence * 100)}% confidence
                                </Badge>
                                <span className="text-sm text-gray-500 dark:text-gray-400">
                                  {new Date(diagnosis.timestamp).toLocaleDateString()}
                                </span>
                              </div>
                            </div>
                            
                            <div className="mb-4">
                              <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Symptoms:
                              </p>
                              <div className="flex flex-wrap gap-2">
                                {diagnosis.symptoms.map((symptom, index) => (
                                  <Badge key={index} variant="secondary">
                                    {symptom}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                            
                            <div>
                              <p className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Treatment Recommendations:
                              </p>
                              <ul className="space-y-1">
                                {diagnosis.recommendations.map((rec, index) => (
                                  <li key={index} className="text-sm text-gray-600 dark:text-gray-300 flex items-start gap-2">
                                    <CheckCircle className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                                    {rec}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </TabsContent>
              </Tabs>
            ) : (
              <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
                <CardContent className="p-12 text-center">
                  <Stethoscope className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                    Select a Patient
                  </h3>
                  <p className="text-gray-600 dark:text-gray-300">
                    Choose a patient from the list to view their medical data and diagnoses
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
