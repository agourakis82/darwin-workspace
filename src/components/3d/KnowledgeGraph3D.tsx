"use client"

import React, { useRef, useMemo, useState, useEffect } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, Text, Html, PerspectiveCamera, Effects } from '@react-three/drei'
import { UnrealBloomPass } from 'three-stdlib'
import * as THREE from 'three'
import { motion, AnimatePresence } from 'framer-motion'
import { Search, Maximize2, Minimize2, RefreshCw, Zap, Database, Brain, Sparkles } from 'lucide-react'

/**
 * DARWIN Knowledge Graph 3D
 *
 * Ultra-modern 3D force-directed graph visualization with:
 * - Physics-based layout simulation
 * - Interactive nodes with hover/click
 * - Beautiful oklch colors from Darwin design system
 * - Glass morphism UI overlays
 * - Bloom post-processing effects
 * - Real-time search and filtering
 * - Smooth animations with springs
 */

export interface GraphNode {
  id: string
  label: string
  type: 'concept' | 'paper' | 'author' | 'dataset' | 'experiment'
  value?: number
  metadata?: Record<string, any>
}

export interface GraphEdge {
  source: string
  target: string
  value?: number
  type?: 'citation' | 'collaboration' | 'derivation' | 'similarity'
}

export interface KnowledgeGraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
}

interface NodePosition {
  id: string
  x: number
  y: number
  z: number
  vx: number
  vy: number
  vz: number
}

// Physics constants for force-directed layout
const SPRING_STRENGTH = 0.001
const REPULSION_STRENGTH = 800
const DAMPING = 0.85
const CENTER_GRAVITY = 0.01

// Color scheme using Darwin oklch colors
const NODE_COLORS = {
  concept: '#A855F7',    // Purple (darwin-primary)
  paper: '#3B82F6',      // Blue (darwin-secondary)
  author: '#10B981',     // Green (darwin-success)
  dataset: '#F59E0B',    // Orange (darwin-warning)
  experiment: '#8B5CF6'  // Violet (darwin-accent)
}

const EDGE_COLORS = {
  citation: '#A855F7',
  collaboration: '#10B981',
  derivation: '#3B82F6',
  similarity: '#8B5CF6'
}

// Animated 3D Node component
function Node3D({
  node,
  position,
  isHovered,
  isSelected,
  onHover,
  onClick
}: {
  node: GraphNode
  position: [number, number, number]
  isHovered: boolean
  isSelected: boolean
  onHover: (id: string | null) => void
  onClick: (node: GraphNode) => void
}) {
  const meshRef = useRef<THREE.Mesh>(null)
  const [hovered, setHovered] = useState(false)

  useFrame(() => {
    if (meshRef.current) {
      // Smooth scale animation on hover
      const targetScale = isHovered || isSelected ? 1.8 : 1.0
      meshRef.current.scale.lerp(
        new THREE.Vector3(targetScale, targetScale, targetScale),
        0.1
      )

      // Gentle floating animation
      meshRef.current.rotation.y += 0.01
    }
  })

  const nodeColor = NODE_COLORS[node.type] || '#A855F7'
  const size = (node.value || 1) * 0.5

  return (
    <group position={position}>
      {/* Main sphere */}
      <mesh
        ref={meshRef}
        onPointerOver={(e) => {
          e.stopPropagation()
          setHovered(true)
          onHover(node.id)
        }}
        onPointerOut={(e) => {
          e.stopPropagation()
          setHovered(false)
          onHover(null)
        }}
        onClick={(e) => {
          e.stopPropagation()
          onClick(node)
        }}
      >
        <sphereGeometry args={[size, 32, 32]} />
        <meshStandardMaterial
          color={nodeColor}
          emissive={nodeColor}
          emissiveIntensity={isHovered || isSelected ? 0.8 : 0.3}
          roughness={0.3}
          metalness={0.7}
          transparent
          opacity={0.9}
        />
      </mesh>

      {/* Glow ring on hover */}
      {(isHovered || isSelected) && (
        <mesh>
          <ringGeometry args={[size * 1.2, size * 1.5, 32]} />
          <meshBasicMaterial
            color={nodeColor}
            transparent
            opacity={0.3}
            side={THREE.DoubleSide}
          />
        </mesh>
      )}

      {/* Label */}
      {(isHovered || isSelected) && (
        <Html distanceFactor={15} position={[0, size + 1, 0]}>
          <div className="glass px-3 py-2 rounded-lg whitespace-nowrap pointer-events-none">
            <div className="font-semibold text-sm">{node.label}</div>
            <div className="text-xs text-darwin-text-muted capitalize">{node.type}</div>
          </div>
        </Html>
      )}
    </group>
  )
}

