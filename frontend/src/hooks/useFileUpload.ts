import { useState, useCallback } from 'react'

interface UseFileUploadReturn {
  files: File[]
  addFiles: (newFiles: File[]) => void
  removeFile: (index: number) => void
  clearFiles: () => void
  totalSize: number
  isValidUpload: boolean
}

export function useFileUpload(
  maxFiles: number = 5, 
  maxSizePerFile: number = 100 * 1024 * 1024 // 100MB
): UseFileUploadReturn {
  const [files, setFiles] = useState<File[]>([])

  const addFiles = useCallback((newFiles: File[]) => {
    setFiles(prev => {
      const combined = [...prev, ...newFiles]
      return combined.slice(0, maxFiles)
    })
  }, [maxFiles])

  const removeFile = useCallback((index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index))
  }, [])

  const clearFiles = useCallback(() => {
    setFiles([])
  }, [])

  const totalSize = files.reduce((sum, file) => sum + file.size, 0)
  const isValidUpload = files.length <= maxFiles && 
    files.every(file => file.size <= maxSizePerFile)

  return {
    files,
    addFiles,
    removeFile,
    clearFiles,
    totalSize,
    isValidUpload
  }
}
