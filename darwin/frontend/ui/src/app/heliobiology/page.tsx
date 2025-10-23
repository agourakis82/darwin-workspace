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
  Sun, 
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
  Thermometer
} from 'lucide-react';

interface SolarData {
  timestamp: string;
  sunspotNumber: number;
  solarFlux: number;
  geomagneticIndex: number;
  cosmicRayIntensity: number;
  solarWindSpeed: number;
  interplanetaryMagneticField: number;
}

interface HealthCorrelation {
  condition: string;
  correlation: number;
  significance: number;
  sampleSize: number;
  lastUpdated: string;
}

interface HeliobiologyStats {
  currentSolarActivity: string;
  geomagneticStormLevel: string;
  cosmicRayLevel: string;
  healthAlerts: number;
  correlations: {
    cardiovascular: number;
    neurological: number;
    psychiatric: number;
    immunological: number;
  };
}

export default function HeliobiologyDashboard() {
  const [solarData, setSolarData] = useState<SolarData[]>([]);
  const [healthCorrelations, setHealthCorrelations] = useState<HealthCorrelation[]>([]);
  const [stats, setStats] = useState<HeliobiologyStats | null>(null);
  const [selectedTimeframe, setSelectedTimeframe] = useState('24h');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadHeliobiologyData();
  }, [selectedTimeframe]);

  const loadHeliobiologyData = async () => {
    try {
      setIsLoading(true);
      
      // Mock solar data - replace with actual API calls
      const mockSolarData: SolarData[] = [
        {
          timestamp: '2024-01-15T00:00:00Z',
          sunspotNumber: 45,
          solarFlux: 125.5,
          geomagneticIndex: 3.2,
          cosmicRayIntensity: 2850,
          solarWindSpeed: 420,
          interplanetaryMagneticField: 4.8
        },
        {
          timestamp: '2024-01-15T06:00:00Z',
          sunspotNumber: 52,
          solarFlux: 128.3,
          geomagneticIndex: 4.1,
          cosmicRayIntensity: 2780,
          solarWindSpeed: 450,
          interplanetaryMagneticField: 5.2
        },
        {
          timestamp: '2024-01-15T12:00:00Z',
          sunspotNumber: 48,
          solarFlux: 126.8,
          geomagneticIndex: 2.8,
          cosmicRayIntensity: 2920,
          solarWindSpeed: 380,
          interplanetaryMagneticField: 4.1
        },
        {
          timestamp: '2024-01-15T18:00:00Z',
          sunspotNumber: 55,
          solarFlux: 131.2,
          geomagneticIndex: 5.5,
          cosmicRayIntensity: 2650,
          solarWindSpeed: 520,
          interplanetaryMagneticField: 6.1
        }
      ];

      const mockHealthCorrelations: HealthCorrelation[] = [
        {
          condition: 'Cardiovascular Events',
          correlation: 0.73,
          significance: 0.001,
          sampleSize: 15420,
          lastUpdated: '2024-01-15T10:00:00Z'
        },
        {
          condition: 'Migraine Headaches',
          correlation: 0.68,
          significance: 0.002,
          sampleSize: 8930,
          lastUpdated: '2024-01-15T10:00:00Z'
        },
        {
          condition: 'Depression Episodes',
          correlation: 0.45,
          significance: 0.01,
          sampleSize: 12350,
          lastUpdated: '2024-01-15T10:00:00Z'
        },
        {
          condition: 'Sleep Disturbances',
          correlation: 0.52,
          significance: 0.005,
          sampleSize: 18760,
          lastUpdated: '2024-01-15T10:00:00Z'
        },
        {
          condition: 'Immune Response',
          correlation: -0.38,
          significance: 0.02,
          sampleSize: 6780,
          lastUpdated: '2024-01-15T10:00:00Z'
        }
      ];

      const mockStats: HeliobiologyStats = {
        currentSolarActivity: 'Moderate',
        geomagneticStormLevel: 'G2',
        cosmicRayLevel: 'Elevated',
        healthAlerts: 3,
        correlations: {
          cardiovascular: 0.73,
          neurological: 0.68,
          psychiatric: 0.45,
          immunological: -0.38
        }
      };

      setSolarData(mockSolarData);
      setHealthCorrelations(mockHealthCorrelations);
      setStats(mockStats);
    } catch (error) {
      console.error('Error loading heliobiology data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getActivityColor = (activity: string) => {
    switch (activity) {
      case 'Low': return 'text-green-600 bg-green-100';
      case 'Moderate': return 'text-yellow-600 bg-yellow-100';
      case 'High': return 'text-orange-600 bg-orange-100';
      case 'Extreme': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getStormLevelColor = (level: string) => {
    switch (level) {
      case 'G1': return 'text-green-600 bg-green-100';
      case 'G2': return 'text-yellow-600 bg-yellow-100';
      case 'G3': return 'text-orange-600 bg-orange-100';
      case 'G4': return 'text-red-600 bg-red-100';
      case 'G5': return 'text-red-800 bg-red-200';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getCorrelationColor = (correlation: number) => {
    const abs = Math.abs(correlation);
    if (abs >= 0.7) return 'text-red-600';
    if (abs >= 0.5) return 'text-orange-600';
    if (abs >= 0.3) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getCorrelationStrength = (correlation: number) => {
    const abs = Math.abs(correlation);
    if (abs >= 0.7) return 'Strong';
    if (abs >= 0.5) return 'Moderate';
    if (abs >= 0.3) return 'Weak';
    return 'Very Weak';
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-yellow-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-yellow-50 via-orange-50 to-red-50 dark:from-gray-900 dark:via-yellow-900 dark:to-orange-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-4">
            <Sun className="h-8 w-8 text-yellow-600" />
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
              Heliobiology Dashboard
            </h1>
          </div>
          <p className="text-gray-600 dark:text-gray-300">
            Solar activity monitoring and health correlation analysis
          </p>
        </div>

        {/* Timeframe Selector */}
        <div className="mb-6">
          <div className="flex gap-2">
            {['1h', '6h', '24h', '7d', '30d'].map((timeframe) => (
              <Button
                key={timeframe}
                variant={selectedTimeframe === timeframe ? 'default' : 'outline'}
                size="sm"
                onClick={() => setSelectedTimeframe(timeframe)}
              >
                {timeframe}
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
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Solar Activity</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.currentSolarActivity}</p>
                  </div>
                  <Sun className="h-8 w-8 text-yellow-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Geomagnetic Storm</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.geomagneticStormLevel}</p>
                  </div>
                  <Zap className="h-8 w-8 text-blue-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Cosmic Rays</p>
                    <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.cosmicRayLevel}</p>
                  </div>
                  <Globe className="h-8 w-8 text-purple-600" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Health Alerts</p>
                    <p className="text-2xl font-bold text-red-600">{stats.healthAlerts}</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-red-600" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Solar Activity Data */}
          <div className="space-y-6">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="h-5 w-5" />
                  Solar Activity Data
                </CardTitle>
                <CardDescription>
                  Real-time solar and geomagnetic measurements
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {solarData.map((data, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-3">
                        <h4 className="font-semibold text-gray-900 dark:text-white">
                          {new Date(data.timestamp).toLocaleString()}
                        </h4>
                        <Badge variant="outline">
                          {selectedTimeframe}
                        </Badge>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">Sunspot Number:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.sunspotNumber}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">Solar Flux:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.solarFlux} sfu</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">Geomagnetic Index:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.geomagneticIndex}</span>
                          </div>
                        </div>
                        
                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">Cosmic Rays:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.cosmicRayIntensity}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">Solar Wind:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.solarWindSpeed} km/s</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-gray-600 dark:text-gray-300">IMF:</span>
                            <span className="font-medium text-gray-900 dark:text-white">{data.interplanetaryMagneticField} nT</span>
                          </div>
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
                  <TrendingUp className="h-5 w-5" />
                  Activity Trends
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600 dark:text-gray-300">Solar Flux Trend</span>
                      <span className="text-gray-900 dark:text-white">+2.3%</span>
                    </div>
                    <Progress value={65} className="h-2" />
                  </div>
                  
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600 dark:text-gray-300">Geomagnetic Activity</span>
                      <span className="text-gray-900 dark:text-white">+15.2%</span>
                    </div>
                    <Progress value={78} className="h-2" />
                  </div>
                  
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600 dark:text-gray-300">Cosmic Ray Intensity</span>
                      <span className="text-gray-900 dark:text-white">-3.1%</span>
                    </div>
                    <Progress value={42} className="h-2" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Health Correlations */}
          <div className="space-y-6">
            <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="h-5 w-5" />
                  Health Correlations
                </CardTitle>
                <CardDescription>
                  Statistical correlations between solar activity and health outcomes
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {healthCorrelations.map((correlation, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-semibold text-gray-900 dark:text-white">
                          {correlation.condition}
                        </h4>
                        <Badge className={getCorrelationColor(correlation.correlation)}>
                          {correlation.correlation > 0 ? '+' : ''}{correlation.correlation.toFixed(2)}
                        </Badge>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Strength:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {getCorrelationStrength(Math.abs(correlation.correlation))}
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Significance:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            p &lt; {correlation.significance}
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Sample Size:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {correlation.sampleSize.toLocaleString()}
                          </p>
                        </div>
                        <div>
                          <p className="text-gray-600 dark:text-gray-300">Last Updated:</p>
                          <p className="font-medium text-gray-900 dark:text-white">
                            {new Date(correlation.lastUpdated).toLocaleDateString()}
                          </p>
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
                  <BarChart3 className="h-5 w-5" />
                  Correlation Summary
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {Object.entries(stats?.correlations || {}).map(([category, correlation]) => (
                    <div key={category} className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-700 dark:text-gray-300 capitalize">
                        {category}
                      </span>
                      <div className="flex items-center gap-2">
                        <Progress 
                          value={Math.abs(correlation) * 100} 
                          className="w-20 h-2"
                        />
                        <span className={`text-sm font-medium ${getCorrelationColor(correlation)}`}>
                          {correlation > 0 ? '+' : ''}{correlation.toFixed(2)}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Alerts Section */}
        <div className="mt-8">
          <Card className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm border-0 shadow-lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="h-5 w-5" />
                Health Alerts & Recommendations
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <Alert className="border-orange-200 bg-orange-50 dark:bg-orange-900/20">
                  <AlertTriangle className="h-4 w-4 text-orange-600" />
                  <AlertDescription className="text-orange-800 dark:text-orange-200">
                    <strong>Moderate Geomagnetic Storm (G2) Active:</strong> Increased risk of cardiovascular events and migraine headaches. 
                    Monitor patients with known sensitivity to geomagnetic activity.
                  </AlertDescription>
                </Alert>
                
                <Alert className="border-yellow-200 bg-yellow-50 dark:bg-yellow-900/20">
                  <Sun className="h-4 w-4 text-yellow-600" />
                  <AlertDescription className="text-yellow-800 dark:text-yellow-200">
                    <strong>Elevated Solar Flux:</strong> Enhanced UV radiation levels. Advise patients to take appropriate sun protection measures.
                  </AlertDescription>
                </Alert>
                
                <Alert className="border-blue-200 bg-blue-50 dark:bg-blue-900/20">
                  <Globe className="h-4 w-4 text-blue-600" />
                  <AlertDescription className="text-blue-800 dark:text-blue-200">
                    <strong>Cosmic Ray Levels:</strong> Slightly elevated cosmic ray intensity may affect sleep patterns and immune function in sensitive individuals.
                  </AlertDescription>
                </Alert>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
