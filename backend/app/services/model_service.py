import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Union
from datetime import datetime
import logging
from pathlib import Path
import json
from sklearn.base import BaseEstimator
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor

from ..core.config import get_settings
from ..core.logging import get_logger
from ..models.schemas import CarPredictionRequest, PredictionResult
from .model_manager import model_manager, ModelManager

settings = get_settings()

class ModelService:
    """Enhanced service for loading and using the trained car price prediction model with persistence"""
    
    def __init__(self, model_manager_instance: Optional[ModelManager] = None):
        self.logger = get_logger(__name__)
        self.model: Optional[BaseEstimator] = None
        self.preprocessor: Optional[Any] = None
        self.feature_columns: Optional[List[str]] = None
        self.model_metadata: Optional[Dict[str, Any]] = None
        self.label_encoders: Optional[Dict[str, LabelEncoder]] = None
        self.scaler: Optional[StandardScaler] = None
        self.model_version: str = "1.0.0"
        self.is_loaded: bool = False
        self.load_timestamp: Optional[datetime] = None
        self.current_version: Optional[str] = None
        self.model_manager = model_manager_instance or model_manager
        
    async def load_model(self, version: Optional[str] = None) -> bool:
        """Load the trained model and preprocessors using model manager"""
        try:
            self.logger.info("Loading car price prediction model...")
            
            # Try to load from model manager first
            success, model_data = self.model_manager.load_model(version)
            
            if success:
                # Load components from model manager
                self.model = model_data.get('model')
                self.preprocessor = model_data.get('preprocessor')
                self.feature_columns = model_data.get('feature_columns')
                self.model_metadata = model_data.get('metadata')
                self.label_encoders = model_data.get('label_encoders')
                self.scaler = model_data.get('scaler')
                self.current_version = model_data.get('version')
                self.model_version = self.current_version or "1.0.0"
                
                self.is_loaded = True
                self.load_timestamp = datetime.utcnow()
                self.logger.info(f"Model version {self.current_version} loaded successfully via model manager")
                return True
            
            # Fallback to legacy loading method
            self.logger.warning("Model manager failed, attempting legacy loading...")
            return await self._load_model_legacy()
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {str(e)}")
            self.is_loaded = False
            return False
    
    async def _load_model_legacy(self) -> bool:
        """Legacy model loading method for backward compatibility"""
        try:
            # Check if model files exist
            model_dir = Path(settings.MODEL_PATH)
            if not model_dir.exists():
                self.logger.error(f"Model directory not found: {model_dir}")
                return False
            
            model_file = model_dir / settings.MODEL_FILENAME
            if not model_file.exists():
                self.logger.error(f"Model file not found: {model_file}")
                return False
            
            # Load the main model
            self.model = joblib.load(model_file)
            self.logger.info(f"Model loaded successfully: {type(self.model).__name__}")
            
            # Load preprocessor if exists
            preprocessor_file = model_dir / "preprocessor.joblib"
            if preprocessor_file.exists():
                self.preprocessor = joblib.load(preprocessor_file)
                self.logger.info("Preprocessor loaded successfully")
            
            # Load feature columns
            features_file = model_dir / "feature_columns.json"
            if features_file.exists():
                with open(features_file, 'r') as f:
                    self.feature_columns = json.load(f)
                self.logger.info(f"Feature columns loaded: {len(self.feature_columns)} features")
            else:
                # Try alternative feature names file
                alt_features_file = model_dir / "json" / "feature_names.json"
                if alt_features_file.exists():
                    with open(alt_features_file, 'r') as f:
                        feature_data = json.load(f)
                        self.feature_columns = feature_data.get('feature_names', [])
                    self.logger.info(f"Feature columns loaded from alternative file: {len(self.feature_columns)} features")
                else:
                    self.logger.warning("No feature columns file found - using default preprocessing")
            
            # Load model metadata
            metadata_file = model_dir / "model_metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    self.model_metadata = json.load(f)
                self.model_version = self.model_metadata.get('version', '1.0.0')
                self.logger.info(f"Model metadata loaded, version: {self.model_version}")
            
            # Load label encoders
            encoders_file = model_dir / "label_encoders.joblib"
            if encoders_file.exists():
                self.label_encoders = joblib.load(encoders_file)
                self.logger.info("Label encoders loaded successfully")
            
            # Load scaler
            scaler_file = model_dir / "scaler.joblib"
            if scaler_file.exists():
                self.scaler = joblib.load(scaler_file)
                self.logger.info("Feature scaler loaded successfully")
            
            self.is_loaded = True
            self.load_timestamp = datetime.utcnow()
            self.current_version = "legacy"
            self.logger.info("Model service initialized successfully (legacy mode)")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load model in legacy mode: {str(e)}")
            self.is_loaded = False
            return False
    
    def _extract_engine_features(self, engine_str: Optional[str]) -> Tuple[float, float]:
        """Extract horsepower and displacement from engine string"""
        if not engine_str:
            return 0.0, 0.0
        
        try:
            # Extract displacement (e.g., "2.5L" -> 2.5)
            displacement = 0.0
            if 'L' in engine_str:
                disp_part = engine_str.split('L')[0]
                displacement = float(disp_part.strip())
            
            # Extract horsepower (e.g., "203.0HP" -> 203.0)
            horsepower = 0.0
            if 'HP' in engine_str:
                hp_part = engine_str.split('HP')[0]
                # Find the last number before HP
                hp_str = hp_part.split()[-1] if ' ' in hp_part else hp_part
                horsepower = float(hp_str)
            
            return horsepower, displacement
            
        except (ValueError, IndexError) as e:
            self.logger.warning(f"Failed to parse engine string '{engine_str}': {e}")
            return 0.0, 0.0
    
    def _create_derived_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create derived features from the input data"""
        df = df.copy()
        
        # Car age
        current_year = datetime.now().year
        df['car_age'] = current_year - df['model_year']
        
        # Luxury brand indicator
        luxury_brands = ['BMW', 'Mercedes-Benz', 'Audi', 'Lexus', 'Acura', 
                        'Infiniti', 'Cadillac', 'Lincoln', 'Porsche', 'Jaguar']
        df['is_luxury'] = df['brand'].isin(luxury_brands).astype(int)
        
        # Mileage per year
        df['mileage_per_year'] = df['milage'] / (df['car_age'] + 1)  # +1 to avoid division by zero
        
        # High mileage indicator
        df['high_mileage'] = (df['milage'] > 100000).astype(int)
        
        # Power per liter (if engine data available)
        if 'horsepower' in df.columns and 'displacement' in df.columns:
            df['power_per_liter'] = np.where(
                df['displacement'] > 0, 
                df['horsepower'] / df['displacement'], 
                0
            )
        
        return df
    
    def _add_advanced_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add advanced features that the model expects"""
        try:
            # Brand popularity (simplified mapping)
            brand_popularity_map = {
                'Toyota': 0.9, 'Honda': 0.85, 'Ford': 0.8, 'Chevrolet': 0.75,
                'Nissan': 0.7, 'BMW': 0.65, 'Mercedes-Benz': 0.6, 'Audi': 0.55,
                'Volkswagen': 0.5, 'Hyundai': 0.45, 'Kia': 0.4
            }
            df['brand_popularity'] = df['brand'].map(brand_popularity_map).fillna(0.3)
            
            # Model popularity (simplified)
            df['model_popularity'] = df['brand_popularity'] * 0.8  # Approximate
            
            # Brand depreciation rate
            depreciation_map = {
                'Toyota': 0.1, 'Honda': 0.12, 'BMW': 0.2, 'Mercedes-Benz': 0.22,
                'Audi': 0.18, 'Ford': 0.15, 'Chevrolet': 0.16
            }
            df['brand_depreciation_rate'] = df['brand'].map(depreciation_map).fillna(0.15)
            
            # Luxury brand indicator
            luxury_brands = ['BMW', 'Mercedes-Benz', 'Audi', 'Lexus', 'Acura', 'Infiniti']
            df['is_luxury'] = df['brand'].isin(luxury_brands).astype(int)
            
            # Economy brand indicator
            economy_brands = ['Toyota', 'Honda', 'Nissan', 'Hyundai', 'Kia']
            df['is_economy'] = df['brand'].isin(economy_brands).astype(int)
            
            # American brand indicator
            american_brands = ['Ford', 'Chevrolet', 'Dodge', 'Chrysler', 'Cadillac', 'Buick']
            df['is_american'] = df['brand'].isin(american_brands).astype(int)
            
            # Age and mileage categories
            if 'car_age' in df.columns:
                df['age_category'] = pd.cut(df['car_age'], bins=[0, 3, 7, 15, 100], labels=[0, 1, 2, 3]).astype(float)
            
            if 'milage' in df.columns:
                df['mileage_category'] = pd.cut(df['milage'], bins=[0, 30000, 60000, 100000, 500000], labels=[0, 1, 2, 3]).astype(float)
            
            # Usage intensity
            if 'mileage_per_year' in df.columns:
                df['usage_intensity'] = pd.cut(df['mileage_per_year'], bins=[0, 10000, 15000, 25000, 100000], labels=[0, 1, 2, 3]).astype(float)
            
            # Target encoded features (simplified approximations)
            df['brand_target_encoded'] = df['brand_popularity'] * 50000  # Rough approximation
            df['model_target_encoded'] = df['model_popularity'] * 45000  # Rough approximation
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error adding advanced features: {e}")
            return df
    
    def _apply_fallback_encoding(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply fallback encoding when preprocessors are not available"""
        try:
            # Simple one-hot encoding for categorical features
            # Map frontend values to model expected values
            fuel_type_mapping = {
                'Petrol': 'Gasoline',
                'Diesel': 'Diesel', 
                'Electric': 'Electric',
                'Hybrid': 'Hybrid'
            }
            
            transmission_mapping = {
                'Manual': 'M/T',
                'Automatic': 'A/T',  # Note: model might expect A/T instead of Automatic
                'CVT': 'CVT'
            }
            
            # Map fuel_type values
            if 'fuel_type' in df.columns:
                df['fuel_type'] = df['fuel_type'].map(fuel_type_mapping).fillna(df['fuel_type'])
            
            # Map transmission values  
            if 'transmission' in df.columns:
                df['transmission'] = df['transmission'].map(transmission_mapping).fillna(df['transmission'])
            
            # Create one-hot encoded features based on model expectations
            categorical_features = {
                'fuel_type': ['Electric', 'Flex Fuel E85', 'Gasoline', 'Hybrid', 'Other'],
                'transmission': ['CVT', 'M/T', 'Other'],
                'accident': ['None reported', 'Unknown'],
                'clean_title': ['Yes']
            }
            
            for feature, categories in categorical_features.items():
                if feature in df.columns:
                    for category in categories:
                        col_name = f"{feature}_{category}"
                        df[col_name] = (df[feature] == category).astype(int)
            
            # Add basic derived features if missing
            if 'car_age' not in df.columns:
                current_year = datetime.now().year
                df['car_age'] = current_year - df['model_year']
            
            if 'mileage_per_year' not in df.columns and 'car_age' in df.columns:
                df['mileage_per_year'] = np.where(
                    df['car_age'] > 0, 
                    df['milage'] / df['car_age'], 
                    df['milage']
                )
            
            # Add complex derived features that the model expects
            self._add_advanced_features(df)
            
            # Add placeholder values for missing features
            if self.feature_columns:
                for col in self.feature_columns:
                    if col not in df.columns:
                        df[col] = 0
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error in fallback encoding: {e}")
            return df
    
    def _preprocess_input(self, request: CarPredictionRequest) -> pd.DataFrame:
        """Preprocess input data for prediction"""
        try:
            # Convert request to dictionary
            data = {
                'brand': request.brand,
                'model': request.model,
                'model_year': request.model_year,
                'milage': request.milage,
                'fuel_type': request.fuel_type.value,
                'engine': request.engine,
                'transmission': request.transmission.value,
                'ext_col': request.ext_col,
                'int_col': request.int_col,
                'accident': request.accident.value,
                'clean_title': request.clean_title.value
            }
            
            # Create DataFrame
            df = pd.DataFrame([data])
            
            # Extract engine features
            horsepower, displacement = self._extract_engine_features(request.engine)
            df['horsepower'] = horsepower
            df['displacement'] = displacement
            
            # Create derived features
            df = self._create_derived_features(df)
            
            # Handle missing values
            df['ext_col'] = df['ext_col'].fillna('Unknown')
            df['int_col'] = df['int_col'].fillna('Unknown')
            
            # Apply label encoding if available, otherwise use simple encoding
            if self.label_encoders:
                categorical_columns = ['brand', 'model', 'fuel_type', 'transmission', 
                                     'ext_col', 'int_col', 'accident', 'clean_title']
                
                for col in categorical_columns:
                    if col in df.columns and col in self.label_encoders:
                        encoder = self.label_encoders[col]
                        try:
                            # Handle unseen categories
                            df[col] = df[col].map(
                                lambda x: encoder.transform([x])[0] 
                                if x in encoder.classes_ 
                                else encoder.transform([encoder.classes_[0]])[0]
                            )
                        except Exception as e:
                            self.logger.warning(f"Error encoding {col}: {e}")
                            df[col] = 0  # Default value
            else:
                # Fallback: Simple one-hot encoding for categorical features
                self.logger.warning("No label encoders found, using fallback preprocessing")
                df = self._apply_fallback_encoding(df)
            
            # Ensure we have the right columns in the right order
            if self.feature_columns:
                # Add missing columns with default values
                for col in self.feature_columns:
                    if col not in df.columns:
                        df[col] = 0
                
                # Select and reorder columns
                df = df[self.feature_columns]
            
            # Apply scaling if available
            if self.scaler:
                df_scaled = pd.DataFrame(
                    self.scaler.transform(df),
                    columns=df.columns,
                    index=df.index
                )
                return df_scaled
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error preprocessing input: {str(e)}")
            raise ValueError(f"Failed to preprocess input data: {str(e)}")
    
    async def predict(self, request: CarPredictionRequest) -> PredictionResult:
        """Make a price prediction for a single car"""
        if not self.is_loaded or self.model is None:
            raise RuntimeError("Model not loaded. Please load the model first.")
        
        try:
            # Preprocess input
            processed_data = self._preprocess_input(request)
            
            # Make prediction
            prediction = self.model.predict(processed_data)[0]
            
            # Ensure prediction is positive
            prediction = max(0, float(prediction))
            
            # Calculate confidence interval (if model supports it)
            confidence_interval = None
            if hasattr(self.model, 'predict_proba') or hasattr(self.model, 'predict_std'):
                try:
                    # For ensemble models, we can estimate uncertainty
                    if hasattr(self.model, 'estimators_'):
                        # Get predictions from all estimators
                        predictions = []
                        for estimator in self.model.estimators_:
                            pred = estimator.predict(processed_data)[0]
                            predictions.append(max(0, pred))
                        
                        # Calculate confidence interval
                        predictions = np.array(predictions)
                        std = np.std(predictions)
                        confidence_interval = {
                            'lower': float(prediction - 1.96 * std),
                            'upper': float(prediction + 1.96 * std)
                        }
                except Exception as e:
                    self.logger.warning(f"Could not calculate confidence interval: {e}")
            
            # Create result
            result = PredictionResult(
                predicted_price=prediction,
                confidence_interval=confidence_interval,
                model_version=self.model_version,
                prediction_timestamp=datetime.utcnow()
            )
            
            self.logger.info(f"Prediction made: ${prediction:.2f}")
            return result
            
        except Exception as e:
            self.logger.error(f"Prediction failed: {str(e)}")
            raise RuntimeError(f"Prediction failed: {str(e)}")
    
    async def predict_batch(self, requests: List[CarPredictionRequest]) -> List[PredictionResult]:
        """Make predictions for multiple cars"""
        if not self.is_loaded or self.model is None:
            raise RuntimeError("Model not loaded. Please load the model first.")
        
        results = []
        for request in requests:
            try:
                result = await self.predict(request)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Batch prediction failed for one item: {str(e)}")
                # Create a failed result
                failed_result = PredictionResult(
                    predicted_price=0.0,
                    confidence_interval=None,
                    model_version=self.model_version,
                    prediction_timestamp=datetime.utcnow()
                )
                results.append(failed_result)
        
        return results
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        if not self.is_loaded:
            return {'status': 'not_loaded'}
        
        info = {
            'status': 'loaded',
            'model_type': type(self.model).__name__ if self.model else 'Unknown',
            'model_version': self.model_version,
            'current_version': self.current_version,
            'load_timestamp': self.load_timestamp.isoformat() if self.load_timestamp else None,
            'feature_count': len(self.feature_columns) if self.feature_columns else 0,
            'has_preprocessor': self.preprocessor is not None,
            'has_scaler': self.scaler is not None,
            'has_encoders': self.label_encoders is not None
        }
        
        if self.model_metadata:
            info.update(self.model_metadata)
        
        # Add model-specific information
        if hasattr(self.model, 'n_estimators'):
            info["n_estimators"] = self.model.n_estimators
        
        if hasattr(self.model, 'feature_importances_'):
            if self.feature_columns:
                feature_importance = dict(zip(
                    self.feature_columns,
                    self.model.feature_importances_
                ))
                # Get top 10 most important features
                top_features = sorted(
                    feature_importance.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:10]
                info["top_features"] = top_features
        
        # Add version management info
        info["available_versions"] = self.model_manager.list_versions()
        info["storage_info"] = self.model_manager.get_storage_info()
        
        return info
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform a health check on the model service"""
        try:
            if not self.is_loaded:
                return {
                    'status': 'unhealthy',
                    'message': 'Model not loaded',
                    'last_check': datetime.utcnow(),
                    'response_time_ms': None
                }
            
            # Test prediction with dummy data
            start_time = datetime.utcnow()
            
            dummy_request = CarPredictionRequest(
                brand="Toyota",
                model="Camry",
                model_year=2020,
                milage=50000,
                fuel_type="Gasoline",
                engine="2.5L 203.0HP",
                transmission="A/T",
                ext_col="White",
                int_col="Black",
                accident="None reported",
                clean_title="Yes"
            )
            
            await self.predict(dummy_request)
            
            end_time = datetime.utcnow()
            response_time = (end_time - start_time).total_seconds() * 1000
            
            return {
                'status': 'healthy',
                'message': 'Model is working correctly',
                'last_check': end_time,
                'response_time_ms': response_time
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Health check failed: {str(e)}',
                'last_check': datetime.utcnow(),
                'response_time_ms': None
            }
    
    def save_model(
        self,
        model: BaseEstimator,
        version: str,
        performance_metrics: Dict[str, float],
        description: str = "",
        set_as_active: bool = True
    ) -> bool:
        """Save a new model version"""
        try:
            preprocessors = {}
            if self.preprocessor:
                preprocessors['preprocessor'] = self.preprocessor
            if self.label_encoders:
                preprocessors['label_encoders'] = self.label_encoders
            if self.scaler:
                preprocessors['scaler'] = self.scaler
            
            success = self.model_manager.save_model(
                model=model,
                version=version,
                performance_metrics=performance_metrics,
                preprocessors=preprocessors,
                feature_columns=self.feature_columns,
                metadata=self.model_metadata,
                description=description,
                set_as_active=set_as_active
            )
            
            if success and set_as_active:
                # Reload the service with the new model
                import asyncio
                asyncio.create_task(self.load_model(version))
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to save model: {e}")
            return False
    
    async def reload_model(self, version: Optional[str] = None) -> bool:
        """Reload the model, optionally with a specific version"""
        try:
            await self.cleanup()
            return await self.load_model(version)
        except Exception as e:
            self.logger.error(f"Failed to reload model: {e}")
            return False
    
    def switch_version(self, version: str) -> bool:
        """Switch to a different model version"""
        try:
            if self.model_manager.set_active_version(version):
                import asyncio
                return asyncio.run(self.reload_model(version))
            return False
        except Exception as e:
            self.logger.error(f"Failed to switch to version {version}: {e}")
            return False
    
    def get_version_info(self, version: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get information about a specific version"""
        target_version = version or self.current_version
        if target_version:
            return self.model_manager.get_version_info(target_version)
        return None
    
    def list_versions(self) -> List[Dict[str, Any]]:
        """List all available model versions"""
        return self.model_manager.list_versions()
    
    def delete_version(self, version: str, force: bool = False) -> bool:
        """Delete a model version"""
        return self.model_manager.delete_version(version, force)
    
    def backup_current_version(self) -> bool:
        """Create a backup of the current version"""
        if self.current_version:
            return self.model_manager.backup_version(self.current_version)
        return False
    
    def cleanup_old_versions(self, keep_count: int = 5) -> int:
        """Clean up old model versions"""
        return self.model_manager.cleanup_old_versions(keep_count)
    
    async def cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up model service...")
        self.model = None
        self.preprocessor = None
        self.feature_columns = None
        self.model_metadata = None
        self.label_encoders = None
        self.scaler = None
        self.is_loaded = False
        self.load_timestamp = None
        self.current_version = None
        self.logger.info("Model service cleanup completed")

# Global model service instance
model_service = ModelService()

def get_model_service() -> ModelService:
    """Get the global model service instance"""
    return model_service