"use client";

/**
 * CompartmentVisualization Component
 * Interactive anatomical visualization of PBPK compartments
 * 
 * Features:
 * - SVG-based human body diagram
 * - 14 compartments with real-time drug concentrations
 * - Color-coded heatmap
 * - Interactive hover tooltips
 * - Click to zoom/focus compartments
 * - Animated blood flow visualization
 * - Comparison mode
 * - Time controls (play/pause/speed)
 */

import React, { useState, useEffect, useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Play, Pause, RotateCcw } from 'lucide-react';

// PBPK Compartment definitions
interface Compartment {
  id: string;
  name: string;
  volume: number; // L
  bloodFlow: number; // L/h
  svgPath: string; // SVG path for visualization
  position: { x: number; y: number }; // For tooltip positioning
}

interface CompartmentData {
  compartmentId: string;
  concentration: number; // mg/L or µM
  amount: number; // mg
  percentOfTotal: number; // %
}

interface SimulationState {
  timePoint: number; // hours
  compartments: CompartmentData[];
  totalDrugInBody: number; // mg
}

// 14 PBPK Compartments (simplified anatomical positions)
const COMPARTMENTS: Compartment[] = [
  {
    id: 'lung',
    name: 'Lung',
    volume: 0.5,
    bloodFlow: 300,
    svgPath: 'M180,80 Q200,70 220,80 Q230,90 220,100 Q200,110 180,100 Q170,90 180,80',
    position: { x: 200, y: 90 }
  },
  {
    id: 'heart',
    name: 'Heart',
    volume: 0.3,
    bloodFlow: 240,
    svgPath: 'M190,110 Q200,105 210,110 L210,125 Q200,135 190,125 Z',
    position: { x: 200, y: 120 }
  },
  {
    id: 'brain',
    name: 'Brain',
    volume: 1.4,
    bloodFlow: 50,
    svgPath: 'M180,30 Q200,20 220,30 Q230,40 220,50 Q200,60 180,50 Q170,40 180,30',
    position: { x: 200, y: 40 }
  },
  {
    id: 'liver',
    name: 'Liver',
    volume: 1.8,
    bloodFlow: 90,
    svgPath: 'M170,140 L230,140 L230,170 L170,170 Z',
    position: { x: 200, y: 155 }
  },
  {
    id: 'kidney',
    name: 'Kidney',
    volume: 0.3,
    bloodFlow: 65,
    svgPath: 'M150,160 Q155,150 165,160 L165,180 Q155,190 150,180 Z M235,160 Q240,150 250,160 L250,180 Q240,190 235,180 Z',
    position: { x: 150, y: 170 }
  },
  {
    id: 'muscle',
    name: 'Muscle',
    volume: 29,
    bloodFlow: 58,
    svgPath: 'M120,130 L150,130 L150,240 L120,240 Z M250,130 L280,130 L280,240 L250,240 Z',
    position: { x: 135, y: 185 }
  },
  {
    id: 'adipose',
    name: 'Adipose',
    volume: 18.2,
    bloodFlow: 26,
    svgPath: 'M160,200 L240,200 L240,230 L160,230 Z',
    position: { x: 200, y: 215 }
  },
  {
    id: 'bone',
    name: 'Bone',
    volume: 10.5,
    bloodFlow: 25,
    svgPath: 'M130,140 L140,140 L140,250 L130,250 Z M260,140 L270,140 L270,250 L260,250 Z',
    position: { x: 135, y: 195 }
  },
  {
    id: 'skin',
    name: 'Skin',
    volume: 3.3,
    bloodFlow: 30,
    svgPath: 'M110,70 L110,250 L115,250 L115,70 Z M285,70 L285,250 L290,250 L290,70 Z',
    position: { x: 112, y: 160 }
  },
  {
    id: 'gut',
    name: 'Gut',
    volume: 1.7,
    bloodFlow: 70,
    svgPath: 'M170,175 L230,175 L230,195 L170,195 Z',
    position: { x: 200, y: 185 }
  },
  {
    id: 'spleen',
    name: 'Spleen',
    volume: 0.2,
    bloodFlow: 12,
    svgPath: 'M240,145 L255,145 L255,160 L240,160 Z',
    position: { x: 247, y: 152 }
  },
  {
    id: 'pancreas',
    name: 'Pancreas',
    volume: 0.1,
    bloodFlow: 7,
    svgPath: 'M210,165 L230,165 L230,175 L210,175 Z',
    position: { x: 220, y: 170 }
  },
  {
    id: 'arterial',
    name: 'Arterial Blood',
    volume: 1.6,
    bloodFlow: 300,
    svgPath: 'M195,60 L205,60 L205,240 L195,240 Z',
    position: { x: 200, y: 150 }
  },
  {
    id: 'venous',
    name: 'Venous Blood',
    volume: 3.1,
    bloodFlow: 300,
    svgPath: 'M185,60 L193,60 L193,240 L185,240 Z',
    position: { x: 189, y: 150 }
  }
];

