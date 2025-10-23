"use client";

import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Activity, 
  Settings, 
  BarChart3, 
  Clock, 
  CheckCircle, 
  XCircle,
  AlertTriangle,
  Play,
  Pause,
  RotateCcw
} from "lucide-react";

interface PluginStatus {
  status: 'active' | 'inactive' | 'error' | 'loading';
  lastUpdate?: Date;
  metrics?: {
    requests: number;
    errors: number;
    avgResponseTime: number;
  };
}

interface PluginCapabilities {
  analysis: string[];
  visualization: string[];
  export: string[];
  integration: string[];
}

interface PluginCardProps {
  id: string;
  name: string;
  description: string;
  domain: string;
  version: string;
  status: PluginStatus;
  capabilities: PluginCapabilities;
  onConfigure?: () => void;
  onStart?: () => void;
  onStop?: () => void;
  onRestart?: () => void;
  onViewDetails?: () => void;
  className?: string;
}

const PluginCard: React.FC<PluginCardProps> = ({
  id,
  name,
  description,
  domain,
  version,
  status,
  capabilities,
  onConfigure,
  onStart,
  onStop,
  onRestart,
  onViewDetails,
  className = ""
}) => {
  const getStatusIcon = () => {
    switch (status.status) {
      case 'active':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'inactive':
        return <XCircle className="h-4 w-4 text-gray-400" />;
      case 'error':
        return <AlertTriangle className="h-4 w-4 text-red-600" />;
      case 'loading':
        return <Activity className="h-4 w-4 text-blue-600 animate-pulse" />;
      default:
        return <XCircle className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusColor = () => {
    switch (status.status) {
      case 'active':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'inactive':
        return 'bg-gray-100 text-gray-800 border-gray-200';
      case 'error':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'loading':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const formatLastUpdate = (date: Date) => {
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    if (minutes < 1) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    return `${days}d ago`;
  };

  return (
    <Card className={`hover:shadow-md transition-shadow ${className}`}>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <CardTitle className="text-lg">{name}</CardTitle>
              <Badge variant="outline" className="text-xs">
                v{version}
              </Badge>
            </div>
            <CardDescription className="text-sm">
              {description}
            </CardDescription>
          </div>
          <div className="flex items-center gap-2">
            {getStatusIcon()}
            <Badge 
              variant="outline" 
              className={`text-xs ${getStatusColor()}`}
            >
              {status.status}
            </Badge>
          </div>
        </div>
        
        <div className="flex items-center gap-2 mt-2">
          <Badge variant="secondary" className="text-xs">
            {domain}
          </Badge>
          {status.lastUpdate && (
            <span className="text-xs text-muted-foreground">
              Updated {formatLastUpdate(status.lastUpdate)}
            </span>
          )}
        </div>
      </CardHeader>

      <CardContent className="pt-0">
        {/* Metrics */}
        {status.metrics && (
          <div className="grid grid-cols-3 gap-4 mb-4 p-3 bg-gray-50 rounded-lg">
            <div className="text-center">
              <div className="text-lg font-semibold text-blue-600">
                {status.metrics.requests}
              </div>
              <div className="text-xs text-muted-foreground">Requests</div>
            </div>
            <div className="text-center">
              <div className="text-lg font-semibold text-red-600">
                {status.metrics.errors}
              </div>
              <div className="text-xs text-muted-foreground">Errors</div>
            </div>
            <div className="text-center">
              <div className="text-lg font-semibold text-green-600">
                {status.metrics.avgResponseTime}ms
              </div>
              <div className="text-xs text-muted-foreground">Avg Response</div>
            </div>
          </div>
        )}

        {/* Capabilities */}
        <div className="mb-4">
          <h4 className="text-sm font-medium mb-2">Capabilities</h4>
          <div className="space-y-2">
            <div>
              <span className="text-xs text-muted-foreground">Analysis: </span>
              <div className="flex flex-wrap gap-1 mt-1">
                {capabilities.analysis.slice(0, 3).map((cap) => (
                  <Badge key={cap} variant="outline" className="text-xs">
                    {cap}
                  </Badge>
                ))}
                {capabilities.analysis.length > 3 && (
                  <Badge variant="outline" className="text-xs">
                    +{capabilities.analysis.length - 3} more
                  </Badge>
                )}
              </div>
            </div>
            <div>
              <span className="text-xs text-muted-foreground">Visualization: </span>
              <div className="flex flex-wrap gap-1 mt-1">
                {capabilities.visualization.slice(0, 2).map((cap) => (
                  <Badge key={cap} variant="outline" className="text-xs">
                    {cap}
                  </Badge>
                ))}
                {capabilities.visualization.length > 2 && (
                  <Badge variant="outline" className="text-xs">
                    +{capabilities.visualization.length - 2} more
                  </Badge>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-2">
          {status.status === 'active' ? (
            <>
              <Button 
                onClick={onStop} 
                variant="outline" 
                size="sm"
                className="flex-1"
              >
                <Pause className="h-3 w-3 mr-1" />
                Stop
              </Button>
              <Button 
                onClick={onRestart} 
                variant="outline" 
                size="sm"
              >
                <RotateCcw className="h-3 w-3" />
              </Button>
            </>
          ) : (
            <Button 
              onClick={onStart} 
              variant="default" 
              size="sm"
              className="flex-1"
              disabled={status.status === 'loading'}
            >
              <Play className="h-3 w-3 mr-1" />
              {status.status === 'loading' ? 'Starting...' : 'Start'}
            </Button>
          )}
          
          <Button 
            onClick={onConfigure} 
            variant="ghost" 
            size="sm"
          >
            <Settings className="h-3 w-3" />
          </Button>
          
          <Button 
            onClick={onViewDetails} 
            variant="ghost" 
            size="sm"
          >
            <BarChart3 className="h-3 w-3" />
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default PluginCard;



