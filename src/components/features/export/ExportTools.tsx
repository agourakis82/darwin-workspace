"use client"

import React, { useState } from 'react'
import { Download, FileJson, FileText, FileSpreadsheet, FileImage, CheckCircle2 } from 'lucide-react'

type ExportFormat = 'json' | 'csv' | 'pdf' | 'png'

interface ExportOption {
  format: ExportFormat
  label: string
  icon: any
  color: string
  description: string
}

export default function ExportTools() {
  const [selectedFormat, setSelectedFormat] = useState<ExportFormat>('json')
  const [isExporting, setIsExporting] = useState(false)
  const [exportSuccess, setExportSuccess] = useState(false)

  const exportOptions: ExportOption[] = [
    {
      format: 'json',
      label: 'JSON',
      icon: FileJson,
      color: '#f59e0b',
      description: 'Structured data format'
    },
    {
      format: 'csv',
      label: 'CSV',
      icon: FileSpreadsheet,
      color: '#10b981',
      description: 'Spreadsheet compatible'
    },
    {
      format: 'pdf',
      label: 'PDF',
      icon: FileText,
      color: '#ef4444',
      description: 'Printable report'
    },
    {
      format: 'png',
      label: 'PNG',
      icon: FileImage,
      color: '#8b5cf6',
      description: 'Image export'
    }
  ]

  const handleExport = () => {
    setIsExporting(true)
    setExportSuccess(false)

    setTimeout(() => {
      setIsExporting(false)
      setExportSuccess(true)
      setTimeout(() => setExportSuccess(false), 3000)
    }, 2000)
  }

  return (
    <div className="glass p-6 rounded-2xl">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center">
          <Download className="w-6 h-6 text-white" />
        </div>
        <div>
          <h3 className="text-lg font-bold">Export Tools</h3>
          <p className="text-sm text-darwin-text-muted">Download your data in multiple formats</p>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {exportOptions.map((option) => {
          const Icon = option.icon
          const isSelected = selectedFormat === option.format

          return (
            <button
              key={option.format}
              onClick={() => setSelectedFormat(option.format)}
              className={`p-4 rounded-xl border-2 transition-all ${
                isSelected
                  ? 'border-darwin-primary bg-darwin-primary/10'
                  : 'border-darwin-border bg-darwin-surface hover:border-darwin-primary/50'
              }`}
            >
              <div
                className="w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-2"
                style={{ backgroundColor: `${option.color}20` }}
              >
                <Icon className="w-6 h-6" style={{ color: option.color }} />
              </div>
              <div className="text-center">
                <div className="font-semibold">{option.label}</div>
                <div className="text-xs text-darwin-text-muted mt-1">{option.description}</div>
              </div>
            </button>
          )
        })}
      </div>

      <div className="space-y-4">
        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <label className="block text-sm font-semibold mb-2">Data Selection</label>
          <select className="w-full px-4 py-2 bg-darwin-bg rounded-xl outline-none">
            <option>All Data</option>
            <option>Current View</option>
            <option>Selected Items</option>
            <option>Filtered Results</option>
          </select>
        </div>

        <div className="bg-darwin-surface p-4 rounded-xl border border-darwin-border">
          <label className="block text-sm font-semibold mb-2">Include Metadata</label>
          <div className="flex items-center gap-2">
            <input type="checkbox" id="metadata" className="w-4 h-4" defaultChecked />
            <label htmlFor="metadata" className="text-sm text-darwin-text-muted">
              Export with timestamps, IDs, and source information
            </label>
          </div>
        </div>

        <button
          onClick={handleExport}
          disabled={isExporting}
          className="w-full px-6 py-3 rounded-xl font-semibold bg-gradient-to-r from-blue-500 to-cyan-500 text-white hover:opacity-90 transition-opacity disabled:opacity-50 flex items-center justify-center gap-2"
        >
          {isExporting ? (
            <>
              <Download className="w-5 h-5 animate-bounce" />
              Exporting...
            </>
          ) : exportSuccess ? (
            <>
              <CheckCircle2 className="w-5 h-5" />
              Exported Successfully!
            </>
          ) : (
            <>
              <Download className="w-5 h-5" />
              Export as {selectedFormat.toUpperCase()}
            </>
          )}
        </button>
      </div>
    </div>
  )
}
