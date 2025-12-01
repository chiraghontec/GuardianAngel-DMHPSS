"""
CSV Health Data Vectorizer for Guardian Angel
Processes CSV health data and converts to vector embeddings for pattern analysis
"""

import pandas as pd
import numpy as np
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import os

# Import our vector components
try:
    from .vector_database_service_simple import vector_db_service
    from ai_agent.pinecone_handler import PineconeHandler
    VECTOR_COMPONENTS_AVAILABLE = True
except ImportError:
    VECTOR_COMPONENTS_AVAILABLE = False

class HealthDataVectorizer:
    """
    Processes CSV health data and creates vector embeddings for pattern analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vector_db = vector_db_service if VECTOR_COMPONENTS_AVAILABLE else None
        self.pinecone_handler = PineconeHandler() if VECTOR_COMPONENTS_AVAILABLE else None
        
        # Upload directories
        self.upload_dir = Path("./uploads/health")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Processed data storage
        self.processed_data_dir = Path("./processed_health_data")
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        
        # Health data schema mapping
        self.health_schema = {
            "heart_rate": ["heart_rate", "hr", "heartrate", "pulse"],
            "steps": ["steps", "step_count", "daily_steps", "walking_steps"],
            "sleep_hours": ["sleep", "sleep_hours", "sleep_duration", "sleep_time"],
            "calories": ["calories", "calories_burned", "active_calories", "total_calories"],
            "distance": ["distance", "walking_distance", "total_distance", "km_walked"],
            "active_minutes": ["active_minutes", "exercise_minutes", "workout_time"],
            "stress_level": ["stress", "stress_level", "stress_score"],
            "mood": ["mood", "mood_score", "emotional_state"],
            "weight": ["weight", "body_weight", "mass"],
            "blood_pressure_systolic": ["systolic", "bp_sys", "blood_pressure_sys"],
            "blood_pressure_diastolic": ["diastolic", "bp_dia", "blood_pressure_dia"],
            "oxygen_saturation": ["spo2", "oxygen", "oxygen_saturation", "blood_oxygen"]
        }
        
        self.logger.info("Health Data Vectorizer initialized")
    
    def process_csv_file(self, file_path: str, user_id: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process CSV file and create vector embeddings
        
        Args:
            file_path: Path to CSV file
            user_id: User identifier
            metadata: Additional metadata about the file
            
        Returns:
            Processing results with statistics and embeddings info
        """
        try:
            # Load and validate CSV
            df = pd.read_csv(file_path)
            self.logger.info(f"Loaded CSV with {len(df)} rows and {len(df.columns)} columns")
            
            # Normalize column names and map to standard schema
            normalized_df = self._normalize_csv_structure(df)
            
            # Extract health records
            health_records = self._extract_health_records(normalized_df, user_id)
            
            # Create vector embeddings
            vectorized_records = self._create_vector_embeddings(health_records, user_id)
            
            # Store in vector database
            storage_results = self._store_in_vector_db(vectorized_records, user_id)
            
            # Generate analysis and insights
            analysis = self._analyze_health_patterns(health_records, vectorized_records)
            
            # Save processed data
            processed_file = self._save_processed_data(health_records, vectorized_records, analysis, user_id)
            
            # Compile results
            results = {
                "user_id": user_id,
                "processing_timestamp": datetime.now().isoformat(),
                "original_file": file_path,
                "processed_file": str(processed_file),
                "statistics": {
                    "total_records": len(health_records),
                    "date_range": self._get_date_range(health_records),
                    "metrics_detected": list(set(self._extract_detected_metrics(health_records))),
                    "vector_embeddings_created": len(vectorized_records),
                    "stored_in_vector_db": storage_results.get("success_count", 0)
                },
                "analysis_summary": analysis.get("summary", {}),
                "vector_storage": storage_results,
                "metadata": metadata or {}
            }
            
            self.logger.info(f"Successfully processed CSV for user {user_id}: {results['statistics']}")
            return results
            
        except Exception as e:
            self.logger.error(f"Error processing CSV file: {e}")
            return {
                "user_id": user_id,
                "error": str(e),
                "processing_timestamp": datetime.now().isoformat()
            }
    
    def _normalize_csv_structure(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize CSV column names and structure"""
        # Create a copy for processing
        normalized_df = df.copy()
        
        # Normalize column names (lowercase, remove spaces/special chars)
        normalized_df.columns = [col.lower().replace(' ', '_').replace('-', '_').replace('.', '_') 
                                for col in normalized_df.columns]
        
        # Map columns to standard health schema
        column_mapping = {}
        for standard_metric, possible_names in self.health_schema.items():
            for col in normalized_df.columns:
                if any(name in col for name in possible_names):
                    column_mapping[col] = standard_metric
                    break
        
        # Rename columns to standard names
        normalized_df = normalized_df.rename(columns=column_mapping)
        
        # Ensure we have a date column
        date_columns = ['date', 'timestamp', 'time', 'datetime', 'day']
        date_col = None
        for col in normalized_df.columns:
            if any(date_name in col for date_name in date_columns):
                date_col = col
                break
        
        if date_col and date_col != 'date':
            normalized_df = normalized_df.rename(columns={date_col: 'date'})
        elif 'date' not in normalized_df.columns:
            # Generate date range if no date column
            normalized_df['date'] = pd.date_range(
                start=datetime.now() - timedelta(days=len(normalized_df)), 
                periods=len(normalized_df)
            )
        
        # Parse date column
        try:
            normalized_df['date'] = pd.to_datetime(normalized_df['date'])
        except:
            self.logger.warning("Could not parse date column, using generated dates")
            normalized_df['date'] = pd.date_range(
                start=datetime.now() - timedelta(days=len(normalized_df)), 
                periods=len(normalized_df)
            )
        
        return normalized_df
    
    def _extract_health_records(self, df: pd.DataFrame, user_id: str) -> List[Dict[str, Any]]:
        """Extract health records from normalized DataFrame"""
        health_records = []
        
        for index, row in df.iterrows():
            record = {
                "user_id": user_id,
                "date": row['date'].isoformat() if pd.notna(row['date']) else datetime.now().isoformat(),
                "record_id": f"{user_id}_{index}_{row['date'].strftime('%Y%m%d') if pd.notna(row['date']) else 'unknown'}"
            }
            
            # Extract health metrics
            for metric in self.health_schema.keys():
                if metric in row and pd.notna(row[metric]):
                    try:
                        # Convert to appropriate type
                        value = float(row[metric]) if isinstance(row[metric], (int, float, str)) else row[metric]
                        record[metric] = value
                    except:
                        record[metric] = str(row[metric])
            
            # Add any additional columns not in standard schema
            for col, value in row.items():
                if col not in ['date'] and col not in self.health_schema.keys() and pd.notna(value):
                    record[f"custom_{col}"] = value
            
            health_records.append(record)
        
        return health_records
    
    def _create_vector_embeddings(self, health_records: List[Dict], user_id: str) -> List[Dict[str, Any]]:
        """Create vector embeddings from health records"""
        vectorized_records = []
        
        if not self.vector_db:
            self.logger.warning("Vector database not available, creating mock embeddings")
            
        for record in health_records:
            try:
                # Create text representation for embedding
                health_text = self._health_record_to_text(record)
                
                # Generate embedding
                if self.vector_db:
                    embedding = self.vector_db.create_embedding(health_text)
                else:
                    # Mock embedding for testing
                    embedding = np.random.randn(384).tolist()
                
                vectorized_record = {
                    "record_id": record["record_id"],
                    "user_id": record["user_id"],
                    "date": record["date"],
                    "health_data": {k: v for k, v in record.items() if k not in ["record_id", "user_id", "date"]},
                    "text_representation": health_text,
                    "vector_embedding": embedding,
                    "embedding_timestamp": datetime.now().isoformat()
                }
                
                vectorized_records.append(vectorized_record)
                
            except Exception as e:
                self.logger.error(f"Error creating embedding for record {record.get('record_id', 'unknown')}: {e}")
        
        return vectorized_records
    
    def _health_record_to_text(self, record: Dict[str, Any]) -> str:
        """Convert health record to text for embedding"""
        text_parts = []
        
        # Add date context
        if "date" in record:
            text_parts.append(f"Date: {record['date']}")
        
        # Add health metrics
        for key, value in record.items():
            if key not in ["record_id", "user_id", "date"] and value is not None:
                if isinstance(value, (int, float)):
                    text_parts.append(f"{key}: {value}")
                else:
                    text_parts.append(f"{key}: {str(value)}")
        
        return " ".join(text_parts)
    
    def _store_in_vector_db(self, vectorized_records: List[Dict], user_id: str) -> Dict[str, Any]:
        """Store vectorized health records in vector database"""
        storage_results = {
            "success_count": 0,
            "error_count": 0,
            "errors": []
        }
        
        if not self.vector_db:
            self.logger.warning("Vector database not available, skipping storage")
            return storage_results
        
        for record in vectorized_records:
            try:
                success = self.vector_db.store_health_data(
                    user_id=record["user_id"],
                    health_data=record["health_data"],
                    timestamp=datetime.fromisoformat(record["date"].replace('Z', '+00:00'))
                )
                
                if success:
                    storage_results["success_count"] += 1
                else:
                    storage_results["error_count"] += 1
                    storage_results["errors"].append(f"Failed to store record {record['record_id']}")
                    
            except Exception as e:
                storage_results["error_count"] += 1
                storage_results["errors"].append(f"Error storing {record['record_id']}: {str(e)}")
        
        return storage_results
    
    def _analyze_health_patterns(self, health_records: List[Dict], vectorized_records: List[Dict]) -> Dict[str, Any]:
        """Analyze health patterns from processed data"""
        analysis = {
            "summary": {},
            "patterns": {},
            "correlations": {},
            "trends": {},
            "insights": []
        }
        
        if not health_records:
            return analysis
        
        try:
            # Create DataFrame for analysis
            df = pd.DataFrame(health_records)
            
            # Basic statistics
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            analysis["summary"] = {
                "total_records": len(health_records),
                "date_range": self._get_date_range(health_records),
                "metrics_tracked": len(numeric_columns),
                "average_values": df[numeric_columns].mean().to_dict(),
                "value_ranges": {
                    col: {"min": df[col].min(), "max": df[col].max()} 
                    for col in numeric_columns
                }
            }
            
            # Detect trends
            if len(df) > 1:
                analysis["trends"] = self._detect_trends(df, numeric_columns)
            
            # Detect patterns
            analysis["patterns"] = self._detect_health_patterns(df)
            
            # Generate insights
            analysis["insights"] = self._generate_health_insights(analysis)
            
        except Exception as e:
            self.logger.error(f"Error in health pattern analysis: {e}")
            analysis["error"] = str(e)
        
        return analysis
    
    def _detect_trends(self, df: pd.DataFrame, numeric_columns: List[str]) -> Dict[str, Any]:
        """Detect trends in health metrics"""
        trends = {}
        
        for col in numeric_columns:
            if col in df.columns and len(df[col].dropna()) > 1:
                values = df[col].dropna()
                
                # Simple trend detection
                if len(values) >= 2:
                    slope = (values.iloc[-1] - values.iloc[0]) / len(values)
                    
                    if slope > 0.1:
                        trend = "increasing"
                    elif slope < -0.1:
                        trend = "decreasing"
                    else:
                        trend = "stable"
                    
                    trends[col] = {
                        "trend": trend,
                        "slope": slope,
                        "start_value": values.iloc[0],
                        "end_value": values.iloc[-1]
                    }
        
        return trends
    
    def _detect_health_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect health patterns"""
        patterns = {
            "weekly_patterns": {},
            "anomalies": [],
            "correlations": {}
        }
        
        try:
            # Add day of week for pattern analysis
            if 'date' in df.columns:
                df['day_of_week'] = pd.to_datetime(df['date']).dt.day_name()
                
                # Analyze weekly patterns for numeric columns
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    if col in df.columns:
                        weekly_avg = df.groupby('day_of_week')[col].mean()
                        patterns["weekly_patterns"][col] = weekly_avg.to_dict()
            
            # Simple correlation analysis
            numeric_df = df.select_dtypes(include=[np.number])
            if len(numeric_df.columns) > 1:
                corr_matrix = numeric_df.corr()
                # Find strong correlations (>0.7 or <-0.7)
                strong_correlations = {}
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.7:
                            pair = f"{corr_matrix.columns[i]}_vs_{corr_matrix.columns[j]}"
                            strong_correlations[pair] = corr_val
                
                patterns["correlations"] = strong_correlations
        
        except Exception as e:
            self.logger.error(f"Error detecting patterns: {e}")
        
        return patterns
    
    def _generate_health_insights(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate health insights from analysis"""
        insights = []
        
        try:
            summary = analysis.get("summary", {})
            trends = analysis.get("trends", {})
            patterns = analysis.get("patterns", {})
            
            # Generate insights based on trends
            for metric, trend_info in trends.items():
                if trend_info["trend"] == "increasing":
                    insights.append(f"{metric.replace('_', ' ').title()} shows an increasing trend")
                elif trend_info["trend"] == "decreasing":
                    insights.append(f"{metric.replace('_', ' ').title()} shows a decreasing trend")
            
            # Generate insights from correlations
            correlations = patterns.get("correlations", {})
            for pair, corr_val in correlations.items():
                if corr_val > 0.7:
                    insights.append(f"Strong positive correlation found between {pair.replace('_vs_', ' and ').replace('_', ' ')}")
                elif corr_val < -0.7:
                    insights.append(f"Strong negative correlation found between {pair.replace('_vs_', ' and ').replace('_', ' ')}")
            
            # Add general insights
            if summary.get("total_records", 0) > 30:
                insights.append("Sufficient data available for reliable pattern analysis")
            
        except Exception as e:
            self.logger.error(f"Error generating insights: {e}")
        
        return insights
    
    def _get_date_range(self, health_records: List[Dict]) -> Dict[str, str]:
        """Get date range from health records"""
        if not health_records:
            return {"start": "unknown", "end": "unknown"}
        
        dates = [record.get("date") for record in health_records if record.get("date")]
        if dates:
            return {
                "start": min(dates),
                "end": max(dates),
                "duration_days": len(set(dates))
            }
        
        return {"start": "unknown", "end": "unknown"}
    
    def _extract_detected_metrics(self, health_records: List[Dict]) -> List[str]:
        """Extract list of detected health metrics"""
        all_metrics = set()
        for record in health_records:
            for key in record.keys():
                if key not in ["record_id", "user_id", "date"]:
                    all_metrics.add(key)
        return list(all_metrics)
    
    def _save_processed_data(self, health_records: List[Dict], vectorized_records: List[Dict], 
                           analysis: Dict[str, Any], user_id: str) -> Path:
        """Save processed data to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"processed_health_{user_id}_{timestamp}.json"
        file_path = self.processed_data_dir / filename
        
        processed_data = {
            "user_id": user_id,
            "processing_timestamp": datetime.now().isoformat(),
            "health_records": health_records,
            "vectorized_records": vectorized_records,
            "analysis": analysis,
            "statistics": {
                "total_records": len(health_records),
                "vectorized_records": len(vectorized_records),
                "metrics_count": len(self._extract_detected_metrics(health_records))
            }
        }
        
        with open(file_path, 'w') as f:
            json.dump(processed_data, f, indent=2, default=str)
        
        return file_path

# Singleton instance
health_data_vectorizer = HealthDataVectorizer()