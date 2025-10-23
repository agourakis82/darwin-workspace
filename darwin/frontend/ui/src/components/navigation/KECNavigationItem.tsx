'use client';

import React from 'react';
import Link from 'next/link';
import { Brain, Zap, Activity, Target } from 'lucide-react';
import { Badge } from '@/components/ui/badge';

export default function KECNavigationItem() {
  return (
    <div className="space-y-2">
      <div className="px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
        KEC Validation
      </div>
      
      <Link
        href="/kec-validation"
        className="flex items-center space-x-3 px-3 py-2 text-sm font-medium text-gray-700 rounded-md hover:bg-gray-100 hover:text-gray-900 transition-colors"
      >
        <Brain className="h-5 w-5 text-indigo-600" />
        <span>KEC Dashboard</span>
        <Badge variant="secondary" className="ml-auto bg-indigo-100 text-indigo-800">
          New
        </Badge>
      </Link>
      
      <div className="ml-8 space-y-1">
        <div className="flex items-center space-x-2 text-xs text-gray-500">
          <Zap className="h-3 w-3 text-blue-500" />
          <span>Curvatura</span>
        </div>
        <div className="flex items-center space-x-2 text-xs text-gray-500">
          <Activity className="h-3 w-3 text-green-500" />
          <span>Entropia</span>
        </div>
        <div className="flex items-center space-x-2 text-xs text-gray-500">
          <Target className="h-3 w-3 text-purple-500" />
          <span>Coerência</span>
        </div>
      </div>
    </div>
  );
}
