"use client";

import React, { useState, useMemo } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  BarChart3, 
  LineChart, 
  PieChart, 
  Scatter, 
  Heatmap, 
  Download,
  Settings,
  Eye,
  EyeOff,
  Maximize2,
  RotateCcw
} from "lucide-react";
import Plot from 'react-plotly.js';

interface PlotData {
  x: any[];
  y: any[];
  z?: any[][];
  labels?: string[];
  values?: number[];
  text?: string[];
  name?: string;
  type?: string;
  mode?: string;
  marker?: any;
  line?: any;
  colorscale?: any;
}

interface ScientificPlotsProps {
  data: PlotData[];
  title: string;
  description?: string;
  plotType?: 'line' | 'bar' | 'scatter' | 'heatmap' | 'pie' | '3d' | 'surface';
  width?: number | string;
  height?: number;
  showControls?: boolean;
  showLegend?: boolean;
  showToolbar?: boolean;
  responsive?: boolean;
  className?: string;
  onDataPointClick?: (point: any) => void;
  onPlotClick?: (event: any) => void;
  customLayout?: any;
  customConfig?: any;
}

const ScientificPlots: React.FC<ScientificPlotsProps> = ({
  data,
  title,
  description,
  plotType = 'line',
  width = '100%',
  height = 400,
  showControls = true,
  showLegend = true,
  showToolbar = true,
  responsive = true,
  className = "",
  onDataPointClick,
  onPlotClick,
  customLayout,
  customConfig
}) => {
  const [currentPlotType, setCurrentPlotType] = useState(plotType);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [plotSettings, setPlotSettings] = useState({
    showGrid: true,
    showZeroLine: true,
    showBackground: false,
    theme: 'light'
  });

  // Generate plot configuration based on type
  const plotConfig = useMemo(() => {
    const baseConfig = {
      responsive: responsive,
      displayModeBar: showToolbar,
      modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d'],
      ...customConfig
    };

    return baseConfig;
  }, [responsive, showToolbar, customConfig]);

  // Generate plot layout
  const plotLayout = useMemo(() => {
    const baseLayout = {
      title: {
        text: title,
        font: { size: 16, family: 'Arial, sans-serif' }
      },
      showlegend: showLegend,
      plot_bgcolor: plotSettings.showBackground ? '#f8f9fa' : 'white',
      paper_bgcolor: 'white',
      font: { family: 'Arial, sans-serif', size: 12 },
      margin: { t: 50, b: 50, l: 50, r: 50 },
      ...customLayout
    };

    // Add grid settings
    if (plotSettings.showGrid) {
      baseLayout.xaxis = {
        ...baseLayout.xaxis,
        showgrid: true,
        gridcolor: '#e0e0e0',
        gridwidth: 1
      };
      baseLayout.yaxis = {
        ...baseLayout.yaxis,
        showgrid: true,
        gridcolor: '#e0e0e0',
        gridwidth: 1
      };
    }

    // Add zero line
    if (plotSettings.showZeroLine) {
      baseLayout.xaxis = {
        ...baseLayout.xaxis,
        zeroline: true,
        zerolinecolor: '#666',
        zerolinewidth: 1
      };
      baseLayout.yaxis = {
        ...baseLayout.yaxis,
        zeroline: true,
        zerolinecolor: '#666',
        zerolinewidth: 1
      };
    }

    return baseLayout;
  }, [title, showLegend, plotSettings, customLayout]);

  // Transform data based on plot type
  const transformedData = useMemo(() => {
    return data.map((dataset, index) => {
      const baseData = {
        name: dataset.name || `Series ${index + 1}`,
        ...dataset
      };

      switch (currentPlotType) {
        case 'line':
          return {
            ...baseData,
            type: 'scatter',
            mode: 'lines+markers',
            line: { width: 2, ...dataset.line }
          };

        case 'bar':
          return {
            ...baseData,
            type: 'bar',
            marker: { 
              color: `hsl(${index * 60}, 70%, 50%)`,
              ...dataset.marker 
            }
          };

        case 'scatter':
          return {
            ...baseData,
            type: 'scatter',
            mode: 'markers',
            marker: { 
              size: 8,
              color: `hsl(${index * 60}, 70%, 50%)`,
              ...dataset.marker 
            }
          };

        case 'heatmap':
          return {
            ...baseData,
            type: 'heatmap',
            z: dataset.z,
            colorscale: dataset.colorscale || 'Viridis'
          };

        case 'pie':
          return {
            ...baseData,
            type: 'pie',
            labels: dataset.labels,
            values: dataset.values,
            textinfo: 'label+percent',
            textposition: 'outside'
          };

        case '3d':
          return {
            ...baseData,
            type: 'scatter3d',
            mode: 'markers',
            marker: { 
              size: 5,
              color: `hsl(${index * 60}, 70%, 50%)`,
              ...dataset.marker 
            }
          };

        case 'surface':
          return {
            ...baseData,
            type: 'surface',
            z: dataset.z,
            colorscale: dataset.colorscale || 'Viridis'
          };

        default:
          return baseData;
      }
    });
  }, [data, currentPlotType]);

  // Handle plot events
  const handlePlotClick = (event: any) => {
    if (onDataPointClick && event.points && event.points.length > 0) {
      onDataPointClick(event.points[0]);
    }
    if (onPlotClick) {
      onPlotClick(event);
    }
  };

  // Export plot as image
  const exportPlot = (format: 'png' | 'svg' | 'pdf' | 'jpeg') => {
    const plotElement = document.querySelector('.plotly-graph-div');
    if (plotElement) {
      // This would need to be implemented with Plotly's export functionality
      console.log(`Exporting plot as ${format}`);
    }
  };

  // Reset plot settings
  const resetSettings = () => {
    setPlotSettings({
      showGrid: true,
      showZeroLine: true,
      showBackground: false,
      theme: 'light'
    });
  };

  return (
    <Card className={`${className} ${isFullscreen ? 'fixed inset-0 z-50' : ''}`}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5" />
              {title}
            </CardTitle>
            {description && (
              <CardDescription>{description}</CardDescription>
            )}
          </div>
          <div className="flex items-center gap-2">
            {showControls && (
              <>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowSettings(!showSettings)}
                >
                  <Settings className="h-4 w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setIsFullscreen(!isFullscreen)}
                >
                  <Maximize2 className="h-4 w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={resetSettings}
                >
                  <RotateCcw className="h-4 w-4" />
                </Button>
              </>
            )}
          </div>
        </div>

        {/* Plot Type Selector */}
        {showControls && (
          <Tabs value={currentPlotType} onValueChange={(value) => setCurrentPlotType(value as any)}>
            <TabsList className="grid w-full grid-cols-6">
              <TabsTrigger value="line" className="flex items-center gap-1">
                <LineChart className="h-3 w-3" />
                Line
              </TabsTrigger>
              <TabsTrigger value="bar" className="flex items-center gap-1">
                <BarChart3 className="h-3 w-3" />
                Bar
              </TabsTrigger>
              <TabsTrigger value="scatter" className="flex items-center gap-1">
                <Scatter className="h-3 w-3" />
                Scatter
              </TabsTrigger>
              <TabsTrigger value="heatmap" className="flex items-center gap-1">
                <Heatmap className="h-3 w-3" />
                Heatmap
              </TabsTrigger>
              <TabsTrigger value="pie" className="flex items-center gap-1">
                <PieChart className="h-3 w-3" />
                Pie
              </TabsTrigger>
              <TabsTrigger value="3d" className="flex items-center gap-1">
                3D
              </TabsTrigger>
            </TabsList>
          </Tabs>
        )}
      </CardHeader>

      <CardContent>
        {/* Settings Panel */}
        {showSettings && (
          <div className="mb-4 p-4 border rounded-lg bg-gray-50">
            <h4 className="font-medium mb-3">Plot Settings</h4>
            <div className="grid grid-cols-2 gap-4">
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="showGrid"
                  checked={plotSettings.showGrid}
                  onChange={(e) => setPlotSettings(prev => ({
                    ...prev,
                    showGrid: e.target.checked
                  }))}
                />
                <label htmlFor="showGrid" className="text-sm">Show Grid</label>
              </div>
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="showZeroLine"
                  checked={plotSettings.showZeroLine}
                  onChange={(e) => setPlotSettings(prev => ({
                    ...prev,
                    showZeroLine: e.target.checked
                  }))}
                />
                <label htmlFor="showZeroLine" className="text-sm">Show Zero Line</label>
              </div>
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="showBackground"
                  checked={plotSettings.showBackground}
                  onChange={(e) => setPlotSettings(prev => ({
                    ...prev,
                    showBackground: e.target.checked
                  }))}
                />
                <label htmlFor="showBackground" className="text-sm">Show Background</label>
              </div>
              <div>
                <label htmlFor="theme" className="text-sm block mb-1">Theme</label>
                <select
                  id="theme"
                  value={plotSettings.theme}
                  onChange={(e) => setPlotSettings(prev => ({
                    ...prev,
                    theme: e.target.value
                  }))}
                  className="w-full p-1 border rounded text-sm"
                >
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                </select>
              </div>
            </div>
          </div>
        )}

        {/* Plot */}
        <div className="border rounded-lg overflow-hidden">
          <Plot
            data={transformedData}
            layout={{
              ...plotLayout,
              width: isFullscreen ? window.innerWidth - 100 : width,
              height: isFullscreen ? window.innerHeight - 200 : height
            }}
            config={plotConfig}
            onClick={handlePlotClick}
            className="w-full"
          />
        </div>

        {/* Export Options */}
        {showControls && (
          <div className="mt-4 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Export:</span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => exportPlot('png')}
              >
                <Download className="h-3 w-3 mr-1" />
                PNG
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => exportPlot('svg')}
              >
                <Download className="h-3 w-3 mr-1" />
                SVG
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => exportPlot('pdf')}
              >
                <Download className="h-3 w-3 mr-1" />
                PDF
              </Button>
            </div>
            
            <div className="flex items-center gap-2">
              <Badge variant="outline" className="text-xs">
                {transformedData.length} series
              </Badge>
              <Badge variant="outline" className="text-xs">
                {currentPlotType}
              </Badge>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default ScientificPlots;