// Edge component with animated lines
function Edge3D({
  start,
  end,
  type,
  isHighlighted
}: {
  start: [number, number, number]
  end: [number, number, number]
  type?: string
  isHighlighted: boolean
}) {
  const lineRef = useRef<THREE.Line>(null)

  const points = useMemo(() => [
    new THREE.Vector3(...start),
    new THREE.Vector3(...end)
  ], [start, end])

  const geometry = useMemo(() => {
    const geom = new THREE.BufferGeometry().setFromPoints(points)
    return geom
  }, [points])

  const color = EDGE_COLORS[type as keyof typeof EDGE_COLORS] || '#6B7280'
  const opacity = isHighlighted ? 0.8 : 0.2

  return (
    <line ref={lineRef}>
      <bufferGeometry attach="geometry" {...geometry} />
      <lineBasicMaterial
        attach="material"
        color={color}
        transparent
        opacity={opacity}
        linewidth={isHighlighted ? 3 : 1}
      />
    </line>
  )
}

// Main Graph Scene component
function GraphScene({
  data,
  hoveredNode,
  selectedNode,
  onNodeHover,
  onNodeClick
}: {
  data: KnowledgeGraphData
  hoveredNode: string | null
  selectedNode: GraphNode | null
  onNodeHover: (id: string | null) => void
  onNodeClick: (node: GraphNode) => void
}) {
  const [positions, setPositions] = useState<Map<string, NodePosition>>(new Map())

  // Initialize positions randomly
  useEffect(() => {
    const newPositions = new Map<string, NodePosition>()
    data.nodes.forEach(node => {
      newPositions.set(node.id, {
        id: node.id,
        x: (Math.random() - 0.5) * 50,
        y: (Math.random() - 0.5) * 50,
        z: (Math.random() - 0.5) * 50,
        vx: 0,
        vy: 0,
        vz: 0
      })
    })
    setPositions(newPositions)
  }, [data])

  // Physics simulation
  useFrame(() => {
    if (positions.size === 0) return

    const newPositions = new Map(positions)

    // Apply forces
    newPositions.forEach((pos, id) => {
      let fx = 0, fy = 0, fz = 0

      // Repulsion between all nodes
      newPositions.forEach((other, otherId) => {
        if (id === otherId) return
        const dx = pos.x - other.x
        const dy = pos.y - other.y
        const dz = pos.z - other.z
        const distSq = dx * dx + dy * dy + dz * dz + 0.1
        const dist = Math.sqrt(distSq)
        const force = REPULSION_STRENGTH / distSq
        fx += (dx / dist) * force
        fy += (dy / dist) * force
        fz += (dz / dist) * force
      })

      // Spring force for connected nodes
      data.edges.forEach(edge => {
        if (edge.source === id || edge.target === id) {
          const otherId = edge.source === id ? edge.target : edge.source
          const other = newPositions.get(otherId)
          if (!other) return

          const dx = other.x - pos.x
          const dy = other.y - pos.y
          const dz = other.z - pos.z
          const dist = Math.sqrt(dx * dx + dy * dy + dz * dz + 0.1)
          const force = dist * SPRING_STRENGTH
          fx += (dx / dist) * force
          fy += (dy / dist) * force
          fz += (dz / dist) * force
        }
      })

      // Center gravity
      fx += -pos.x * CENTER_GRAVITY
      fy += -pos.y * CENTER_GRAVITY
      fz += -pos.z * CENTER_GRAVITY

      // Update velocity and position
      pos.vx = (pos.vx + fx) * DAMPING
      pos.vy = (pos.vy + fy) * DAMPING
      pos.vz = (pos.vz + fz) * DAMPING

      pos.x += pos.vx
      pos.y += pos.vy
      pos.z += pos.vz
    })

    setPositions(newPositions)
  })

  // Get connected nodes for highlighting
  const connectedNodes = useMemo(() => {
    if (!hoveredNode && !selectedNode) return new Set<string>()
    const targetId = selectedNode?.id || hoveredNode
    const connected = new Set<string>([targetId!])
    data.edges.forEach(edge => {
      if (edge.source === targetId) connected.add(edge.target)
      if (edge.target === targetId) connected.add(edge.source)
    })
    return connected
  }, [hoveredNode, selectedNode, data.edges])

  return (
    <group>
      {/* Edges */}
      {data.edges.map((edge, i) => {
        const startPos = positions.get(edge.source)
        const endPos = positions.get(edge.target)
        if (!startPos || !endPos) return null

        const isHighlighted = connectedNodes.has(edge.source) && connectedNodes.has(edge.target)

        return (
          <Edge3D
            key={`edge-${i}`}
            start={[startPos.x, startPos.y, startPos.z]}
            end={[endPos.x, endPos.y, endPos.z]}
            type={edge.type}
            isHighlighted={isHighlighted}
          />
        )
      })}

      {/* Nodes */}
      {data.nodes.map(node => {
        const pos = positions.get(node.id)
        if (!pos) return null

        return (
          <Node3D
            key={node.id}
            node={node}
            position={[pos.x, pos.y, pos.z]}
            isHovered={hoveredNode === node.id}
            isSelected={selectedNode?.id === node.id}
            onHover={onNodeHover}
            onClick={onNodeClick}
          />
        )
      })}

      {/* Ambient lighting */}
      <ambientLight intensity={0.5} />
      <pointLight position={[10, 10, 10]} intensity={1} />
      <pointLight position={[-10, -10, -10]} intensity={0.5} />
    </group>
  )
}

