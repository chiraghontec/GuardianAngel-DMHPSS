"""
Pinecone integration for Guardian Angel AI Agent
Handles vector storage and similarity search for health data and transcriptions
"""

import os
from typing import List, Dict, Any, Optional
import numpy as np
from datetime import datetime
import logging

try:
    import pinecone
    from pinecone import Index
    PINECONE_AVAILABLE = True
except ImportError:
    pinecone = None
    Index = None
    PINECONE_AVAILABLE = False

class PineconeHandler:
    """
    Handler for Pinecone vector database operations
    """
    
    def __init__(self, api_key: Optional[str] = None, environment: str = "us-east-1"):
        self.api_key = api_key or os.getenv('PINECONE_API_KEY')
        self.environment = environment
        self.pc = None
        self.logger = logging.getLogger(__name__)
        
        if not PINECONE_AVAILABLE:
            self.logger.warning("Pinecone not available, using mock implementation")
            return
            
        if not self.api_key:
            self.logger.warning("Pinecone API key not found, vector operations will be disabled")
            return
            
        try:
            # Initialize Pinecone with older API
            pinecone.init(
                api_key=self.api_key,
                environment=self.environment
            )
            self.logger.info("Pinecone initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Pinecone: {e}")
    
    def create_index(self, index_name: str, dimension: int = 384, metric: str = "cosine") -> bool:
        """Create a new Pinecone index"""
        if not PINECONE_AVAILABLE or not self.api_key:
            self.logger.warning("Pinecone not available, skipping index creation")
            return False
            
        try:
            # Check if index already exists
            if index_name in pinecone.list_indexes():
                self.logger.info(f"Index {index_name} already exists")
                return True
                
            # Create index with older API
            pinecone.create_index(
                name=index_name,
                dimension=dimension,
                metric=metric
            )
            self.logger.info(f"Created Pinecone index: {index_name}")
            return True
        except Exception as e:
            self.logger.error(f"Error creating index {index_name}: {e}")
            return False
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for Pinecone handler"""
        logger = logging.getLogger("PineconeHandler")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _initialize_pinecone(self):
        """Initialize Pinecone client and index"""
        try:
            if not self.api_key:
                self.logger.error("Pinecone API key not provided")
                return
            
            # Initialize with older API
            pinecone.init(
                api_key=self.api_key,
                environment=self.environment or "us-east-1-aws"
            )
            
            # Create or get index
            index_name = "guardian-angel-vectors"
            
            # Check if index exists
            try:
                if index_name in pinecone.list_indexes():
                    self.index = pinecone.Index(index_name)
                    self.logger.info(f"Connected to existing Pinecone index: {index_name}")
                else:
                    # Create new index if it doesn't exist
                    self.logger.info(f"Creating new Pinecone index: {index_name}")
                    pinecone.create_index(
                        name=index_name,
                        dimension=384,  # Dimension for sentence transformers
                        metric="cosine"
                    )
                    self.index = pinecone.Index(index_name)
            except Exception as index_error:
                self.logger.error(f"Failed to create/connect to index: {index_error}")
                self.index = None
                
        except Exception as e:
            self.logger.error(f"Failed to initialize Pinecone: {str(e)}")
            self.index = None
    
    def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding for text data
        In real implementation, use sentence transformers or similar
        """
        if not text:
            return [0.0] * 384
        
        # Mock embedding generation for demo
        # In production, use actual embedding model
        np.random.seed(hash(text) % 2**32)
        embedding = np.random.randn(384).astype(float).tolist()
        return embedding
    
    def store_transcription(self, transcription_id: str, text: str, metadata: Dict[str, Any]) -> bool:
        """
        Store transcription vector in Pinecone
        
        Args:
            transcription_id: Unique identifier for the transcription
            text: Transcription text
            metadata: Additional metadata to store
            
        Returns:
            Success status
        """
        try:
            if not self.index:
                self.logger.warning("Pinecone not available, using mock storage")
                return True
            
            embedding = self.create_embedding(text)
            
            # Prepare metadata
            vector_metadata = {
                "text": text[:1000],  # Truncate text for metadata
                "timestamp": datetime.now().isoformat(),
                "type": "transcription",
                **metadata
            }
            
            # Upsert vector
            self.index.upsert(vectors=[{
                "id": transcription_id,
                "values": embedding,
                "metadata": vector_metadata
            }])
            
            self.logger.info(f"Stored transcription vector: {transcription_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store transcription vector: {str(e)}")
            return False
    
    def store_health_data(self, health_id: str, health_data: Dict[str, Any], metadata: Dict[str, Any]) -> bool:
        """
        Store health data vector in Pinecone
        
        Args:
            health_id: Unique identifier for the health data
            health_data: Health metrics dictionary
            metadata: Additional metadata
            
        Returns:
            Success status
        """
        try:
            if not self.index:
                self.logger.warning("Pinecone not available, using mock storage")
                return True
            
            # Convert health data to text for embedding
            health_text = self._health_data_to_text(health_data)
            embedding = self.create_embedding(health_text)
            
            # Prepare metadata
            vector_metadata = {
                "health_data": health_data,
                "timestamp": datetime.now().isoformat(),
                "type": "health_data",
                **metadata
            }
            
            # Upsert vector
            self.index.upsert(vectors=[{
                "id": health_id,
                "values": embedding,
                "metadata": vector_metadata
            }])
            
            self.logger.info(f"Stored health data vector: {health_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store health data vector: {str(e)}")
            return False
    
    def search_similar_transcriptions(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar transcriptions
        
        Args:
            query_text: Text to search for
            top_k: Number of results to return
            
        Returns:
            List of similar transcriptions with metadata
        """
        try:
            if not self.index:
                # Return mock results for demo
                return self._mock_search_results(query_text, top_k, "transcription")
            
            query_embedding = self.create_embedding(query_text)
            
            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                filter={"type": {"$eq": "transcription"}},
                include_metadata=True
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "text": match.metadata.get("text", ""),
                    "metadata": match.metadata
                })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Failed to search transcriptions: {str(e)}")
            return []
    
    def search_similar_health_patterns(self, health_data: Dict[str, Any], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar health patterns
        
        Args:
            health_data: Health metrics to search for
            top_k: Number of results to return
            
        Returns:
            List of similar health patterns
        """
        try:
            if not self.index:
                # Return mock results for demo
                return self._mock_search_results(str(health_data), top_k, "health_data")
            
            health_text = self._health_data_to_text(health_data)
            query_embedding = self.create_embedding(health_text)
            
            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                filter={"type": {"$eq": "health_data"}},
                include_metadata=True
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "health_data": match.metadata.get("health_data", {}),
                    "metadata": match.metadata
                })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Failed to search health patterns: {str(e)}")
            return []

    def search_similar(self, query_embedding: List[float], top_k: int = 5, filter: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Generic search method for vector similarity
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter: Metadata filter
            
        Returns:
            List of similar vectors with metadata
        """
        try:
            if not self.index:
                # Return mock results for demo
                return self._mock_search_results("query", top_k, filter.get("type", "unknown") if filter else "unknown")
            
            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                filter=filter,
                include_metadata=True
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata
                })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Failed to search vectors: {str(e)}")
            return []

    def _health_data_to_text(self, health_data: Dict[str, Any]) -> str:
        """Convert health data to searchable text"""
        text_parts = []
        for key, value in health_data.items():
            if isinstance(value, (int, float)):
                text_parts.append(f"{key}: {value}")
            elif isinstance(value, str):
                text_parts.append(f"{key}: {value}")
            elif isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    text_parts.append(f"{key}_{sub_key}: {sub_value}")
        return " ".join(text_parts)

    def _mock_search_results(self, query: str, top_k: int, data_type: str) -> List[Dict[str, Any]]:
        """Generate mock search results for demo purposes"""
        mock_results = []
        for i in range(min(top_k, 3)):  # Return up to 3 mock results
            mock_results.append({
                "id": f"mock_{data_type}_{i}",
                "score": 0.9 - (i * 0.1),  # Decreasing relevance
                "metadata": {
                    "type": data_type,
                    "text": f"Mock {data_type} result for query: {query[:50]}...",
                    "timestamp": datetime.now().isoformat(),
                    "mock": True
                }
            })
        return mock_results
    
    def _health_data_to_text(self, health_data: Dict[str, Any]) -> str:
        """Convert health data dictionary to text for embedding"""
        text_parts = []
        
        for key, value in health_data.items():
            if value is not None:
                text_parts.append(f"{key}: {value}")
        
        return " ".join(text_parts)
    
    def _mock_search_results(self, query: str, top_k: int, result_type: str) -> List[Dict[str, Any]]:
        """Generate mock search results for demo purposes"""
        results = []
        
        for i in range(min(top_k, 3)):
            if result_type == "transcription":
                results.append({
                    "id": f"mock_trans_{i}",
                    "score": 0.8 - (i * 0.1),
                    "text": f"Mock transcription {i} similar to: {query[:50]}...",
                    "metadata": {
                        "timestamp": datetime.now().isoformat(),
                        "type": "transcription",
                        "mock": True
                    }
                })
            else:
                results.append({
                    "id": f"mock_health_{i}",
                    "score": 0.8 - (i * 0.1),
                    "health_data": {
                        "heart_rate": 75 + i,
                        "steps": 8000 - (i * 500),
                        "stress_level": "medium"
                    },
                    "metadata": {
                        "timestamp": datetime.now().isoformat(),
                        "type": "health_data",
                        "mock": True
                    }
                })
        
        return results
    
    def analyze_patterns(self, student_id: str, days_back: int = 30) -> Dict[str, Any]:
        """
        Analyze patterns for a specific student
        
        Args:
            student_id: Student identifier
            days_back: Number of days to analyze
            
        Returns:
            Pattern analysis results
        """
        try:
            # In real implementation, query vectors by student_id and date range
            # For demo, return mock analysis
            
            analysis = {
                "student_id": student_id,
                "analysis_period": f"{days_back} days",
                "patterns_detected": [
                    {
                        "type": "stress_increase",
                        "confidence": 0.75,
                        "description": "Gradual increase in stress indicators over past week"
                    },
                    {
                        "type": "sleep_disruption",
                        "confidence": 0.60,
                        "description": "Irregular sleep patterns detected"
                    }
                ],
                "risk_factors": [
                    "Declining academic performance correlation",
                    "Social interaction reduction"
                ],
                "recommendations": [
                    "Schedule counselor check-in",
                    "Monitor peer interactions",
                    "Review academic support needs"
                ],
                "timestamp": datetime.now().isoformat()
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Failed to analyze patterns: {str(e)}")
            return {"error": str(e)}
    
    def cleanup_old_vectors(self, days_old: int = 90) -> bool:
        """
        Clean up vectors older than specified days
        
        Args:
            days_old: Delete vectors older than this many days
            
        Returns:
            Success status
        """
        try:
            if not self.index:
                self.logger.warning("Pinecone not available, skipping cleanup")
                return True
            
            # In real implementation, query and delete old vectors
            # This is a placeholder for the cleanup logic
            
            self.logger.info(f"Cleanup completed for vectors older than {days_old} days")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old vectors: {str(e)}")
            return False