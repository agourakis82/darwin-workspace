'use client';

import React, { useState, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Upload, 
  FileText, 
  CheckCircle, 
  XCircle, 
  AlertTriangle,
  Download,
  Trash2
} from 'lucide-react';

interface UploadedFile {
  name: string;
  size: number;
  type: string;
  content: string;
  parsed?: any;
  error?: string;
}

interface KECDataUploadProps {
  onDataUploaded: (data: any) => void;
  acceptedTypes?: string[];
  maxFileSize?: number; // in MB
}

export default function KECDataUpload({ 
  onDataUploaded, 
  acceptedTypes = ['.json', '.csv', '.xlsx', '.xls'],
  maxFileSize = 10
}: KECDataUploadProps) {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);

  const parseFileContent = useCallback(async (file: File): Promise<any> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      
      reader.onload = (e) => {
        try {
          const content = e.target?.result as string;
          
          if (file.name.endsWith('.json')) {
            const parsed = JSON.parse(content);
            resolve(parsed);
          } else if (file.name.endsWith('.csv')) {
            // Simple CSV parsing (for demo purposes)
            const lines = content.split('\n');
            const headers = lines[0].split(',');
            const data = lines.slice(1).map(line => {
              const values = line.split(',');
              const obj: any = {};
              headers.forEach((header, index) => {
                obj[header.trim()] = values[index]?.trim();
              });
              return obj;
            });
            resolve(data);
          } else {
            // For Excel files, we would need a library like xlsx
            // For now, we'll just return the raw content
            resolve({ content, type: 'excel' });
          }
        } catch (error) {
          reject(error);
        }
      };
      
      reader.onerror = () => reject(new Error('Failed to read file'));
      reader.readAsText(file);
    });
  }, []);

  const handleFileUpload = useCallback(async (files: FileList | null) => {
    if (!files) return;

    setIsProcessing(true);
    const newFiles: UploadedFile[] = [];

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      
      // Check file size
      if (file.size > maxFileSize * 1024 * 1024) {
        newFiles.push({
          name: file.name,
          size: file.size,
          type: file.type,
          content: '',
          error: `File size exceeds ${maxFileSize}MB limit`
        });
        continue;
      }

      // Check file type
      const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
      if (!acceptedTypes.includes(fileExtension)) {
        newFiles.push({
          name: file.name,
          size: file.size,
          type: file.type,
          content: '',
          error: `File type ${fileExtension} not supported`
        });
        continue;
      }

      try {
        const content = await file.text();
        const parsed = await parseFileContent(file);
        
        newFiles.push({
          name: file.name,
          size: file.size,
          type: file.type,
          content,
          parsed
        });
      } catch (error) {
        newFiles.push({
          name: file.name,
          size: file.size,
          type: file.type,
          content: '',
          error: error instanceof Error ? error.message : 'Failed to parse file'
        });
      }
    }

    setUploadedFiles(prev => [...prev, ...newFiles]);
    setIsProcessing(false);
  }, [acceptedTypes, maxFileSize, parseFileContent]);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    handleFileUpload(e.dataTransfer.files);
  }, [handleFileUpload]);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleFileInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    handleFileUpload(e.target.files);
  }, [handleFileUpload]);

  const removeFile = useCallback((index: number) => {
    setUploadedFiles(prev => prev.filter((_, i) => i !== index));
  }, []);

  const useFileData = useCallback((index: number) => {
    const file = uploadedFiles[index];
    if (file.parsed && !file.error) {
      onDataUploaded(file.parsed);
    }
  }, [uploadedFiles, onDataUploaded]);

  const downloadTemplate = useCallback(() => {
    const template = {
      sample_id: "example_sample",
      material_type: "PCL",
      porosity_percent: 75.0,
      connectivity_percent: 85.0,
      tortuosity_mean: 1.5,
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

    const blob = new Blob([JSON.stringify(template, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'kec_validation_template.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, []);

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-6">
      {/* Upload Area */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Upload className="h-5 w-5" />
            <span>Upload KEC Data</span>
          </CardTitle>
          <CardDescription>
            Upload your scaffold data files for KEC validation. Supported formats: {acceptedTypes.join(', ')}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Drop Zone */}
          <div
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
              isDragging 
                ? 'border-indigo-500 bg-indigo-50' 
                : 'border-gray-300 hover:border-gray-400'
            }`}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
          >
            <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
            <div className="space-y-2">
              <p className="text-lg font-medium text-gray-900">
                Drop files here or click to browse
              </p>
              <p className="text-sm text-gray-500">
                Maximum file size: {maxFileSize}MB
              </p>
            </div>
            <Input
              type="file"
              multiple
              accept={acceptedTypes.join(',')}
              onChange={handleFileInputChange}
              className="mt-4"
            />
          </div>

          {/* Template Download */}
          <div className="flex justify-center">
            <Button variant="outline" onClick={downloadTemplate}>
              <Download className="h-4 w-4 mr-2" />
              Download Template
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Processing Indicator */}
      {isProcessing && (
        <Alert>
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Processing uploaded files...
          </AlertDescription>
        </Alert>
      )}

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <FileText className="h-5 w-5" />
              <span>Uploaded Files</span>
            </CardTitle>
            <CardDescription>
              {uploadedFiles.length} file(s) uploaded
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {uploadedFiles.map((file, index) => (
                <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    {file.error ? (
                      <XCircle className="h-5 w-5 text-red-500" />
                    ) : file.parsed ? (
                      <CheckCircle className="h-5 w-5 text-green-500" />
                    ) : (
                      <AlertTriangle className="h-5 w-5 text-yellow-500" />
                    )}
                    
                    <div>
                      <div className="font-medium">{file.name}</div>
                      <div className="text-sm text-gray-500">
                        {formatFileSize(file.size)} • {file.type || 'Unknown type'}
                      </div>
                      {file.error && (
                        <div className="text-sm text-red-600 mt-1">
                          Error: {file.error}
                        </div>
                      )}
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    {file.parsed && !file.error && (
                      <Button
                        size="sm"
                        onClick={() => useFileData(index)}
                        className="flex items-center space-x-1"
                      >
                        <CheckCircle className="h-4 w-4" />
                        <span>Use Data</span>
                      </Button>
                    )}
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => removeFile(index)}
                      className="text-red-600 hover:text-red-700"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
