"use client";

import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { 
  Target, 
  RotateCcw, 
  Save, 
  Load, 
  Info,
  AlertTriangle,
  CheckCircle,
  XCircle
} from 'lucide-react';

// Types
interface KECParameters {
  mean_curvature_um: number;
  gaussian_curvature_um2: number;
  curvature_anisotropy: number;
  structural_entropy: number;
  pore_entropy: number;
  connectivity_entropy: number;
  entropy_uniformity: number;
  structural_coherence: number;
  pore_coherence: number;
  spatial_coherence: number;
  coherence_consistency: number;
}

interface ParameterConstraint {
  min: number;
  max: number;
  step: number;
  unit: string;
  description: string;
}

interface ParameterEditorProps {
  parameters: KECParameters;
  onParametersChange: (parameters: KECParameters) => void;
  disabled?: boolean;
  showConstraints?: boolean;
  showValidation?: boolean;
}

// Parameter definitions with constraints and descriptions
const PARAMETER_DEFINITIONS: Record<keyof KECParameters, ParameterConstraint> = {
  mean_curvature_um: {
    min: 0.001,
    max: 0.1,
    step: 0.001,
    unit: 'μm⁻¹',
    description: 'Mean curvature of the scaffold surface'
  },
  gaussian_curvature_um2: {
    min: 0.0001,
    max: 0.01,
    step: 0.0001,
    unit: 'μm⁻²',
    description: 'Gaussian curvature indicating surface topology'
  },
  curvature_anisotropy: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Anisotropy of curvature distribution'
  },
  structural_entropy: {
    min: 1.0,
    max: 8.0,
    step: 0.1,
    unit: 'bits',
    description: 'Structural complexity and disorder'
  },
  pore_entropy: {
    min: 1.0,
    max: 8.0,
    step: 0.1,
    unit: 'bits',
    description: 'Pore size distribution complexity'
  },
  connectivity_entropy: {
    min: 1.0,
    max: 6.0,
    step: 0.1,
    unit: 'bits',
    description: 'Connectivity pattern complexity'
  },
  entropy_uniformity: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Uniformity of entropy distribution'
  },
  structural_coherence: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Structural consistency and order'
  },
  pore_coherence: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Pore structure consistency'
  },
  spatial_coherence: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Spatial distribution consistency'
  },
  coherence_consistency: {
    min: 0.0,
    max: 1.0,
    step: 0.01,
    unit: '',
    description: 'Overall coherence consistency'
  }
};

// Preset configurations
const PRESET_CONFIGURATIONS = {
  'high_porosity': {
    name: 'High Porosity',
    description: 'Optimized for high porosity scaffolds',
    parameters: {
      mean_curvature_um: 0.008,
      gaussian_curvature_um2: 0.0005,
      curvature_anisotropy: 0.3,
      structural_entropy: 5.5,
      pore_entropy: 5.0,
      connectivity_entropy: 4.0,
      entropy_uniformity: 0.8,
      structural_coherence: 0.7,
      pore_coherence: 0.65,
      spatial_coherence: 0.75,
      coherence_consistency: 0.7
    }
  },
  'high_strength': {
    name: 'High Strength',
    description: 'Optimized for mechanical strength',
    parameters: {
      mean_curvature_um: 0.015,
      gaussian_curvature_um2: 0.001,
      curvature_anisotropy: 0.2,
      structural_entropy: 3.5,
      pore_entropy: 3.0,
      connectivity_entropy: 2.5,
      entropy_uniformity: 0.9,
      structural_coherence: 0.9,
      pore_coherence: 0.85,
      spatial_coherence: 0.9,
      coherence_consistency: 0.88
    }
  },
  'balanced': {
    name: 'Balanced',
    description: 'Balanced porosity and strength',
    parameters: {
      mean_curvature_um: 0.01,
      gaussian_curvature_um2: 0.0008,
      curvature_anisotropy: 0.5,
      structural_entropy: 4.0,
      pore_entropy: 3.5,
      connectivity_entropy: 2.5,
      entropy_uniformity: 0.7,
      structural_coherence: 0.8,
      pore_coherence: 0.75,
      spatial_coherence: 0.85,
      coherence_consistency: 0.8
    }
  },
  'custom': {
    name: 'Custom',
    description: 'User-defined parameters',
    parameters: {} as KECParameters
  }
};

