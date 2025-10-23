'use client';

import { useState, useCallback } from 'react';

export interface KECParameters {
  // Curvatura
  mean_curvature_um: number;
  gaussian_curvature_um2: number;
  curvature_anisotropy: number;
  
  // Entropia
  structural_entropy: number;
  pore_entropy: number;
  connectivity_entropy: number;
  entropy_uniformity: number;
  
  // Coerência
  structural_coherence: number;
  pore_coherence: number;
  spatial_coherence: number;
  coherence_consistency: number;
}

export interface ValidationResult {
  success: boolean;
  message: string;
  data?: any;
  error?: string;
  timestamp?: string;
}

export interface SystemStatus {
  status: string;
  service: string;
  version: string;
  modules: Record<string, string>;
}

export function useKECValidation() {
  const [isLoading, setIsLoading] = useState(false);
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [results, setResults] = useState<Record<string, ValidationResult>>({});
  const [error, setError] = useState<string | null>(null);

  const getDefaultKECParameters = useCallback((): KECParameters => {
    return {
      mean_curvature_um: 0.012,
      gaussian_curvature_um2: 0.0008,
      curvature_anisotropy: 0.25,
      structural_entropy: 4.2,
      pore_entropy: 3.8,
      connectivity_entropy: 2.9,
      entropy_uniformity: 0.75,
      structural_coherence: 0.82,
      pore_coherence: 0.78,
      spatial_coherence: 0.85,
      coherence_consistency: 0.80
    };
  }, []);

  const checkSystemStatus = useCallback(async () => {
    try {
      setError(null);
      const response = await fetch('/api/v1/kec-validation/health');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      setSystemStatus(data);
      return data;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
      console.error('Error checking system status:', err);
      throw err;
    }
  }, []);

  const runValidation = useCallback(async (
    type: 'microct' | 'scaffolds' | 'cfd' | 'pbpk',
    data: any
  ): Promise<ValidationResult> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/v1/kec-validation/${type}/validate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      
      const result = await response.json();
      
      const validationResult: ValidationResult = {
        success: response.ok,
        message: result.message || 'Validation completed',
        data: result.data,
        error: result.error || (response.ok ? undefined : 'Validation failed'),
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, [type]: validationResult }));
      return validationResult;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      const validationResult: ValidationResult = {
        success: false,
        message: 'Validation failed',
        error: errorMessage,
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, [type]: validationResult }));
      setError(errorMessage);
      return validationResult;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const runStatisticalAnalysis = useCallback(async (data: any): Promise<ValidationResult> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/kec-validation/statistical/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      
      const result = await response.json();
      
      const validationResult: ValidationResult = {
        success: response.ok,
        message: result.message || 'Statistical analysis completed',
        data: result.data,
        error: result.error || (response.ok ? undefined : 'Analysis failed'),
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, statistical: validationResult }));
      return validationResult;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      const validationResult: ValidationResult = {
        success: false,
        message: 'Statistical analysis failed',
        error: errorMessage,
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, statistical: validationResult }));
      setError(errorMessage);
      return validationResult;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const runSensitivityAnalysis = useCallback(async (data: any): Promise<ValidationResult> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/kec-validation/sensitivity/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      
      const result = await response.json();
      
      const validationResult: ValidationResult = {
        success: response.ok,
        message: result.message || 'Sensitivity analysis completed',
        data: result.data,
        error: result.error || (response.ok ? undefined : 'Analysis failed'),
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, sensitivity: validationResult }));
      return validationResult;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      const validationResult: ValidationResult = {
        success: false,
        message: 'Sensitivity analysis failed',
        error: errorMessage,
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, sensitivity: validationResult }));
      setError(errorMessage);
      return validationResult;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const runBenchmarkValidation = useCallback(async (data: any): Promise<ValidationResult> => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/kec-validation/benchmarks/validate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      
      const result = await response.json();
      
      const validationResult: ValidationResult = {
        success: response.ok,
        message: result.message || 'Benchmark validation completed',
        data: result.data,
        error: result.error || (response.ok ? undefined : 'Validation failed'),
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, benchmarks: validationResult }));
      return validationResult;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      const validationResult: ValidationResult = {
        success: false,
        message: 'Benchmark validation failed',
        error: errorMessage,
        timestamp: new Date().toISOString()
      };
      
      setResults(prev => ({ ...prev, benchmarks: validationResult }));
      setError(errorMessage);
      return validationResult;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const getReferenceDatasets = useCallback(async (): Promise<any> => {
    try {
      setError(null);
      const response = await fetch('/api/v1/kec-validation/datasets/reference');
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      return data;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
      console.error('Error getting reference datasets:', err);
      throw err;
    }
  }, []);

  const clearResults = useCallback(() => {
    setResults({});
    setError(null);
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    // State
    isLoading,
    systemStatus,
    results,
    error,
    
    // Actions
    checkSystemStatus,
    runValidation,
    runStatisticalAnalysis,
    runSensitivityAnalysis,
    runBenchmarkValidation,
    getReferenceDatasets,
    clearResults,
    clearError,
    
    // Utilities
    getDefaultKECParameters
  };
}
