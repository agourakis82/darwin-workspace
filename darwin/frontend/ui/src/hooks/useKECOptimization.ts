"use client";

import { useState, useCallback, useRef } from 'react';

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

interface Mesh3D {
  vertices: number[][];
  faces: number[][];
  normals?: number[][];
  metadata?: Record<string, any>;
}

interface OptimizationConfig {
  algorithm: string;
  populationSize: number;
  convergenceTolerance: number;
  enableVisualization: boolean;
}

interface OptimizationRequest {
  initialGeometry?: Mesh3D;
  targetKEC: KECParameters;
  config: OptimizationConfig;
}

interface OptimizationResult {
  success: boolean;
  jobId: string;
  finalGeometry?: Mesh3D;
  finalKEC?: KECParameters;
  optimizationHistory: Array<{
    iteration: number;
    geometry: any;
    kec_parameters: KECParameters;
    convergence_metrics: Record<string, number>;
    timestamp: string;
  }>;
  convergenceMetrics: Record<string, number>;
  executionTime: number;
  iterationsCompleted: number;
  message: string;
}

export function useKECOptimization() {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [optimizationResult, setOptimizationResult] = useState<OptimizationResult | null>(null);
  const [activeJobs, setActiveJobs] = useState<Set<string>>(new Set());
  
  const abortControllerRef = useRef<AbortController | null>(null);

  // Start optimization
  const startOptimization = useCallback(async (request: OptimizationRequest): Promise<string> => {
    try {
      setIsLoading(true);
      setError(null);
      
      // Create abort controller for this request
      abortControllerRef.current = new AbortController();
      
      const response = await fetch('/api/v1/optimization/pipeline/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to start optimization');
      }

      const result = await response.json();
      const jobId = result.job_id;
      
      // Add to active jobs
      setActiveJobs(prev => new Set(prev).add(jobId));
      
      return jobId;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred';
      setError(errorMessage);
      throw err;
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Pause optimization
  const pauseOptimization = useCallback(async (jobId: string): Promise<void> => {
    try {
      const response = await fetch(`/api/v1/optimization/pipeline/${jobId}/pause`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to pause optimization');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to pause optimization';
      setError(errorMessage);
      throw err;
    }
  }, []);

  // Resume optimization
  const resumeOptimization = useCallback(async (jobId: string): Promise<void> => {
    try {
      const response = await fetch(`/api/v1/optimization/pipeline/${jobId}/resume`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to resume optimization');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to resume optimization';
      setError(errorMessage);
      throw err;
    }
  }, []);

  // Stop optimization
  const stopOptimization = useCallback(async (jobId: string): Promise<void> => {
    try {
      const response = await fetch(`/api/v1/optimization/pipeline/${jobId}/stop`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to stop optimization');
      }

      // Remove from active jobs
      setActiveJobs(prev => {
        const newSet = new Set(prev);
        newSet.delete(jobId);
        return newSet;
      });
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to stop optimization';
      setError(errorMessage);
      throw err;
    }
  }, []);

  // Get optimization status
  const getOptimizationStatus = useCallback(async (jobId: string): Promise<any> => {
    try {
      const response = await fetch(`/api/v1/optimization/pipeline/${jobId}/status`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get optimization status');
      }

      return await response.json();
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to get optimization status';
      setError(errorMessage);
      throw err;
    }
  }, []);

  // Get optimization result
  const getOptimizationResult = useCallback(async (jobId: string): Promise<OptimizationResult> => {
    try {
      const response = await fetch(`/api/v1/optimization/pipeline/${jobId}/result`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get optimization result');
      }

      const result = await response.json();
      setOptimizationResult(result);
      
      // Remove from active jobs
      setActiveJobs(prev => {
        const newSet = new Set(prev);
        newSet.delete(jobId);
        return newSet;
      });
      
      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to get optimization result';
      setError(errorMessage);
      throw err;
    }
  }, []);

  // Cancel all active optimizations
  const cancelAllOptimizations = useCallback(async (): Promise<void> => {
    try {
      const promises = Array.from(activeJobs).map(jobId => stopOptimization(jobId));
      await Promise.all(promises);
      
      // Clear active jobs
      setActiveJobs(new Set());
      
      // Abort any pending requests
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
        abortControllerRef.current = null;
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to cancel optimizations';
      setError(errorMessage);
      throw err;
    }
  }, [activeJobs, stopOptimization]);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Clear result
  const clearResult = useCallback(() => {
    setOptimizationResult(null);
  }, []);

  return {
    // State
    isLoading,
    error,
    optimizationResult,
    activeJobs: Array.from(activeJobs),
    
    // Actions
    startOptimization,
    pauseOptimization,
    resumeOptimization,
    stopOptimization,
    getOptimizationStatus,
    getOptimizationResult,
    cancelAllOptimizations,
    clearError,
    clearResult
  };
}