export function ParameterEditor({
  parameters,
  onParametersChange,
  disabled = false,
  showConstraints = true,
  showValidation = true
}: ParameterEditorProps) {
  const [selectedPreset, setSelectedPreset] = useState<string>('balanced');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [validationErrors, setValidationErrors] = useState<Record<string, string>>({});

  // Validate parameters
  const validateParameters = useCallback((params: KECParameters): Record<string, string> => {
    const errors: Record<string, string> = {};

    Object.entries(params).forEach(([key, value]) => {
      const definition = PARAMETER_DEFINITIONS[key as keyof KECParameters];
      if (value < definition.min || value > definition.max) {
        errors[key] = `Value must be between ${definition.min} and ${definition.max}`;
      }
    });

    // Cross-parameter validation
    if (params.structural_entropy < params.pore_entropy) {
      errors.structural_entropy = 'Structural entropy should be >= pore entropy';
    }

    if (params.structural_coherence < params.pore_coherence) {
      errors.structural_coherence = 'Structural coherence should be >= pore coherence';
    }

    return errors;
  }, []);

  // Update validation errors when parameters change
  React.useEffect(() => {
    if (showValidation) {
      const errors = validateParameters(parameters);
      setValidationErrors(errors);
    }
  }, [parameters, validateParameters, showValidation]);

  // Handle parameter change
  const handleParameterChange = useCallback((key: keyof KECParameters, value: number) => {
    const newParameters = { ...parameters, [key]: value };
    onParametersChange(newParameters);
  }, [parameters, onParametersChange]);

  // Handle preset selection
  const handlePresetSelect = useCallback((presetKey: string) => {
    setSelectedPreset(presetKey);
    
    if (presetKey !== 'custom' && PRESET_CONFIGURATIONS[presetKey as keyof typeof PRESET_CONFIGURATIONS]) {
      const preset = PRESET_CONFIGURATIONS[presetKey as keyof typeof PRESET_CONFIGURATIONS];
      onParametersChange(preset.parameters);
    }
  }, [onParametersChange]);

  // Reset to default values
  const handleReset = useCallback(() => {
    const defaultParams: KECParameters = {
      mean_curvature_um: 0.01,
      gaussian_curvature_um2: 0.001,
      curvature_anisotropy: 0.5,
      structural_entropy: 4.0,
      pore_entropy: 3.5,
      connectivity_entropy: 2.5,
      entropy_uniformity: 0.7,
      structural_coherence: 0.8,
      pore_coherence: 0.75,
      spatial_coherence: 0.85,
      coherence_consistency: 0.8
    };
    onParametersChange(defaultParams);
    setSelectedPreset('balanced');
  }, [onParametersChange]);

  // Save current configuration
  const handleSave = useCallback(() => {
    const config = {
      name: `Custom_${Date.now()}`,
      parameters,
      timestamp: new Date().toISOString()
    };
    
    const dataStr = JSON.stringify(config, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `kec_parameters_${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
  }, [parameters]);

  // Load configuration
  const handleLoad = useCallback(() => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
          try {
            const config = JSON.parse(e.target?.result as string);
            if (config.parameters) {
              onParametersChange(config.parameters);
              setSelectedPreset('custom');
            }
          } catch (err) {
            console.error('Error loading configuration:', err);
          }
        };
        reader.readAsText(file);
      }
    };
    input.click();
  }, [onParametersChange]);

  // Render parameter group
  const renderParameterGroup = (groupName: string, paramKeys: (keyof KECParameters)[]) => (
    <div key={groupName} className="space-y-4">
      <div className="flex items-center gap-2">
        <h4 className="text-sm font-medium">{groupName}</h4>
        <Separator className="flex-1" />
      </div>
      
      {paramKeys.map((key) => {
        const definition = PARAMETER_DEFINITIONS[key];
        const value = parameters[key];
        const hasError = validationErrors[key];
        
        return (
          <div key={key} className="space-y-2">
            <div className="flex items-center justify-between">
              <Label htmlFor={key} className="text-sm">
                {key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
              </Label>
              <div className="flex items-center gap-2">
                <span className="text-xs text-muted-foreground font-mono">
                  {value.toFixed(definition.step < 0.01 ? 4 : 2)} {definition.unit}
                </span>
                {hasError ? (
                  <XCircle className="h-4 w-4 text-destructive" />
                ) : (
                  <CheckCircle className="h-4 w-4 text-green-500" />
                )}
              </div>
            </div>
            
            <Slider
              id={key}
              value={[value]}
              onValueChange={([newValue]) => handleParameterChange(key, newValue)}
              min={definition.min}
              max={definition.max}
              step={definition.step}
              disabled={disabled}
              className="w-full"
            />
            
            {showConstraints && (
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>{definition.min} {definition.unit}</span>
                <span>{definition.max} {definition.unit}</span>
              </div>
            )}
            
            {hasError && (
              <div className="flex items-center gap-1 text-xs text-destructive">
                <AlertTriangle className="h-3 w-3" />
                <span>{hasError}</span>
              </div>
            )}
            
            {showConstraints && (
              <p className="text-xs text-muted-foreground">
                {definition.description}
              </p>
            )}
          </div>
        );
      })}
    </div>
  );

  // Render preset selector
  const renderPresetSelector = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Target className="h-5 w-5" />
          Preset Configurations
        </CardTitle>
        <CardDescription>
          Choose from predefined parameter sets or create custom configurations
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-2">
          {Object.entries(PRESET_CONFIGURATIONS).map(([key, preset]) => (
            <Button
              key={key}
              variant={selectedPreset === key ? "default" : "outline"}
              size="sm"
              onClick={() => handlePresetSelect(key)}
              disabled={disabled}
              className="h-auto p-3 flex flex-col items-start"
            >
              <span className="font-medium">{preset.name}</span>
              <span className="text-xs text-muted-foreground text-left">
                {preset.description}
              </span>
            </Button>
          ))}
        </div>
        
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleReset}
            disabled={disabled}
            className="flex-1"
          >
            <RotateCcw className="h-4 w-4 mr-2" />
            Reset
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleSave}
            disabled={disabled}
          >
            <Save className="h-4 w-4 mr-2" />
            Save
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleLoad}
            disabled={disabled}
          >
            <Load className="h-4 w-4 mr-2" />
            Load
          </Button>
        </div>
      </CardContent>
    </Card>
  );

  // Render validation summary
  const renderValidationSummary = () => {
    if (!showValidation) return null;

    const errorCount = Object.keys(validationErrors).length;
    const isValid = errorCount === 0;

    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {isValid ? (
              <CheckCircle className="h-5 w-5 text-green-500" />
            ) : (
              <AlertTriangle className="h-5 w-5 text-destructive" />
            )}
            Validation Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-sm">Parameter Validation</span>
              <Badge variant={isValid ? "default" : "destructive"}>
                {isValid ? "Valid" : `${errorCount} errors`}
              </Badge>
            </div>
            
            {!isValid && (
              <div className="space-y-1">
                {Object.entries(validationErrors).map(([key, error]) => (
                  <div key={key} className="text-xs text-destructive">
                    • {key.replace(/_/g, ' ')}: {error}
                  </div>
                ))}
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    );
  };

  return (
    <div className="space-y-4">
      {renderPresetSelector()}
      
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span>KEC Parameters</span>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowAdvanced(!showAdvanced)}
            >
              <Info className="h-4 w-4 mr-2" />
              {showAdvanced ? "Hide" : "Show"} Details
            </Button>
          </CardTitle>
          <CardDescription>
            Adjust KEC parameters to optimize scaffold properties
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Curvature Parameters */}
          {renderParameterGroup("Curvature", [
            'mean_curvature_um',
            'gaussian_curvature_um2',
            'curvature_anisotropy'
          ])}
          
          {/* Entropy Parameters */}
          {renderParameterGroup("Entropy", [
            'structural_entropy',
            'pore_entropy',
            'connectivity_entropy',
            'entropy_uniformity'
          ])}
          
          {/* Coherence Parameters */}
          {renderParameterGroup("Coherence", [
            'structural_coherence',
            'pore_coherence',
            'spatial_coherence',
            'coherence_consistency'
          ])}
        </CardContent>
      </Card>
      
      {renderValidationSummary()}
    </div>
  );
}
