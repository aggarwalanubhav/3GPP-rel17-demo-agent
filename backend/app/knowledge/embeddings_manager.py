import os
import chromadb
from sentence_transformers import SentenceTransformer
from loguru import logger
from typing import List, Dict, Optional
import numpy as np
from app.knowledge.spec_loader import SpecLoader
import pandas as pd

class SpecEmbeddingsManager:
    def __init__(self, vector_db_path: str = "./knowledge/vector_db"):
        self.vector_db_path = vector_db_path
        os.makedirs(vector_db_path, exist_ok=True)
        
        try:
            self.client = chromadb.PersistentClient(path=vector_db_path)
            self.collection = self.client.get_or_create_collection(
                name="3gpp_specs",
                metadata={"description": "3GPP Release 17 specifications"}
            )
        except Exception as e:
            logger.error(f"[EmbeddingsManager] Failed to initialize ChromaDB: {e}")
            self.client = chromadb.Client()
            self.collection = self.client.create_collection("3gpp_specs")
        
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.spec_loader = SpecLoader()
        
    def load_and_embed_specs(self, specs_directory: str = "./knowledge/specs"):
        """
        Load specifications and create embeddings
        """
        logger.info(f"[EmbeddingsManager] Loading and embedding specifications")
        
        # Load specifications
        specs = self.spec_loader.load_all_specs()
        
        if not specs:
            logger.warning("[EmbeddingsManager] No specifications found to embed")
            return
        
        # Create embeddings for each section
        documents = []
        metadatas = []
        ids = []
        
        for spec_number, spec_doc in specs.items():
            for section_name, content in spec_doc.content_sections.items():
                if len(content.strip()) < 50:  # Skip very short sections
                    continue
                
                # Split long sections into chunks
                chunks = self.split_content(content, max_length=1000)
                
                for i, chunk in enumerate(chunks):
                    doc_id = f"{spec_number}_{section_name}_{i}".replace(" ", "_").replace(".", "_")
                    
                    documents.append(chunk)
                    metadatas.append({
                        "spec_number": spec_number,
                        "title": spec_doc.title,
                        "version": spec_doc.version,
                        "section": section_name,
                        "chunk_index": i,
                        "layer": self.determine_layer(chunk),
                        "content_type": self.determine_content_type(chunk)
                    })
                    ids.append(doc_id)
        
        if documents:
            # Add to vector database
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"[EmbeddingsManager] Added {len(documents)} document chunks to vector database")
        else:
            logger.warning("[EmbeddingsManager] No content to embed")
    
    def split_content(self, content: str, max_length: int = 1000) -> List[str]:
        """
        Split content into chunks for better embedding
        """
        if len(content) <= max_length:
            return [content]
        
        # Split by sentences/paragraphs first
        sentences = content.replace('\n\n', '\n').split('\n')
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk + sentence) <= max_length:
                current_chunk += sentence + "\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + "\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def determine_layer(self, content: str) -> str:
        """
        Determine protocol layer based on content
        """
        content_lower = content.lower()
        
        l1_keywords = ["physical", "phy", "channel", "modulation", "coding", "rf", "antenna"]
        l2_keywords = ["mac", "rlc", "pdcp", "logical channel", "transport channel"]
        l3_keywords = ["rrc", "nas", "mobility", "handover", "connection"]
        
        l1_score = sum(1 for keyword in l1_keywords if keyword in content_lower)
        l2_score = sum(1 for keyword in l2_keywords if keyword in content_lower)
        l3_score = sum(1 for keyword in l3_keywords if keyword in content_lower)
        
        if l1_score >= l2_score and l1_score >= l3_score:
            return "L1"
        elif l2_score >= l3_score:
            return "L2"
        else:
            return "L3"
    
    def determine_content_type(self, content: str) -> str:
        """
        Determine type of content (procedure, parameter, formula, etc.)
        """
        content_lower = content.lower()
        
        if any(word in content_lower for word in ["procedure", "process", "step", "shall"]):
            return "procedure"
        elif any(word in content_lower for word in ["parameter", "value", "range", "unit"]):
            return "parameter"
        elif any(word in content_lower for word in ["formula", "equation", "calculate", "=", "db", "hz"]):
            return "formula"
        elif any(word in content_lower for word in ["table", "figure", "example"]):
            return "reference"
        else:
            return "general"
    
    def semantic_search(self, query: str, layers: List[str] = None, 
                       top_k: int = 5, relevance_threshold: float = 0.75) -> List[Dict[str, any]]:
        """
        Search specifications using semantic similarity
        """
        logger.info(f"[EmbeddingsManager] Searching for: {query}")
        
        try:
            # Build query filters
            where_filters = {}
            if layers:
                where_filters["layer"] = {"$in": layers}
            
            # Perform semantic search
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k * 2,  # Get more results for filtering
                where=where_filters if where_filters else None
            )
            
            if not results["documents"] or not results["documents"][0]:
                logger.warning("[EmbeddingsManager] No results found")
                return []
            
            # Process and format results
            formatted_results = []
            for i, (doc, metadata) in enumerate(zip(results["documents"][0], results["metadatas"][0])):
                # Calculate a simple relevance score (ChromaDB doesn't return scores by default)
                # In practice, you might want to use a more sophisticated scoring method
                formatted_results.append({
                    "spec_number": metadata["spec_number"],
                    "title": metadata["title"],
                    "version": metadata["version"],
                    "section": metadata["section"],
                    "content": doc,
                    "layer": metadata["layer"],
                    "content_type": metadata["content_type"],
                    "reference": f"{metadata['spec_number']} v{metadata['version']} - {metadata['section']}",
                    "relevance": 1.0 - (i * 0.1)  # Simple decreasing relevance
                })
            
            # Filter by relevance threshold
            filtered_results = [r for r in formatted_results if r["relevance"] >= relevance_threshold]
            
            return filtered_results[:top_k]
            
        except Exception as e:
            logger.error(f"[EmbeddingsManager] Search failed: {e}")
            return []
    
    def get_collection_stats(self) -> Dict[str, any]:
        """
        Get statistics about the vector database
        """
        try:
            count = self.collection.count()
            
            # Get sample metadata to analyze distribution
            sample_results = self.collection.get(limit=min(count, 100))
            
            layer_distribution = {}
            content_type_distribution = {}
            
            if sample_results["metadatas"]:
                for metadata in sample_results["metadatas"]:
                    layer = metadata.get("layer", "Unknown")
                    content_type = metadata.get("content_type", "Unknown")
                    
                    layer_distribution[layer] = layer_distribution.get(layer, 0) + 1
                    content_type_distribution[content_type] = content_type_distribution.get(content_type, 0) + 1
            
            return {
                "total_chunks": count,
                "layer_distribution": layer_distribution,
                "content_type_distribution": content_type_distribution,
                "collection_name": self.collection.name
            }
            
        except Exception as e:
            logger.error(f"[EmbeddingsManager] Failed to get stats: {e}")
            return {"error": str(e)}
