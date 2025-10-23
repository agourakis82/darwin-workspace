"use client"

import * as React from "react"
import { motion, AnimatePresence } from "framer-motion"
import {
  Telescope, Play, RefreshCw, Loader2, CheckCircle2, XCircle
} from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { useToast } from "@/components/ui/use-toast"

interface DiscoveryDashboardProps {
  autoRefresh?: boolean
}

interface Discovery {
  id: string
  status: string
  objective: string
  created_at: string
}

const API_BASE = "http://localhost:8091"
const API_TOKEN = "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

export function DiscoveryDashboard({ autoRefresh = false }: DiscoveryDashboardProps) {
  const [discoveries, setDiscoveries] = React.useState<Discovery[]>([])
  const [loading, setLoading] = React.useState(false)
  const [creating, setCreating] = React.useState(false)
  const { toast } = useToast()

  const [objective, setObjective] = React.useState("")
  const [domain, setDomain] = React.useState("biomaterials")

  const loadDiscoveries = React.useCallback(async () => {
    try {
      setLoading(true)
      const res = await fetch(`${API_BASE}/api/v1/discovery/history`, {
        headers: { "Authorization": `Bearer ${API_TOKEN}` }
      })

      if (!res.ok) throw new Error(`HTTP ${res.status}`)

      const data = await res.json()
      // history endpoint returns array directly, map to expected format
      const mapped = Array.isArray(data) ? data.map(d => ({
        id: d.run_id,
        status: d.status,
        objective: d.domains_processed?.join(", ") || "Discovery",
        created_at: d.created_at
      })) : []
      setDiscoveries(mapped)
    } catch (err) {
      console.error("Failed to load:", err)
      toast({ title: "Erro ao carregar", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }, [toast])

  const createDiscovery = async () => {
    if (!objective.trim()) {
      toast({ title: "Digite um objetivo", variant: "destructive" })
      return
    }

    try {
      setCreating(true)

      const res = await fetch(`${API_BASE}/api/v1/discovery/run`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${API_TOKEN}`
        },
        body: JSON.stringify({
          domain,
          objective: objective.trim(),
          constraints: ["biocompatible"],
          metrics: ["effectiveness"]
        })
      })

      if (!res.ok) {
        const error = await res.json()
        throw new Error(error.detail || `HTTP ${res.status}`)
      }

      const data = await res.json()
      const discoveryId = data.discovery_id || data.run_id || "unknown"
      toast({ title: "Discovery iniciado!", description: `ID: ${discoveryId}` })
      setObjective("")
      await loadDiscoveries()

    } catch (err) {
      console.error("Failed:", err)
      toast({ title: "Erro ao criar", variant: "destructive" })
    } finally {
      setCreating(false)
    }
  }

  React.useEffect(() => { loadDiscoveries() }, [loadDiscoveries])

  React.useEffect(() => {
    if (!autoRefresh) return
    const interval = setInterval(() => loadDiscoveries(), 10000)
    return () => clearInterval(interval)
  }, [autoRefresh, loadDiscoveries])

  const getStatusBadge = (status: string) => {
    if (status === "completed") return <Badge className="bg-green-500"><CheckCircle2 className="h-3 w-3 mr-1" />Completo</Badge>
    if (status === "pending") return <Badge variant="secondary"><Loader2 className="h-3 w-3 mr-1 animate-spin" />Processando</Badge>
    if (status === "failed") return <Badge variant="destructive"><XCircle className="h-3 w-3 mr-1" />Falhou</Badge>
    return <Badge>{status}</Badge>
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Telescope className="h-5 w-5" />
            Criar Nova Descoberta
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="objective">Objetivo da Pesquisa</Label>
            <Textarea
              id="objective"
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
              placeholder="Find optimal scaffold for neural regeneration"
              rows={3}
            />
          </div>

          <Button onClick={createDiscovery} disabled={creating} className="w-full">
            {creating ? <><Loader2 className="h-4 w-4 mr-2 animate-spin" />Iniciando...</> : <><Play className="h-4 w-4 mr-2" />Iniciar Discovery</>}
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Discoveries ({discoveries.length})</CardTitle>
            <Button variant="outline" size="sm" onClick={loadDiscoveries} disabled={loading}>
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {discoveries.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <Telescope className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>Nenhuma discovery criada ainda.</p>
            </div>
          ) : (
            <div className="space-y-3">
              {discoveries.map((disc) => (
                <Card key={disc.id}>
                  <CardContent className="pt-6">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-medium">{disc.objective}</h4>
                        <p className="text-xs text-muted-foreground mt-1">
                          {new Date(disc.created_at).toLocaleString()}
                        </p>
                      </div>
                      {getStatusBadge(disc.status)}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
