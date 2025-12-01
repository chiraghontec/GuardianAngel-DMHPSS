"""
Simplified Vector Database Service for Guardian Angel
Uses Pinecone for vector storage and retrieval
"""

import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import hashlib
import json

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not available

# Setup logging
logging.basicConfig(level=logging.INFO)

class VectorDatabaseService:
    """Simplified vector database service for Guardian Angel"""
    
    def __init__(self):
        """Initialize the vector database service"""
        self.pinecone_api_key = os.getenv("PINECONE_API_KEY")
        self.index_name = os.getenv("PINECONE_INDEX_NAME", "guardian-angel-dev")
        
        # Initialize Pinecone if available
        self.index = None
        self.pc = None
        
        if self.pinecone_api_key:
            try:
                from pinecone import Pinecone, ServerlessSpec
                self.pc = Pinecone(api_key=self.pinecone_api_key)
                
                # Check if index exists, create if not
                existing_indexes = [index.name for index in self.pc.list_indexes()]
                if self.index_name not in existing_indexes:
                    self.pc.create_index(
                        name=self.index_name,
                        dimension=384,  # Using smaller dimension for all-MiniLM-L6-v2
                        metric="cosine",
                        spec=ServerlessSpec(cloud="aws", region="us-east-1")
                    )
                
                self.index = self.pc.Index(self.index_name)
                logging.info(f"✅ Pinecone vector database connected: {self.index_name}")
                
            except Exception as e:
                logging.warning(f"⚠️ Pinecone initialization failed: {e}")
                self.index = None
        else:
            logging.warning("⚠️ No Pinecone API key found")
        
        # Initialize embedding model (optional)
        self.embedding_model = None
        try:
            from sentence_transformers import SentenceTransformer
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logging.info("✅ Sentence transformer model loaded")
        except ImportError:
            logging.warning("⚠️ sentence-transformers not available, using mock embeddings")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text"""
        if self.embedding_model:
            return self.embedding_model.encode(text).tolist()
        else:
            # Mock embedding for testing
            hash_val = hashlib.md5(text.encode()).hexdigest()
            return [float(int(hash_val[i:i+2], 16)) / 255.0 for i in range(0, min(len(hash_val), 64), 2)][:384]
    
    def store_conversation(self, conversation_id: str, text: str, metadata: Dict[str, Any]) -> bool:
        """Store conversation in vector database"""
        if not self.index:
            logging.warning("Vector database not available, skipping storage")
            return False
        
        try:
            # Generate embedding
            embedding = self._generate_embedding(text)
            
            # Prepare metadata
            enhanced_metadata = {
                **metadata,
                "text": text[:1000],  # Store first 1000 chars
                "timestamp": datetime.now().isoformat(),
                "type": "conversation"
            }
            
            # Store in Pinecone
            self.index.upsert(vectors=[(conversation_id, embedding, enhanced_metadata)])
            logging.info(f"✅ Stored conversation {conversation_id}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error storing conversation: {e}")
            return False
    
    def store_health_data(self, record_id: str, health_data: Dict[str, Any], metadata: Dict[str, Any]) -> bool:
        """Store health data in vector database"""
        if not self.index:
            return False
        
        try:
            # Convert health data to text for embedding
            health_text = json.dumps(health_data)
            embedding = self._generate_embedding(health_text)
            
            # Prepare metadata - flatten complex objects to simple types
            enhanced_metadata = {
                "type": "health_data",
                "timestamp": datetime.now().isoformat(),
                "user_id": health_data.get("user_id", "unknown"),
                "data_type": health_data.get("data_type", "unknown"),
                "date": health_data.get("date", "unknown")
            }
            
            # Add specific health metrics as individual fields
            if health_data.get("data_type") == "sleep":
                enhanced_metadata.update({
                    "sleep_duration": float(health_data.get("sleep_duration", 0)),
                    "sleep_score": int(health_data.get("sleep_score", 0)),
                    "deep_sleep": float(health_data.get("deep_sleep", 0)),
                    "light_sleep": float(health_data.get("light_sleep", 0)),
                    "rem_sleep": float(health_data.get("rem_sleep", 0))
                })
            elif health_data.get("data_type") == "activity":
                enhanced_metadata.update({
                    "steps": int(health_data.get("steps", 0)),
                    "calories": int(health_data.get("calories", 0)),
                    "distance": float(health_data.get("distance", 0)),
                    "active_minutes": int(health_data.get("active_minutes", 0))
                })
            elif health_data.get("data_type") == "heart_rate":
                enhanced_metadata.update({
                    "resting_hr": int(health_data.get("resting_hr", 0)),
                    "max_hr": int(health_data.get("max_hr", 0)),
                    "avg_hr": int(health_data.get("avg_hr", 0)),
                    "hr_variability": int(health_data.get("hr_variability", 0))
                })
            
            # Store the full health data as text in a separate field (for retrieval)
            enhanced_metadata["health_data_json"] = json.dumps(health_data)[:1000]  # Limit to 1000 chars
            
            # Store in Pinecone
            self.index.upsert(vectors=[(record_id, embedding, enhanced_metadata)])
            logging.info(f"✅ Stored health data {record_id}")
            return True
            
        except Exception as e:
            logging.error(f"❌ Error storing health data: {e}")
            return False
    
    def search_similar_conversations(self, query_text: str, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar conversations"""
        if not self.index:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query_text)
            
            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=limit,
                include_metadata=True,
                filter={"type": "conversation"}
            )
            
            # Process results
            similar_conversations = []
            for match in results.matches:
                similar_conversations.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata,
                    "text": match.metadata.get("text", "")
                })
            
            logging.info(f"✅ Found {len(similar_conversations)} similar conversations")
            return similar_conversations
            
        except Exception as e:
            logging.error(f"❌ Error searching conversations: {e}")
            return []
    
    def analyze_health_trends(self, user_id: str, days: int = 30) -> Dict[str, Any]:
        """Analyze health trends for a user"""
        if not self.index:
            return {"error": "Vector database not available"}
        
        try:
            # Search for recent health data
            # Using a generic query since we're filtering by metadata
            query_embedding = self._generate_embedding("health data analysis")
            
            results = self.index.query(
                vector=query_embedding,
                top_k=50,
                include_metadata=True,
                filter={"type": "health_data"}
            )
            
            # Analyze trends (mock analysis for now)
            health_trends = {
                "user_id": user_id,
                "analysis_period_days": days,
                "data_points_found": len(results.matches),
                "trends": {
                    "overall_trend": "stable",
                    "risk_indicators": [],
                    "positive_indicators": ["regular_data_collection"]
                },
                "timestamp": datetime.now().isoformat()
            }
            
            if len(results.matches) > 0:
                health_trends["trends"]["data_availability"] = "good"
            else:
                health_trends["trends"]["data_availability"] = "limited"
            
            logging.info(f"✅ Analyzed health trends for {user_id}")
            return health_trends
            
        except Exception as e:
            logging.error(f"❌ Error analyzing health trends: {e}")
            return {"error": str(e)}
    
    def get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Get user context from vector database"""
        if not self.index:
            return {"error": "Vector database not available"}
        
        try:
            # Search for user's recent data
            query_embedding = self._generate_embedding(f"user context {user_id}")
            
            results = self.index.query(
                vector=query_embedding,
                top_k=10,
                include_metadata=True
            )
            
            context = {
                "user_id": user_id,
                "recent_interactions": len(results.matches),
                "last_activity": None,
                "conversation_patterns": [],
                "health_data_available": False
            }
            
            # Process results to build context
            for match in results.matches:
                metadata = match.metadata
                if metadata.get("type") == "conversation":
                    context["conversation_patterns"].append({
                        "timestamp": metadata.get("timestamp"),
                        "text_preview": metadata.get("text", "")[:100]
                    })
                elif metadata.get("type") == "health_data":
                    context["health_data_available"] = True
            
            if context["conversation_patterns"]:
                context["last_activity"] = context["conversation_patterns"][0]["timestamp"]
            
            logging.info(f"✅ Retrieved context for {user_id}")
            return context
            
        except Exception as e:
            logging.error(f"❌ Error getting user context: {e}")
            return {"error": str(e)}

# Create global instance
vector_db_service = VectorDatabaseService()