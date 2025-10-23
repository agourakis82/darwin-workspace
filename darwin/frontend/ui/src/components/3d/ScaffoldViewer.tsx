"use client";

import React, { useRef, useEffect, useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Badge } from '@/components/ui/badge';
import { 
  RotateCcw, 
  ZoomIn, 
  ZoomOut, 
  Eye, 
  EyeOff, 
  Download,
  Play,
  Pause,
  Square,
  Camera,
  Maximize2,
  Minimize2
} from 'lucide-react';

// Types
interface Mesh3D {
  vertices: number[][];
  faces: number[][];
  normals?: number[][];
  metadata?: Record<string, any>;
}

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

interface OptimizationState {
  isRunning: boolean;
  isPaused: boolean;
  currentIteration: number;
  maxIterations: number;
  progress: number;
  convergenceHistory: Array<{
    iteration: number;
    kec_metrics: KECParameters;
    convergence_score: number;
    timestamp: string;
  }>;
  paretoFront: Array<{
    parameters: KECParameters;
    objectives: Record<string, number>;
    rank: number;
  }>;
}

interface ScaffoldViewerProps {
  mesh: Mesh3D;
  showComparison?: boolean;
  comparisonMesh?: Mesh3D;
  kecParameters?: KECParameters;
  optimizationState?: OptimizationState;
  onMeshUpdate?: (mesh: Mesh3D) => void;
  onExport?: (format: string) => void;
}

