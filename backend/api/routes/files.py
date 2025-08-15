from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
import tempfile
import shutil
from pathlib import Path

router = APIRouter()

@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload multiple log files
    """
    if len(files) > 5:
        raise HTTPException(status_code=400, detail="Maximum 5 files allowed")
    
    uploaded_files = []
    
    for file in files:
        # Validate file size (100MB limit)
        content = await file.read()
        if len(content) > 100 * 1024 * 1024:
            raise HTTPException(status_code=400, detail=f"File {file.filename} exceeds 100MB limit")
        
        # Save to temporary location
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            tmp_file.write(content)
            
            uploaded_files.append({
                "filename": file.filename,
                "size": len(content),
                "temp_path": tmp_file.name,
                "content": content.decode('utf-8', errors='replace')
            })
    
    return {
        "files": uploaded_files,
        "total_files": len(uploaded_files),
        "total_size": sum(f["size"] for f in uploaded_files)
    }

@router.get("/validate")
async def validate_files(file_paths: List[str]):
    """
    Validate uploaded files
    """
    validation_results = []
    
    for path in file_paths:
        if Path(path).exists():
            stat = Path(path).stat()
            validation_results.append({
                "path": path,
                "valid": True,
                "size": stat.st_size,
                "size_mb": stat.st_size / (1024 * 1024)
            })
        else:
            validation_results.append({
                "path": path,
                "valid": False,
                "error": "File not found"
            })
    
    return {"validation_results": validation_results}