// Main component export
export default function KnowledgeGraph3D({
  data,
  className = ''
}: {
  data: KnowledgeGraphData
  className?: string
}) {
  const [hoveredNode, setHoveredNode] = useState<string | null>(null)
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [showControls, setShowControls] = useState(true)

  const filteredData = useMemo(() => {
    if (!searchQuery) return data

    const query = searchQuery.toLowerCase()
    const matchingNodes = data.nodes.filter(node =>
      node.label.toLowerCase().includes(query) ||
      node.type.toLowerCase().includes(query)
    )
    const matchingNodeIds = new Set(matchingNodes.map(n => n.id))
    const filteredEdges = data.edges.filter(edge =>
      matchingNodeIds.has(edge.source) || matchingNodeIds.has(edge.target)
    )

    return {
      nodes: matchingNodes,
      edges: filteredEdges
    }
  }, [data, searchQuery])

  const stats = useMemo(() => ({
    nodes: filteredData.nodes.length,
    edges: filteredData.edges.length,
    types: [...new Set(filteredData.nodes.map(n => n.type))].length
  }), [filteredData])

  return (
    <div className={`relative ${isFullscreen ? 'fixed inset-0 z-50' : 'h-full w-full'} ${className}`}>
      {/* 3D Canvas */}
      <div className="absolute inset-0 bg-darwin-bg rounded-2xl overflow-hidden">
        <Canvas>
          <PerspectiveCamera makeDefault position={[0, 0, 80]} fov={60} />
          <OrbitControls
            enableDamping
            dampingFactor={0.05}
            rotateSpeed={0.5}
            zoomSpeed={0.8}
          />
          <GraphScene
            data={filteredData}
            hoveredNode={hoveredNode}
            selectedNode={selectedNode}
            onNodeHover={setHoveredNode}
            onNodeClick={setSelectedNode}
          />
          <Effects>
            <unrealBloomPass threshold={0.3} strength={0.8} radius={0.5} />
          </Effects>
        </Canvas>
      </div>

      {/* Glass UI Overlay */}
      <AnimatePresence>
        {showControls && (
          <>
            {/* Top Bar */}
            <motion.div
              initial={{ y: -100, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              exit={{ y: -100, opacity: 0 }}
              className="absolute top-4 left-4 right-4 z-10"
            >
              <div className="glass p-4 rounded-2xl flex items-center gap-4">
                {/* Search */}
                <div className="flex-1 relative">
                  <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-darwin-text-muted" />
                  <input
                    type="text"
                    placeholder="Search nodes..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full pl-12 pr-4 py-3 bg-darwin-surface/50 rounded-xl border border-darwin-border focus:border-darwin-primary outline-none transition-colors"
                  />
                </div>

                {/* Stats */}
                <div className="flex gap-4 text-sm">
                  <div className="flex items-center gap-2 px-4 py-2 bg-darwin-surface/50 rounded-xl">
                    <Database className="w-4 h-4 text-darwin-primary" />
                    <span className="font-semibold">{stats.nodes}</span>
                    <span className="text-darwin-text-muted">nodes</span>
                  </div>
                  <div className="flex items-center gap-2 px-4 py-2 bg-darwin-surface/50 rounded-xl">
                    <Zap className="w-4 h-4 text-darwin-accent" />
                    <span className="font-semibold">{stats.edges}</span>
                    <span className="text-darwin-text-muted">edges</span>
                  </div>
                </div>

                {/* Controls */}
                <div className="flex gap-2">
                  <button
                    onClick={() => setIsFullscreen(!isFullscreen)}
                    className="p-3 bg-darwin-surface/50 hover:bg-darwin-surface rounded-xl transition-colors"
                    title={isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}
                  >
                    {isFullscreen ? <Minimize2 className="w-5 h-5" /> : <Maximize2 className="w-5 h-5" />}
                  </button>
                  <button
                    onClick={() => setShowControls(!showControls)}
                    className="p-3 bg-darwin-surface/50 hover:bg-darwin-surface rounded-xl transition-colors"
                    title="Toggle controls"
                  >
                    <RefreshCw className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </motion.div>

            {/* Selected Node Panel */}
            {selectedNode && (
              <motion.div
                initial={{ x: 100, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                exit={{ x: 100, opacity: 0 }}
                className="absolute top-24 right-4 w-80 z-10"
              >
                <div className="glass p-6 rounded-2xl">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="text-xl font-bold mb-1">{selectedNode.label}</h3>
                      <span className="inline-flex items-center gap-2 px-3 py-1 bg-darwin-primary/10 text-darwin-primary rounded-lg text-sm font-medium capitalize">
                        <Brain className="w-4 h-4" />
                        {selectedNode.type}
                      </span>
                    </div>
                    <button
                      onClick={() => setSelectedNode(null)}
                      className="text-darwin-text-muted hover:text-darwin-text"
                    >
                      ✕
                    </button>
                  </div>

                  {selectedNode.metadata && (
                    <div className="space-y-2">
                      <div className="text-sm font-semibold text-darwin-text-muted">Metadata:</div>
                      {Object.entries(selectedNode.metadata).map(([key, value]) => (
                        <div key={key} className="flex justify-between text-sm">
                          <span className="text-darwin-text-muted capitalize">{key}:</span>
                          <span className="font-medium">{String(value)}</span>
                        </div>
                      ))}
                    </div>
                  )}

                  <button className="w-full mt-4 px-4 py-2 bg-gradient-primary text-white rounded-xl font-semibold hover:scale-105 transition-transform flex items-center justify-center gap-2">
                    <Sparkles className="w-4 h-4" />
                    Explore Connections
                  </button>
                </div>
              </motion.div>
            )}

            {/* Legend */}
            <motion.div
              initial={{ x: -100, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              exit={{ x: -100, opacity: 0 }}
              className="absolute bottom-4 left-4 z-10"
            >
              <div className="glass p-4 rounded-2xl space-y-2">
                <div className="text-sm font-semibold mb-3">Node Types:</div>
                {Object.entries(NODE_COLORS).map(([type, color]) => (
                  <div key={type} className="flex items-center gap-3">
                    <div
                      className="w-4 h-4 rounded-full"
                      style={{ backgroundColor: color }}
                    />
                    <span className="text-sm capitalize">{type}</span>
                  </div>
                ))}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* Toggle controls button (always visible) */}
      {!showControls && (
        <button
          onClick={() => setShowControls(true)}
          className="absolute top-4 right-4 p-3 glass rounded-xl z-10"
        >
          <RefreshCw className="w-5 h-5" />
        </button>
      )}
    </div>
  )
}