export function ScaffoldViewer({
  mesh,
  showComparison = false,
  comparisonMesh,
  kecParameters,
  optimizationState,
  onMeshUpdate,
  onExport
}: ScaffoldViewerProps) {
  // Refs
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const animationRef = useRef<number | null>(null);
  const sceneRef = useRef<any>(null);
  const rendererRef = useRef<any>(null);
  const cameraRef = useRef<any>(null);
  const controlsRef = useRef<any>(null);

  // State
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [viewMode, setViewMode] = useState<'solid' | 'wireframe' | 'points'>('solid');
  const [colorMode, setColorMode] = useState<'uniform' | 'kec_heatmap' | 'curvature' | 'entropy' | 'coherence'>('uniform');
  const [showNormals, setShowNormals] = useState(false);
  const [showCrossSection, setShowCrossSection] = useState(false);
  const [crossSectionPlane, setCrossSectionPlane] = useState<'xy' | 'xz' | 'yz'>('xy');
  const [crossSectionPosition, setCrossSectionPosition] = useState(0.5);
  const [animationSpeed, setAnimationSpeed] = useState(1.0);
  const [isAnimating, setIsAnimating] = useState(false);
  const [zoom, setZoom] = useState(1.0);
  const [rotation, setRotation] = useState({ x: 0, y: 0, z: 0 });

  // Initialize Three.js scene
  useEffect(() => {
    if (!canvasRef.current) return;

    // Dynamic import of Three.js
    import('three').then((THREE) => {
      // Scene setup
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x1a1a1a);
      
      // Camera setup
      const camera = new THREE.PerspectiveCamera(
        75,
        canvasRef.current!.clientWidth / canvasRef.current!.clientHeight,
        0.1,
        1000
      );
      camera.position.set(5, 5, 5);
      camera.lookAt(0, 0, 0);
      
      // Renderer setup
      const renderer = new THREE.WebGLRenderer({ 
        canvas: canvasRef.current,
        antialias: true,
        alpha: true
      });
      renderer.setSize(canvasRef.current!.clientWidth, canvasRef.current!.clientHeight);
      renderer.setPixelRatio(window.devicePixelRatio);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      
      // Lighting
      const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
      scene.add(ambientLight);
      
      const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
      directionalLight.position.set(10, 10, 5);
      directionalLight.castShadow = true;
      scene.add(directionalLight);
      
      // Store references
      sceneRef.current = scene;
      rendererRef.current = renderer;
      cameraRef.current = camera;
      
      // Load mesh
      loadMesh(mesh, scene, renderer);
      
      // Start render loop
      startRenderLoop(renderer, scene, camera);
    });

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, []);

  // Update mesh when prop changes
  useEffect(() => {
    if (sceneRef.current && rendererRef.current) {
      loadMesh(mesh, sceneRef.current, rendererRef.current);
    }
  }, [mesh]);

  // Handle window resize
  useEffect(() => {
    const handleResize = () => {
      if (canvasRef.current && cameraRef.current && rendererRef.current) {
        const width = canvasRef.current.clientWidth;
        const height = canvasRef.current.clientHeight;
        
        cameraRef.current.aspect = width / height;
        cameraRef.current.updateProjectionMatrix();
        rendererRef.current.setSize(width, height);
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Load mesh into scene
  const loadMesh = useCallback((meshData: Mesh3D, scene: any, renderer: any) => {
    // Clear existing mesh
    const existingMesh = scene.getObjectByName('scaffold');
    if (existingMesh) {
      scene.remove(existingMesh);
    }

    if (!meshData.vertices || !meshData.faces) return;

    // Create geometry
    const geometry = new (window as any).THREE.BufferGeometry();
    
    // Convert vertices
    const vertices = new Float32Array(meshData.vertices.flat());
    geometry.setAttribute('position', new (window as any).THREE.BufferAttribute(vertices, 3));
    
    // Convert faces
    const indices = new Uint32Array(meshData.faces.flat());
    geometry.setIndex(new (window as any).THREE.BufferAttribute(indices, 1));
    
    // Compute normals if not provided
    if (!meshData.normals) {
      geometry.computeVertexNormals();
    }
    
    // Create material based on color mode
    const material = createMaterial(colorMode, kecParameters);
    
    // Create mesh
    const mesh = new (window as any).THREE.Mesh(geometry, material);
    mesh.name = 'scaffold';
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    
    // Add to scene
    scene.add(mesh);
    
    // Update view mode
    updateViewMode(mesh, viewMode);
    
    // Update cross-section if enabled
    if (showCrossSection) {
      updateCrossSection(mesh, crossSectionPlane, crossSectionPosition);
    }
  }, [colorMode, kecParameters, viewMode, showCrossSection, crossSectionPlane, crossSectionPosition]);

  // Create material based on color mode
  const createMaterial = useCallback((mode: string, kecParams?: KECParameters) => {
    const THREE = (window as any).THREE;
    
    switch (mode) {
      case 'uniform':
        return new THREE.MeshLambertMaterial({ 
          color: 0x4f46e5,
          transparent: true,
          opacity: 0.8
        });
      
      case 'kec_heatmap':
        return new THREE.MeshLambertMaterial({
          color: 0xff6b6b,
          transparent: true,
          opacity: 0.8
        });
      
      case 'curvature':
        return new THREE.MeshLambertMaterial({
          color: 0x06b6d4,
          transparent: true,
          opacity: 0.8
        });
      
      case 'entropy':
        return new THREE.MeshLambertMaterial({
          color: 0x10b981,
          transparent: true,
          opacity: 0.8
        });
      
      case 'coherence':
        return new THREE.MeshLambertMaterial({
          color: 0xf59e0b,
          transparent: true,
          opacity: 0.8
        });
      
      default:
        return new THREE.MeshLambertMaterial({ 
          color: 0x4f46e5,
          transparent: true,
          opacity: 0.8
        });
    }
  }, []);

  // Update view mode
  const updateViewMode = useCallback((mesh: any, mode: string) => {
    if (!mesh) return;
    
    const THREE = (window as any).THREE;
    
    switch (mode) {
      case 'solid':
        mesh.material.wireframe = false;
        mesh.material.transparent = true;
        mesh.material.opacity = 0.8;
        break;
      
      case 'wireframe':
        mesh.material.wireframe = true;
        mesh.material.transparent = true;
        mesh.material.opacity = 0.6;
        break;
      
      case 'points':
        mesh.material.wireframe = false;
        mesh.material.transparent = true;
        mesh.material.opacity = 0.4;
        break;
    }
  }, []);

  // Update cross-section
  const updateCrossSection = useCallback((mesh: any, plane: string, position: number) => {
    if (!mesh) return;
    
    // This would require implementing cross-section clipping
    // For now, just adjust opacity based on position
    mesh.material.opacity = 0.3 + (position * 0.7);
  }, []);

  // Start render loop
  const startRenderLoop = useCallback((renderer: any, scene: any, camera: any) => {
    const animate = () => {
      animationRef.current = requestAnimationFrame(animate);
      
      // Update rotation if animating
      if (isAnimating) {
        const mesh = scene.getObjectByName('scaffold');
        if (mesh) {
          mesh.rotation.y += 0.01 * animationSpeed;
        }
      }
      
      // Render scene
      renderer.render(scene, camera);
    };
    
    animate();
  }, [isAnimating, animationSpeed]);

  // Control handlers
  const handleResetView = () => {
    if (cameraRef.current) {
      cameraRef.current.position.set(5, 5, 5);
      cameraRef.current.lookAt(0, 0, 0);
    }
    setRotation({ x: 0, y: 0, z: 0 });
    setZoom(1.0);
  };

  const handleZoomIn = () => {
    if (cameraRef.current) {
      cameraRef.current.position.multiplyScalar(0.9);
    }
    setZoom(prev => prev * 0.9);
  };

  const handleZoomOut = () => {
    if (cameraRef.current) {
      cameraRef.current.position.multiplyScalar(1.1);
    }
    setZoom(prev => prev * 1.1);
  };

  const handleToggleAnimation = () => {
    setIsAnimating(prev => !prev);
  };

  const handleToggleFullscreen = () => {
    if (!document.fullscreenElement) {
      containerRef.current?.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  const handleExport = (format: string) => {
    if (rendererRef.current && sceneRef.current && cameraRef.current) {
      // Render to canvas
      rendererRef.current.render(sceneRef.current, cameraRef.current);
      
      // Get canvas data
      const canvas = canvasRef.current;
      if (canvas) {
        const link = document.createElement('a');
        link.download = `scaffold_${Date.now()}.${format}`;
        
        if (format === 'png') {
          link.href = canvas.toDataURL('image/png');
        } else if (format === 'jpg') {
          link.href = canvas.toDataURL('image/jpeg');
        }
        
        link.click();
      }
    }
    
    onExport?.(format);
  };

  // Render controls
  const renderControls = () => (
    <div className="absolute top-4 left-4 flex flex-col gap-2">
      <div className="flex gap-1">
        <Button size="sm" variant="outline" onClick={handleResetView}>
          <RotateCcw className="h-4 w-4" />
        </Button>
        <Button size="sm" variant="outline" onClick={handleZoomIn}>
          <ZoomIn className="h-4 w-4" />
        </Button>
        <Button size="sm" variant="outline" onClick={handleZoomOut}>
          <ZoomOut className="h-4 w-4" />
        </Button>
      </div>
      
      <div className="flex gap-1">
        <Button 
          size="sm" 
          variant={isAnimating ? "default" : "outline"} 
          onClick={handleToggleAnimation}
        >
          {isAnimating ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
        </Button>
        <Button size="sm" variant="outline" onClick={handleToggleFullscreen}>
          {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
        </Button>
      </div>
    </div>
  );

  // Render view mode selector
  const renderViewModeSelector = () => (
    <div className="absolute top-4 right-4">
      <div className="flex gap-1 bg-background/80 backdrop-blur-sm rounded-lg p-1">
        {(['solid', 'wireframe', 'points'] as const).map((mode) => (
          <Button
            key={mode}
            size="sm"
            variant={viewMode === mode ? "default" : "ghost"}
            onClick={() => setViewMode(mode)}
          >
            {mode}
          </Button>
        ))}
      </div>
    </div>
  );

  // Render color mode selector
  const renderColorModeSelector = () => (
    <div className="absolute bottom-4 left-4">
      <div className="flex gap-1 bg-background/80 backdrop-blur-sm rounded-lg p-1">
        {(['uniform', 'kec_heatmap', 'curvature', 'entropy', 'coherence'] as const).map((mode) => (
          <Button
            key={mode}
            size="sm"
            variant={colorMode === mode ? "default" : "ghost"}
            onClick={() => setColorMode(mode)}
          >
            {mode.replace('_', ' ')}
          </Button>
        ))}
      </div>
    </div>
  );

  // Render cross-section controls
  const renderCrossSectionControls = () => (
    <div className="absolute bottom-4 right-4 w-64">
      <Card className="bg-background/80 backdrop-blur-sm">
        <CardContent className="p-4">
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Cross Section</span>
              <Button
                size="sm"
                variant={showCrossSection ? "default" : "outline"}
                onClick={() => setShowCrossSection(!showCrossSection)}
              >
                {showCrossSection ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
              </Button>
            </div>
            
            {showCrossSection && (
              <>
                <div className="space-y-2">
                  <span className="text-xs text-muted-foreground">Plane</span>
                  <div className="flex gap-1">
                    {(['xy', 'xz', 'yz'] as const).map((plane) => (
                      <Button
                        key={plane}
                        size="sm"
                        variant={crossSectionPlane === plane ? "default" : "outline"}
                        onClick={() => setCrossSectionPlane(plane)}
                      >
                        {plane.toUpperCase()}
                      </Button>
                    ))}
                  </div>
                </div>
                
                <div className="space-y-2">
                  <span className="text-xs text-muted-foreground">Position</span>
                  <Slider
                    value={[crossSectionPosition]}
                    onValueChange={([value]) => setCrossSectionPosition(value)}
                    min={0}
                    max={1}
                    step={0.01}
                    className="w-full"
                  />
                </div>
              </>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );

  // Render export controls
  const renderExportControls = () => (
    <div className="absolute top-4 left-1/2 transform -translate-x-1/2">
      <div className="flex gap-1 bg-background/80 backdrop-blur-sm rounded-lg p-1">
        <Button size="sm" variant="outline" onClick={() => handleExport('png')}>
          <Camera className="h-4 w-4 mr-1" />
          PNG
        </Button>
        <Button size="sm" variant="outline" onClick={() => handleExport('jpg')}>
          <Camera className="h-4 w-4 mr-1" />
          JPG
        </Button>
      </div>
    </div>
  );

  // Render KEC metrics overlay
  const renderKECMetricsOverlay = () => {
    if (!kecParameters) return null;

    return (
      <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2">
        <Card className="bg-background/80 backdrop-blur-sm">
          <CardContent className="p-3">
            <div className="flex gap-4 text-xs">
              <div className="text-center">
                <div className="font-medium">Curvature</div>
                <div className="text-muted-foreground">
                  {kecParameters.mean_curvature_um.toFixed(4)}
                </div>
              </div>
              <div className="text-center">
                <div className="font-medium">Entropy</div>
                <div className="text-muted-foreground">
                  {kecParameters.structural_entropy.toFixed(2)}
                </div>
              </div>
              <div className="text-center">
                <div className="font-medium">Coherence</div>
                <div className="text-muted-foreground">
                  {kecParameters.structural_coherence.toFixed(3)}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  };

  return (
    <div ref={containerRef} className="relative w-full h-full bg-muted rounded-lg overflow-hidden">
      <canvas
        ref={canvasRef}
        className="w-full h-full"
        style={{ display: 'block' }}
      />
      
      {renderControls()}
      {renderViewModeSelector()}
      {renderColorModeSelector()}
      {renderCrossSectionControls()}
      {renderExportControls()}
      {renderKECMetricsOverlay()}
      
      {/* Loading overlay */}
      {!mesh && (
        <div className="absolute inset-0 flex items-center justify-center bg-background/50">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary mx-auto mb-2"></div>
            <p className="text-sm text-muted-foreground">Loading scaffold...</p>
          </div>
        </div>
      )}
    </div>
  );
}
