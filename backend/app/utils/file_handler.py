import os
import mimetypes
from pathlib import Path
from loguru import logger
from typing import Optional, Dict, Any, List

class LogFileHandler:
    def __init__(self):
        self.max_files = 5
        self.max_file_size_mb = 100
        self.max_total_size_mb = 500  # Total size limit for all files
        
    def validate_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        Validate multiple uploaded log files
        """
        try:
            if len(file_paths) > self.max_files:
                return {"valid": False, "error": f"Too many files. Maximum allowed: {self.max_files}"}
            
            total_size_mb = 0
            file_info = []
            
            for file_path in file_paths:
                path = Path(file_path)
                
                # Check if file exists
                if not path.exists():
                    return {"valid": False, "error": f"File does not exist: {path.name}"}
                
                # Check individual file size
                file_size_mb = path.stat().st_size / (1024 * 1024)
                if file_size_mb > self.max_file_size_mb:
                    return {"valid": False, "error": f"File '{path.name}' too large. Maximum size: {self.max_file_size_mb}MB"}
                
                total_size_mb += file_size_mb
                file_info.append({
                    "name": path.name,
                    "size_mb": file_size_mb,
                    "extension": path.suffix.lower() if path.suffix else "no extension"
                })
            
            # Check total size
            if total_size_mb > self.max_total_size_mb:
                return {"valid": False, "error": f"Total files too large. Maximum total size: {self.max_total_size_mb}MB"}
            
            return {
                "valid": True,
                "file_count": len(file_paths),
                "total_size_mb": total_size_mb,
                "files": file_info
            }
            
        except Exception as e:
            logger.error(f"Files validation error: {e}")
            return {"valid": False, "error": str(e)}
    
    def read_multiple_log_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        Read multiple log files and combine their content
        """
        try:
            # Validate files first
            validation = self.validate_files(file_paths)
            if not validation["valid"]:
                logger.error(f"Files validation failed: {validation['error']}")
                return {"success": False, "error": validation["error"]}
            
            combined_content = []
            file_summaries = []
            
            for file_path in file_paths:
                path = Path(file_path)
                content = self.read_single_file(file_path)
                
                if content:
                    file_header = f"\n{'='*80}\n📁 FILE: {path.name} ({path.stat().st_size / (1024 * 1024):.2f} MB)\n{'='*80}\n"
                    combined_content.append(file_header + content)
                    
                    file_summaries.append({
                        "name": path.name,
                        "size_mb": path.stat().st_size / (1024 * 1024),
                        "lines": len(content.split('\n')),
                        "extension": path.suffix.lower() if path.suffix else "no extension"
                    })
                else:
                    logger.warning(f"Failed to read file: {path.name}")
            
            return {
                "success": True,
                "combined_content": "\n".join(combined_content),
                "file_summaries": file_summaries,
                "total_files": len(file_summaries)
            }
            
        except Exception as e:
            logger.error(f"Error reading multiple log files: {e}")
            return {"success": False, "error": str(e)}
    
    def read_single_file(self, file_path: str) -> Optional[str]:
        """
        Read single file content with multiple encoding attempts
        """
        try:
            path = Path(file_path)
            
            # Try different encodings
            encodings = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1', 'ascii']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding, errors='replace') as f:
                        content = f.read()
                    
                    logger.info(f"Successfully read {path.name} with {encoding} encoding")
                    return content
                    
                except (UnicodeDecodeError, UnicodeError):
                    continue
            
            # If all text encodings fail, try binary mode and convert
            try:
                with open(file_path, 'rb') as f:
                    binary_content = f.read()
                    # Try to decode as utf-8 with error replacement
                    content = binary_content.decode('utf-8', errors='replace')
                    logger.info(f"Read {path.name} in binary mode with utf-8 fallback")
                    return content
            except Exception:
                logger.error(f"Failed to read {path.name} in any format")
                return None
            
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return None
    
    def get_files_info(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Get comprehensive information for multiple files
        """
        files_info = []
        
        for file_path in file_paths:
            try:
                path = Path(file_path)
                stat = path.stat()
                
                files_info.append({
                    "name": path.name,
                    "size_bytes": stat.st_size,
                    "size_mb": stat.st_size / (1024 * 1024),
                    "extension": path.suffix.lower() if path.suffix else "no extension",
                    "mime_type": mimetypes.guess_type(file_path)[0] or "unknown",
                    "modified_time": stat.st_mtime,
                    "path": str(path)
                })
                
            except Exception as e:
                logger.error(f"Error getting info for file {file_path}: {e}")
                files_info.append({
                    "name": Path(file_path).name,
                    "error": str(e)
                })
        
        return files_info

# Global instance
file_handler = LogFileHandler()