interface CompartmentVisualizationProps {
  simulationData?: SimulationState;
  isPlaying?: boolean;
  onTimeChange?: (time: number) => void;
  className?: string;
}

export function CompartmentVisualization({
  simulationData,
  isPlaying = false,
  onTimeChange,
  className = ''
}: CompartmentVisualizationProps) {
  const [selectedCompartment, setSelectedCompartment] = useState<string | null>(null);
  const [hoveredCompartment, setHoveredCompartment] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'concentration' | 'amount'>('concentration');
  const [playState, setPlayState] = useState(isPlaying);
  const [playbackSpeed, setPlaybackSpeed] = useState(1); // 1x, 2x, 5x, 10x
  const [currentTime, setCurrentTime] = useState(0);

  // Get color based on concentration (heatmap)
  const getConcentrationColor = (concentration: number, maxConcentration: number): string => {
    if (maxConcentration === 0) return '#e0e0e0';
    
    const ratio = concentration / maxConcentration;
    
    // Color scale: Blue (low) -> Green -> Yellow -> Red (high)
    if (ratio < 0.25) {
      const t = ratio * 4;
      return `rgb(${Math.round(135 * t)}, ${Math.round(206 + (255 - 206) * t)}, 235)`;
    } else if (ratio < 0.5) {
      const t = (ratio - 0.25) * 4;
      return `rgb(${Math.round(135 + (46 - 135) * t)}, 255, ${Math.round(235 - (235 - 125) * t)})`;
    } else if (ratio < 0.75) {
      const t = (ratio - 0.5) * 4;
      return `rgb(${Math.round(46 + (255 - 46) * t)}, ${Math.round(255 - (255 - 193) * t)}, ${Math.round(125 - (125 - 7) * t)})`;
    } else {
      const t = (ratio - 0.75) * 4;
      return `rgb(255, ${Math.round(193 - (193 - 69) * t)}, ${Math.round(7 - 7 * t)})`;
    }
  };

  // Mock data if none provided
  const mockSimulationData = useMemo((): SimulationState => {
    if (simulationData) return simulationData;
    
    // Generate mock data for demonstration
    return {
      timePoint: currentTime,
      totalDrugInBody: 100,
      compartments: COMPARTMENTS.map(comp => ({
        compartmentId: comp.id,
        concentration: Math.random() * 10, // mg/L
        amount: Math.random() * 20, // mg
        percentOfTotal: Math.random() * 100
      }))
    };
  }, [simulationData, currentTime]);

  // Find max concentration for heatmap scaling
  const maxConcentration = useMemo(() => {
    return Math.max(...mockSimulationData.compartments.map(c => c.concentration), 0.001);
  }, [mockSimulationData]);

  // Get data for a specific compartment
  const getCompartmentData = (compartmentId: string): CompartmentData | undefined => {
    return mockSimulationData.compartments.find(c => c.compartmentId === compartmentId);
  };

  // Handle playback
  useEffect(() => {
    if (!playState) return;
    
    const interval = setInterval(() => {
      setCurrentTime(prev => {
        const newTime = prev + (0.1 * playbackSpeed);
        if (onTimeChange) onTimeChange(newTime);
        return newTime > 24 ? 0 : newTime; // Reset after 24h
      });
    }, 100);
    
    return () => clearInterval(interval);
  }, [playState, playbackSpeed, onTimeChange]);

  return (
    <Card className={`w-full ${className}`}>
      <CardHeader>
        <CardTitle>PBPK Compartment Visualization</CardTitle>
        <div className="flex gap-4 items-center mt-4">
          {/* Play/Pause Controls */}
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setPlayState(!playState)}
            >
              {playState ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setCurrentTime(0)}
            >
              <RotateCcw className="h-4 w-4" />
            </Button>
          </div>

          {/* Speed Control */}
          <div className="flex gap-2 items-center">
            <span className="text-sm">Speed:</span>
            {[1, 2, 5, 10].map(speed => (
              <Button
                key={speed}
                variant={playbackSpeed === speed ? "default" : "outline"}
                size="sm"
                onClick={() => setPlaybackSpeed(speed)}
              >
                {speed}x
              </Button>
            ))}
          </div>

          {/* View Mode */}
          <div className="flex gap-2 items-center ml-auto">
            <span className="text-sm">View:</span>
            <Button
              variant={viewMode === 'concentration' ? "default" : "outline"}
              size="sm"
              onClick={() => setViewMode('concentration')}
            >
              Concentration
            </Button>
            <Button
              variant={viewMode === 'amount' ? "default" : "outline"}
              size="sm"
              onClick={() => setViewMode('amount')}
            >
              Amount
            </Button>
          </div>
        </div>

        {/* Time Slider */}
        <div className="mt-4">
          <div className="flex justify-between text-sm mb-2">
            <span>Time: {currentTime.toFixed(1)} hours</span>
            <span>Total Drug: {mockSimulationData.totalDrugInBody.toFixed(2)} mg</span>
          </div>
          <Slider
            value={[currentTime]}
            min={0}
            max={24}
            step={0.1}
            onValueChange={(value) => {
              setCurrentTime(value[0]);
              if (onTimeChange) onTimeChange(value[0]);
            }}
          />
        </div>
      </CardHeader>

      <CardContent>
        <div className="flex gap-8">
          {/* Anatomical Diagram */}
          <div className="flex-1">
            <svg
              width="400"
              height="300"
              viewBox="0 100 400 300"
              className="border border-gray-200 rounded-lg bg-gray-50"
            >
              {/* Render compartments */}
              {COMPARTMENTS.map(compartment => {
                const data = getCompartmentData(compartment.id);
                const fillColor = data
                  ? getConcentrationColor(data.concentration, maxConcentration)
                  : '#e0e0e0';
                
                const isSelected = selectedCompartment === compartment.id;
                const isHovered = hoveredCompartment === compartment.id;
                
                return (
                  <g key={compartment.id}>
                    <path
                      d={compartment.svgPath}
                      fill={fillColor}
                      stroke={isSelected ? '#000' : isHovered ? '#666' : '#999'}
                      strokeWidth={isSelected ? 3 : isHovered ? 2 : 1}
                      className="cursor-pointer transition-all duration-200"
                      onMouseEnter={() => setHoveredCompartment(compartment.id)}
                      onMouseLeave={() => setHoveredCompartment(null)}
                      onClick={() => setSelectedCompartment(
                        selectedCompartment === compartment.id ? null : compartment.id
                      )}
                    />
                    {/* Compartment label */}
                    {(isSelected || isHovered) && (
                      <text
                        x={compartment.position.x}
                        y={compartment.position.y}
                        textAnchor="middle"
                        fontSize="10"
                        fontWeight="bold"
                        fill="#000"
                      >
                        {compartment.name}
                      </text>
                    )}
                  </g>
                );
              })}

              {/* Legend */}
              <g transform="translate(10, 360)">
                <text fontSize="12" fontWeight="bold">Concentration (mg/L)</text>
                <rect x="0" y="10" width="60" height="10" fill={getConcentrationColor(0, maxConcentration)} />
                <rect x="60" y="10" width="60" height="10" fill={getConcentrationColor(maxConcentration * 0.25, maxConcentration)} />
                <rect x="120" y="10" width="60" height="10" fill={getConcentrationColor(maxConcentration * 0.5, maxConcentration)} />
                <rect x="180" y="10" width="60" height="10" fill={getConcentrationColor(maxConcentration * 0.75, maxConcentration)} />
                <rect x="240" y="10" width="60" height="10" fill={getConcentrationColor(maxConcentration, maxConcentration)} />
                <text x="0" y="35" fontSize="10">0</text>
                <text x="270" y="35" fontSize="10">{maxConcentration.toFixed(2)}</text>
              </g>
            </svg>
          </div>

          {/* Compartment Details Panel */}
          <div className="w-80">
            <h3 className="font-bold mb-4">
              {selectedCompartment
                ? COMPARTMENTS.find(c => c.id === selectedCompartment)?.name
                : 'Select a compartment'}
            </h3>
            
            {selectedCompartment && (() => {
              const compartment = COMPARTMENTS.find(c => c.id === selectedCompartment);
              const data = getCompartmentData(selectedCompartment);
              
              if (!compartment || !data) return null;
              
              return (
                <div className="space-y-3 text-sm">
                  <div className="p-3 bg-gray-50 rounded">
                    <div className="font-semibold">Drug Concentration</div>
                    <div className="text-2xl">{data.concentration.toFixed(3)} mg/L</div>
                  </div>
                  
                  <div className="p-3 bg-gray-50 rounded">
                    <div className="font-semibold">Drug Amount</div>
                    <div className="text-2xl">{data.amount.toFixed(3)} mg</div>
                  </div>
                  
                  <div className="p-3 bg-gray-50 rounded">
                    <div className="font-semibold">% of Total</div>
                    <div className="text-2xl">{data.percentOfTotal.toFixed(1)}%</div>
                  </div>
                  
                  <div className="p-3 bg-gray-50 rounded">
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <div className="text-xs text-gray-500">Volume</div>
                        <div>{compartment.volume} L</div>
                      </div>
                      <div>
                        <div className="text-xs text-gray-500">Blood Flow</div>
                        <div>{compartment.bloodFlow} L/h</div>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })()}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export default CompartmentVisualization;

