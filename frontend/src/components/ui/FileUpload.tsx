'use client'

import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, X, FileText, AlertCircle } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

interface FileUploadProps {
  files: File[]
  onFilesChange: (files: File[]) => void
  maxFiles?: number
  maxSize?: number // in MB
  acceptedTypes?: string[]
}

export default function FileUpload({
  files,
  onFilesChange,
  maxFiles = 5,
  maxSize = 100,
  acceptedTypes = ['.log', '.txt', '.csv', '.out']
}: FileUploadProps) {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    const totalFiles = files.length + acceptedFiles.length
    
    if (totalFiles > maxFiles) {
      alert(`Maximum ${maxFiles} files allowed`)
      return
    }
    
    const validFiles = acceptedFiles.filter(file => {
      const sizeMB = file.size / (1024 * 1024)
      if (sizeMB > maxSize) {
        alert(`File ${file.name} exceeds ${maxSize}MB limit`)
        return false
      }
      return true
    })
    
    onFilesChange([...files, ...validFiles])
  }, [files, onFilesChange, maxFiles, maxSize])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/*': acceptedTypes,
      'application/*': ['.log', '.out']
    },
    multiple: true,
    disabled: files.length >= maxFiles
  })

  const removeFile = (index: number) => {
    onFilesChange(files.filter((_, i) => i !== index))
  }

  const formatFileSize = (bytes: number) => {
    const mb = bytes / (1024 * 1024)
    return mb < 1 ? `${(bytes / 1024).toFixed(1)}KB` : `${mb.toFixed(1)}MB`
  }

  const totalSize = files.reduce((sum, file) => sum + file.size, 0)

  return (
    <div className="space-y-4">
      {/* Drop Zone */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-6 text-center transition-colors cursor-pointer ${
          isDragActive
            ? 'border-blue-400 bg-blue-400/10'
            : files.length >= maxFiles
            ? 'border-gray-600 bg-gray-800/50 cursor-not-allowed'
            : 'border-gray-600 hover:border-blue-400 bg-dark-800/50'
        }`}
      >
        <input {...getInputProps()} />
        
        <div className="flex flex-col items-center space-y-3">
          <Upload className={`w-8 h-8 ${isDragActive ? 'text-blue-400' : 'text-gray-400'}`} />
          
          {files.length >= maxFiles ? (
            <div className="text-gray-400">
              <p className="font-medium">Maximum files reached</p>
              <p className="text-sm">Remove files to upload more</p>
            </div>
          ) : isDragActive ? (
            <div className="text-blue-400">
              <p className="font-medium">Drop files here...</p>
            </div>
          ) : (
            <div className="text-gray-400">
              <p className="font-medium">Drag & drop files here, or click to browse</p>
              <p className="text-sm">
                Supports: {acceptedTypes.join(', ')} | Max: {maxFiles} files, {maxSize}MB each
              </p>
            </div>
          )}
        </div>
      </div>

      {/* File List */}
      <AnimatePresence>
        {files.length > 0 && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="space-y-2"
          >
            <div className="flex items-center justify-between text-sm text-gray-400">
              <span>📁 Files ({files.length}/{maxFiles})</span>
              <span>Total: {formatFileSize(totalSize)}</span>
            </div>
            
            {files.map((file, index) => (
              <motion.div
                key={`${file.name}-${index}`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="flex items-center justify-between p-3 bg-dark-800 rounded-lg border border-dark-700"
              >
                <div className="flex items-center space-x-3">
                  <FileText className="w-4 h-4 text-blue-400" />
                  <div>
                    <p className="text-sm font-medium text-gray-200">{file.name}</p>
                    <p className="text-xs text-gray-400">{formatFileSize(file.size)}</p>
                  </div>
                </div>
                
                <button
                  onClick={() => removeFile(index)}
                  className="text-red-400 hover:text-red-300 p-1 rounded"
                >
                  <X className="w-4 h-4" />
                </button>
              </motion.div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
