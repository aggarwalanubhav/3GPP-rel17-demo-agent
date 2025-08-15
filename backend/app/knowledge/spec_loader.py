import os
import PyPDF2
import fitz  # PyMuPDF for better PDF handling
from pathlib import Path
from typing import List, Dict, Optional
from loguru import logger
import re
import hashlib
from dataclasses import dataclass

@dataclass
class SpecDocument:
    """Data class for 3GPP specification document"""
    spec_number: str
    title: str
    version: str
    file_path: str
    content_sections: Dict[str, str]
    metadata: Dict[str, any]

class SpecLoader:
    def __init__(self, specs_directory: str = "./knowledge/specs"):
        self.specs_directory = Path(specs_directory)
        self.specs_directory.mkdir(parents=True, exist_ok=True)
        self.loaded_specs = {}
        self.spec_index = {}
        
        # 3GPP specification numbering patterns
        self.spec_patterns = {
            "TS": r"(TS|ts)\s*(\d{2})\.(\d{3})",  # Technical Specifications
            "TR": r"(TR|tr)\s*(\d{2})\.(\d{3})",  # Technical Reports
            "version": r"V(\d+)\.(\d+)\.(\d+)"
        }
    
    def load_all_specs(self) -> Dict[str, SpecDocument]:
        """
        Load all 3GPP specifications from the specs directory
        """
        logger.info(f"[SpecLoader] Loading specifications from {self.specs_directory}")
        
        pdf_files = list(self.specs_directory.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"[SpecLoader] No PDF files found in {self.specs_directory}")
            return {}
        
        for pdf_file in pdf_files:
            try:
                spec_doc = self.load_single_spec(pdf_file)
                if spec_doc:
                    self.loaded_specs[spec_doc.spec_number] = spec_doc
                    logger.info(f"[SpecLoader] Loaded {spec_doc.spec_number}: {spec_doc.title}")
            except Exception as e:
                logger.error(f"[SpecLoader] Failed to load {pdf_file}: {e}")
        
        logger.info(f"[SpecLoader] Successfully loaded {len(self.loaded_specs)} specifications")
        return self.loaded_specs
    
    def load_single_spec(self, file_path: Path) -> Optional[SpecDocument]:
        """
        Load a single 3GPP specification PDF
        """
        logger.debug(f"[SpecLoader] Processing {file_path.name}")
        
        try:
            # Use PyMuPDF for better text extraction
            doc = fitz.open(str(file_path))
            
            # Extract metadata from filename and first few pages
            spec_info = self.extract_spec_info(file_path.name, doc)
            
            if not spec_info:
                logger.warning(f"[SpecLoader] Could not extract spec info from {file_path.name}")
                return None
            
            # Extract content by sections
            content_sections = self.extract_content_sections(doc)
            
            # Generate metadata
            metadata = {
                "file_size": file_path.stat().st_size,
                "page_count": len(doc),
                "extraction_timestamp": str(pd.Timestamp.now()),
                "content_hash": hashlib.md5(str(content_sections).encode()).hexdigest()
            }
            
            doc.close()
            
            return SpecDocument(
                spec_number=spec_info["spec_number"],
                title=spec_info["title"],
                version=spec_info["version"],
                file_path=str(file_path),
                content_sections=content_sections,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"[SpecLoader] Error processing {file_path}: {e}")
            return None
    
    def extract_spec_info(self, filename: str, doc) -> Optional[Dict[str, str]]:
        """
        Extract specification number, title, and version from filename and document
        """
        spec_info = {}
        
        # Try to extract from filename first
        ts_match = re.search(self.spec_patterns["TS"], filename, re.IGNORECASE)
        tr_match = re.search(self.spec_patterns["TR"], filename, re.IGNORECASE)
        
        if ts_match:
            spec_info["spec_number"] = f"TS {ts_match.group(2)}.{ts_match.group(3)}"
            spec_info["type"] = "Technical Specification"
        elif tr_match:
            spec_info["spec_number"] = f"TR {tr_match.group(2)}.{tr_match.group(3)}"
            spec_info["type"] = "Technical Report"
        else:
            # Fallback: use filename without extension
            spec_info["spec_number"] = filename.replace(".pdf", "")
            spec_info["type"] = "Unknown"
        
        # Extract version
        version_match = re.search(self.spec_patterns["version"], filename)
        if version_match:
            spec_info["version"] = f"V{version_match.group(1)}.{version_match.group(2)}.{version_match.group(3)}"
        else:
            spec_info["version"] = "Unknown"
        
        # Try to extract title from first page
        try:
            first_page = doc[0].get_text()
            title_lines = first_page.split('\n')[:10]  # First 10 lines
            
            # Look for title patterns
            for line in title_lines:
                line_clean = line.strip()
                if len(line_clean) > 20 and not re.match(r'^\d+\.\d+\.\d+', line_clean):
                    if any(word in line_clean.lower() for word in ['radio', 'network', 'protocol', 'interface', 'layer']):
                        spec_info["title"] = line_clean
                        break
            
            if "title" not in spec_info:
                spec_info["title"] = f"3GPP {spec_info['spec_number']}"
                
        except Exception as e:
            logger.warning(f"[SpecLoader] Could not extract title: {e}")
            spec_info["title"] = f"3GPP {spec_info['spec_number']}"
        
        return spec_info
    
    def extract_content_sections(self, doc) -> Dict[str, str]:
        """
        Extract content organized by sections
        """
        sections = {}
        current_section = "introduction"
        current_content = []
        
        for page_num in range(len(doc)):
            try:
                page = doc[page_num]
                text = page.get_text()
                
                # Split into lines and process
                lines = text.split('\n')
                
                for line in lines:
                    line_clean = line.strip()
                    if not line_clean:
                        continue
                    
                    # Check if this is a section header
                    section_match = re.match(r'^(\d+(?:\.\d+)*)\s+(.+)$', line_clean)
                    if section_match and len(section_match.group(2)) < 100:
                        # Save previous section
                        if current_content:
                            sections[current_section] = '\n'.join(current_content)
                        
                        # Start new section
                        current_section = f"{section_match.group(1)} {section_match.group(2)}"
                        current_content = []
                    else:
                        # Add to current section
                        current_content.append(line_clean)
                
            except Exception as e:
                logger.warning(f"[SpecLoader] Error processing page {page_num}: {e}")
                continue
        
        # Save final section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def search_specs(self, query: str, layers: List[str] = None) -> List[Dict[str, any]]:
        """
        Search loaded specifications for relevant content
        """
        results = []
        query_lower = query.lower()
        
        for spec_number, spec_doc in self.loaded_specs.items():
            # Search in title
            title_score = 0
            if any(word in spec_doc.title.lower() for word in query_lower.split()):
                title_score = 2
            
            # Search in sections
            section_matches = []
            for section_name, content in spec_doc.content_sections.items():
                content_lower = content.lower()
                
                # Calculate relevance score
                query_words = query_lower.split()
                word_matches = sum(1 for word in query_words if word in content_lower)
                
                if word_matches > 0:
                    relevance_score = word_matches / len(query_words)
                    
                    # Boost score for layer-specific content
                    if layers:
                        for layer in layers:
                            if layer.lower() in content_lower:
                                relevance_score += 0.5
                    
                    section_matches.append({
                        "section": section_name,
                        "content": content,
                        "relevance": relevance_score
                    })
            
            if section_matches or title_score > 0:
                # Sort sections by relevance
                section_matches.sort(key=lambda x: x["relevance"], reverse=True)
                
                results.append({
                    "spec_number": spec_number,
                    "title": spec_doc.title,
                    "version": spec_doc.version,
                    "title_score": title_score,
                    "section_matches": section_matches[:3],  # Top 3 sections
                    "reference": f"{spec_number} {spec_doc.version}"
                })
        
        # Sort results by relevance
        results.sort(key=lambda x: x["title_score"] + 
                    sum(s["relevance"] for s in x["section_matches"]), reverse=True)
        
        return results[:5]  # Return top 5 results
    
    def get_spec_summary(self, spec_number: str) -> Optional[Dict[str, any]]:
        """
        Get summary information for a specific specification
        """
        if spec_number not in self.loaded_specs:
            return None
        
        spec_doc = self.loaded_specs[spec_number]
        
        return {
            "spec_number": spec_doc.spec_number,
            "title": spec_doc.title,
            "version": spec_doc.version,
            "page_count": spec_doc.metadata.get("page_count", 0),
            "sections": list(spec_doc.content_sections.keys()),
            "file_path": spec_doc.file_path
        }
    
    def download_common_specs(self):
        """
        Helper method to download common 3GPP Rel17 specifications
        This is a placeholder - in practice, you'd implement actual downloading
        """
        common_specs = [
            "TS 38.211 - NR Physical channels and modulation",
            "TS 38.212 - NR Multiplexing and channel coding", 
            "TS 38.213 - NR Physical layer procedures for control",
            "TS 38.214 - NR Physical layer procedures for data",
            "TS 38.215 - NR Physical layer measurements",
            "TS 38.321 - NR MAC protocol specification",
            "TS 38.322 - NR RLC protocol specification",
            "TS 38.323 - NR PDCP protocol specification"
        ]
        
        logger.info("[SpecLoader] To download 3GPP specifications:")
        logger.info("1. Visit https://www.3gpp.org/specifications")
        logger.info("2. Download the following specifications to ./knowledge/specs/:")
        for spec in common_specs:
            logger.info(f"   - {spec}")
