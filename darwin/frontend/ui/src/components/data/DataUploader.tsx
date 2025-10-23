"use client";

import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { 
  Upload, 
  File, 
  FileText, 
  Database, 
  CheckCircle, 
  XCircle, 
  AlertTriangle,
  Download,
  Trash2,
  Eye,
  Settings,
  Zap
} from "lucide-react";

interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: string;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  progress: number;
  error?: string;
  preview?: any;
  metadata?: {
    rows?: number;
    columns?: number;
    format?: string;
    encoding?: string;
    delimiter?: string;
  };
}

interface DataUploaderProps {
  acceptedTypes?: string[];
  maxFileSize?: number; // in MB
  maxFiles?: number;
  onUpload?: (files: UploadedFile[]) => void;
  onFileProcessed?: (file: UploadedFile) => void;
  onError?: (error: string) => void;
  className?: string;
  title?: string;
  description?: string;
  showPreview?: boolean;
  autoProcess?: boolean;
}

const DataUploader: React.FC<DataUploaderProps> = ({
  acceptedTypes = ['.csv', '.xlsx', '.xls', '.json', '.txt', '.tsv'],
  maxFileSize = 100, // 100MB
  maxFiles = 10,
  onUpload,
  onFileProcessed,
  onError,
  className = "",
  title = "Data Uploader",
  description = "Upload scientific data files for analysis",
  showPreview = true,
  autoProcess = true
}) => {
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isDragOver, setIsDragOver] = useState(false);
  const [isUploading, setIsUploading] = useState(false);

  // Format file size
  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  // Get file type icon
  const getFileIcon = (type: string) => {
    if (type.includes('csv') || type.includes('tsv')) {
      return <Database className="h-4 w-4 text-green-600" />;
    } else if (type.includes('xlsx') || type.includes('xls')) {
      return <FileText className="h-4 w-4 text-blue-600" />;
    } else if (type.includes('json')) {
      return <FileText className="h-4 w-4 text-yellow-600" />;
    } else {
      return <File className="h-4 w-4 text-gray-600" />;
    }
  };

  // Get status icon
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'uploading':
        return <Upload className="h-4 w-4 text-blue-600 animate-pulse" />;
      case 'processing':
        return <Zap className="h-4 w-4 text-yellow-600 animate-spin" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'error':
        return <XCircle className="h-4 w-4 text-red-600" />;
      default:
        return <File className="h-4 w-4 text-gray-600" />;
    }
  };

  // Validate file
  const validateFile = (file: File): string | null => {
    // Check file size
    if (file.size > maxFileSize * 1024 * 1024) {
      return `File size exceeds ${maxFileSize}MB limit`;
    }

    // Check file type
    const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
    if (!acceptedTypes.includes(fileExtension)) {
      return `File type ${fileExtension} is not supported`;
    }

    return null;
  };

  // Process file
  const processFile = async (file: File): Promise<UploadedFile> => {
    const fileId = Date.now().toString() + Math.random().toString(36).substr(2, 9);
    
    const uploadedFile: UploadedFile = {
      id: fileId,
      name: file.name,
      size: file.size,
      type: file.type || file.name.split('.').pop() || 'unknown',
      status: 'processing',
      progress: 0
    };

    try {
      // Simulate file processing
      for (let i = 0; i <= 100; i += 10) {
        uploadedFile.progress = i;
        setFiles(prev => prev.map(f => f.id === fileId ? { ...uploadedFile } : f));
        await new Promise(resolve => setTimeout(resolve, 100));
      }

      // Parse file metadata
      const metadata = await parseFileMetadata(file);
      uploadedFile.metadata = metadata;

      // Generate preview for supported file types
      if (showPreview && (file.type.includes('csv') || file.type.includes('json'))) {
        uploadedFile.preview = await generateFilePreview(file);
      }

      uploadedFile.status = 'completed';
      uploadedFile.progress = 100;

      if (onFileProcessed) {
        onFileProcessed(uploadedFile);
      }

    } catch (error) {
      uploadedFile.status = 'error';
      uploadedFile.error = error instanceof Error ? error.message : 'Processing failed';
      
      if (onError) {
        onError(uploadedFile.error);
      }
    }

    return uploadedFile;
  };

  // Parse file metadata
  const parseFileMetadata = async (file: File): Promise<any> => {
    const text = await file.text();
    
    if (file.type.includes('csv') || file.name.endsWith('.csv')) {
      const lines = text.split('\n');
      const firstLine = lines[0];
      const columns = firstLine.split(',').length;
      
      return {
        rows: lines.length - 1, // Exclude header
        columns,
        format: 'CSV',
        delimiter: ','
      };
    } else if (file.type.includes('json')) {
      try {
        const json = JSON.parse(text);
        return {
          format: 'JSON',
          structure: Array.isArray(json) ? 'Array' : 'Object',
          keys: Array.isArray(json) ? json.length : Object.keys(json).length
        };
      } catch {
        return { format: 'JSON', error: 'Invalid JSON format' };
      }
    }

    return { format: file.type || 'Unknown' };
  };

  // Generate file preview
  const generateFilePreview = async (file: File): Promise<any> => {
    const text = await file.text();
    
    if (file.type.includes('csv') || file.name.endsWith('.csv')) {
      const lines = text.split('\n').slice(0, 6); // First 6 lines
      return {
        type: 'table',
        data: lines.map(line => line.split(',')).filter(row => row.length > 0)
      };
    } else if (file.type.includes('json')) {
      try {
        const json = JSON.parse(text);
        return {
          type: 'json',
          data: Array.isArray(json) ? json.slice(0, 5) : json
        };
      } catch {
        return { type: 'text', data: text.substring(0, 500) };
      }
    }

    return { type: 'text', data: text.substring(0, 500) };
  };

  // Handle file drop
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const droppedFiles = Array.from(e.dataTransfer.files);
    handleFiles(droppedFiles);
  }, []);

  // Handle file selection
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(e.target.files || []);
    handleFiles(selectedFiles);
  };

  // Handle files
  const handleFiles = async (fileList: File[]) => {
    if (files.length + fileList.length > maxFiles) {
      const error = `Maximum ${maxFiles} files allowed`;
      if (onError) onError(error);
      return;
    }

    setIsUploading(true);

    for (const file of fileList) {
      const validationError = validateFile(file);
      if (validationError) {
        if (onError) onError(validationError);
        continue;
      }

      const uploadedFile: UploadedFile = {
        id: Date.now().toString() + Math.random().toString(36).substr(2, 9),
        name: file.name,
        size: file.size,
        type: file.type || file.name.split('.').pop() || 'unknown',
        status: 'uploading',
        progress: 0
      };

      setFiles(prev => [...prev, uploadedFile]);

      if (autoProcess) {
        await processFile(file);
      }
    }

    setIsUploading(false);
    
    if (onUpload) {
      onUpload(files);
    }
  };

  // Remove file
  const removeFile = (fileId: string) => {
    setFiles(prev => prev.filter(f => f.id !== fileId));
  };

  // Retry file processing
  const retryFile = async (fileId: string) => {
    const file = files.find(f => f.id === fileId);
    if (!file) return;

    // This would need to be implemented with the actual file data
    console.log('Retrying file processing for:', file.name);
  };

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Upload className="h-5 w-5" />
          {title}
        </CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Upload Area */}
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
            isDragOver 
              ? 'border-blue-500 bg-blue-50' 
              : 'border-gray-300 hover:border-gray-400'
          }`}
          onDrop={handleDrop}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragOver(true);
          }}
          onDragLeave={() => setIsDragOver(false)}
        >
          <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
          <h3 className="text-lg font-medium mb-2">
            {isDragOver ? 'Drop files here' : 'Drag & drop files here'}
          </h3>
          <p className="text-muted-foreground mb-4">
            or click to select files
          </p>
          <input
            type="file"
            multiple
            accept={acceptedTypes.join(',')}
            onChange={handleFileSelect}
            className="hidden"
            id="file-upload"
          />
          <Button asChild>
            <label htmlFor="file-upload" className="cursor-pointer">
              Select Files
            </label>
          </Button>
          <div className="mt-4 text-sm text-muted-foreground">
            <p>Supported formats: {acceptedTypes.join(', ')}</p>
            <p>Max file size: {maxFileSize}MB | Max files: {maxFiles}</p>
          </div>
        </div>

        {/* File List */}
        {files.length > 0 && (
          <div className="space-y-4">
            <h4 className="font-medium">Uploaded Files ({files.length})</h4>
            <div className="space-y-2">
              {files.map((file) => (
                <div key={file.id} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      {getFileIcon(file.type)}
                      <div>
                        <div className="font-medium">{file.name}</div>
                        <div className="text-sm text-muted-foreground">
                          {formatFileSize(file.size)} • {file.type}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {getStatusIcon(file.status)}
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => removeFile(file.id)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  {file.status === 'uploading' || file.status === 'processing' ? (
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="capitalize">{file.status}...</span>
                        <span>{file.progress}%</span>
                      </div>
                      <Progress value={file.progress} className="h-2" />
                    </div>
                  ) : file.status === 'error' ? (
                    <Alert>
                      <AlertTriangle className="h-4 w-4" />
                      <AlertDescription>
                        {file.error}
                        <Button
                          variant="outline"
                          size="sm"
                          className="ml-2"
                          onClick={() => retryFile(file.id)}
                        >
                          Retry
                        </Button>
                      </AlertDescription>
                    </Alert>
                  ) : null}

                  {/* Metadata */}
                  {file.metadata && (
                    <div className="mt-3 flex flex-wrap gap-2">
                      {Object.entries(file.metadata).map(([key, value]) => (
                        <Badge key={key} variant="outline" className="text-xs">
                          {key}: {String(value)}
                        </Badge>
                      ))}
                    </div>
                  )}

                  {/* Preview */}
                  {file.preview && showPreview && (
                    <div className="mt-3 p-3 bg-gray-50 rounded">
                      <h5 className="text-sm font-medium mb-2">Preview</h5>
                      {file.preview.type === 'table' ? (
                        <div className="overflow-x-auto">
                          <table className="text-xs">
                            <tbody>
                              {file.preview.data.map((row: string[], i: number) => (
                                <tr key={i}>
                                  {row.map((cell: string, j: number) => (
                                    <td key={j} className="px-2 py-1 border">
                                      {cell}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ) : (
                        <pre className="text-xs overflow-auto max-h-32">
                          {JSON.stringify(file.preview.data, null, 2)}
                        </pre>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Actions */}
        {files.length > 0 && (
          <div className="flex items-center justify-between pt-4 border-t">
            <div className="flex items-center gap-2">
              <Badge variant="outline">
                {files.filter(f => f.status === 'completed').length} completed
              </Badge>
              <Badge variant="outline">
                {files.filter(f => f.status === 'error').length} errors
              </Badge>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Download className="h-4 w-4 mr-2" />
                Download All
              </Button>
              <Button variant="outline" size="sm">
                <Settings className="h-4 w-4 mr-2" />
                Settings
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default DataUploader;



