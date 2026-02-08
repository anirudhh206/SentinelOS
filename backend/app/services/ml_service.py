"""
Machine Learning Service - Regression-based risk prediction.
Uses Random Forest Regression for disaster risk assessment.
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import joblib
import os
from typing import Dict, Tuple

from app.core.logging import get_logger

logger = get_logger(__name__)


class MLPredictionService:
    """ML-based prediction service using regression models."""
    
    def __init__(self):
        """Initialize ML service with pre-trained model or create new one."""
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Try to load pre-trained model
        model_path = "models/flood_model.pkl"
        scaler_path = "models/scaler.pkl"
        
        if os.path.exists(model_path) and os.path.exists(scaler_path):
            try:
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                self.is_trained = True
                logger.info("ml_model_loaded", path=model_path)
            except Exception as e:
                logger.error("ml_model_load_failed", error=str(e))
                self._create_default_model()
        else:
            self._create_default_model()
    
    def _create_default_model(self):
        """Create and train a default model with synthetic data."""
        logger.info("creating_default_ml_model")
        
        # Random Forest is good for this because:
        # 1. Handles non-linear relationships
        # 2. Resistant to overfitting
        # 3. Works well with limited data
        # 4. Provides feature importance
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        # Train on synthetic historical data
        # In production, replace with real historical disaster data
        X_train, y_train = self._generate_training_data()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        self.model.fit(X_scaled, y_train)
        self.is_trained = True
        
        # Save model
        os.makedirs("models", exist_ok=True)
        joblib.dump(self.model, "models/flood_model.pkl")
        joblib.dump(self.scaler, "models/scaler.pkl")
        
        logger.info("default_ml_model_created_and_saved")
    
    def _generate_training_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate synthetic training data based on domain knowledge.
        
        In production, replace this with real historical data:
        - Past weather conditions
        - Actual disaster occurrences
        - Severity levels
        - Impact data
        
        Features:
        0: temperature (°C)
        1: humidity (%)
        2: rainfall_1h (mm)
        3: rainfall_3h (mm)
        4: pressure (hPa)
        5: wind_speed (m/s)
        6: elevation (m)
        
        Target: risk_score (0-100)
        """
        np.random.seed(42)
        n_samples = 1000
        
        # Generate realistic weather patterns
        temperature = np.random.normal(28, 8, n_samples)
        humidity = np.random.normal(70, 20, n_samples)
        rainfall_1h = np.random.exponential(5, n_samples)
        rainfall_3h = np.random.exponential(15, n_samples)
        pressure = np.random.normal(1010, 15, n_samples)
        wind_speed = np.random.exponential(5, n_samples)
        elevation = np.random.uniform(0, 500, n_samples)
        
        # Stack features
        X = np.column_stack([
            temperature,
            humidity,
            rainfall_1h,
            rainfall_3h,
            pressure,
            wind_speed,
            elevation
        ])
        
        # Calculate risk scores based on domain knowledge
        # This mimics real-world relationships
        risk_scores = np.zeros(n_samples)
        
        for i in range(n_samples):
            score = 0.0
            
            # Rainfall impact (most important for floods)
            if rainfall_3h[i] > 50:
                score += 40
            elif rainfall_3h[i] > 20:
                score += 25
            elif rainfall_1h[i] > 10:
                score += 15
            
            # Humidity impact
            if humidity[i] > 85:
                score += 15
            elif humidity[i] > 70:
                score += 8
            
            # Low pressure (indicates storm systems)
            if pressure[i] < 1000:
                score += 20
            elif pressure[i] < 1010:
                score += 10
            
            # Temperature (affects evaporation)
            if temperature[i] > 30:
                score += 5
            
            # Wind speed
            if wind_speed[i] > 15:
                score += 10
            elif wind_speed[i] > 8:
                score += 5
            
            # Elevation (lower = more flood risk)
            if elevation[i] < 50:
                score += 10
            elif elevation[i] < 100:
                score += 5
            
            # Add some noise to make it realistic
            score += np.random.normal(0, 5)
            
            # Cap at 0-100
            risk_scores[i] = np.clip(score, 0, 100)
        
        return X, risk_scores
    
    def predict_risk(
        self,
        temperature: float,
        humidity: float,
        rainfall_1h: float,
        rainfall_3h: float,
        pressure: float,
        wind_speed: float,
        elevation: float = 100.0
    ) -> Dict:
        """
        Predict flood risk using ML model.
        
        Args:
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            rainfall_1h: Rainfall in last 1 hour (mm)
            rainfall_3h: Rainfall in last 3 hours (mm)
            pressure: Atmospheric pressure (hPa)
            wind_speed: Wind speed (m/s)
            elevation: Location elevation in meters
            
        Returns:
            Dict with risk_score, confidence, risk_level, feature_importance
        """
        if not self.is_trained:
            logger.warning("ml_model_not_trained_using_fallback")
            return self._fallback_prediction(temperature, humidity, rainfall_3h, pressure)
        
        try:
            # Prepare features
            features = np.array([[
                temperature,
                humidity,
                rainfall_1h,
                rainfall_3h,
                pressure,
                wind_speed,
                elevation
            ]])
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Predict
            risk_score = self.model.predict(features_scaled)[0]
            
            # Get prediction confidence based on model variance
            # Random Forest provides individual tree predictions
            tree_predictions = np.array([
                tree.predict(features_scaled)[0] 
                for tree in self.model.estimators_
            ])
            
            # Calculate confidence based on prediction variance
            variance = np.var(tree_predictions)
            confidence = max(0.5, min(0.95, 1.0 - (variance / 100)))
            
            # Determine risk level
            risk_score = np.clip(risk_score, 0, 100)
            if risk_score >= 90:
                risk_level = "CRITICAL"
            elif risk_score >= 70:
                risk_level = "HIGH"
            elif risk_score >= 40:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"
            
            # Feature importance (which factors matter most)
            feature_names = [
                "temperature", "humidity", "rainfall_1h", "rainfall_3h",
                "pressure", "wind_speed", "elevation"
            ]
            importance = dict(zip(feature_names, self.model.feature_importances_))
            
            logger.info(
                "ml_prediction_made",
                risk_score=round(risk_score, 1),
                confidence=round(confidence, 2),
                risk_level=risk_level
            )
            
            return {
                "risk_score": round(risk_score, 1),
                "confidence": round(confidence, 2),
                "risk_level": risk_level,
                "feature_importance": importance,
                "model": "RandomForestRegressor",
                "model_trained": True
            }
            
        except Exception as e:
            logger.error("ml_prediction_failed", error=str(e))
            return self._fallback_prediction(temperature, humidity, rainfall_3h, pressure)
    
    def _fallback_prediction(
        self,
        temperature: float,
        humidity: float,
        rainfall_3h: float,
        pressure: float
    ) -> Dict:
        """Fallback to rule-based prediction if ML fails."""
        risk_score = 0.0
        
        if rainfall_3h > 50:
            risk_score += 40
        elif rainfall_3h > 20:
            risk_score += 25
        
        if humidity > 85:
            risk_score += 15
        elif humidity > 70:
            risk_score += 8
        
        if pressure < 1000:
            risk_score += 20
        elif pressure < 1010:
            risk_score += 10
        
        risk_score = min(risk_score, 100)
        
        if risk_score >= 70:
            risk_level = "HIGH"
        elif risk_score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "risk_score": round(risk_score, 1),
            "confidence": 0.6,
            "risk_level": risk_level,
            "feature_importance": {},
            "model": "rule_based_fallback",
            "model_trained": False
        }


# Singleton instance
ml_service = MLPredictionService()


__all__ = ["MLPredictionService", "ml_service"]