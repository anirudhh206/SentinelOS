"""
ML Service using REAL historical India flood data.
Trained on actual flood incidents from 2015-2024.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler
import joblib
import os
from typing import Dict

from app.core.logging import get_logger
from app.services.data_loader import RealFloodDataLoader
from app.services.ml_service_real import real_ml_service

logger = get_logger(__name__)


class RealDataMLService:
    """ML service trained on real historical India flood data."""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = [
            'rainfall_intensity', 'duration_hours', 'soil_saturation',
            'drainage_capacity', 'elevation', 'slope', 'upstream_area',
            'antecedent_rain_7d', 'temperature', 'humidity', 'pressure', 'wind_speed'
        ]
        
        model_path = "models/real_flood_model.pkl"
        scaler_path = "models/real_scaler.pkl"
        
        if os.path.exists(model_path) and os.path.exists(scaler_path):
            try:
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                self.is_trained = True
                logger.info("real_data_model_loaded")
            except Exception as e:
                logger.error("model_load_failed", error=str(e))
                self._train_on_real_data()
        else:
            self._train_on_real_data()
    
    def _train_on_real_data(self):
        """Train model on real historical flood data from India."""
        logger.info("training_on_real_india_flood_data")
        
        # Load real data
        df = RealFloodDataLoader.load_india_flood_data()
        
        # Prepare features and target
        X = df[self.feature_names].values
        y = df['severity'].values
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Gradient Boosting (performs better on real data)
        self.model = GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=4,
            min_samples_split=10,
            min_samples_leaf=5,
            subsample=0.8,
            random_state=42
        )
        
        logger.info("training_model", samples=len(X_train))
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_pred = self.model.predict(X_train_scaled)
        test_pred = self.model.predict(X_test_scaled)
        
        train_r2 = r2_score(y_train, train_pred)
        test_r2 = r2_score(y_test, test_pred)
        test_mae = mean_absolute_error(y_test, test_pred)
        test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
        
        # Feature importance
        importance = dict(zip(self.feature_names, self.model.feature_importances_))
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:3]
        
        logger.info(
            "real_data_model_trained",
            train_r2=round(train_r2, 3),
            test_r2=round(test_r2, 3),
            test_mae=round(test_mae, 2),
            test_rmse=round(test_rmse, 2),
            samples_train=len(X_train),
            samples_test=len(X_test),
            top_feature=top_features[0][0]
        )
        
        # Save model
        os.makedirs("models", exist_ok=True)
        joblib.dump(self.model, "models/real_flood_model.pkl")
        joblib.dump(self.scaler, "models/real_scaler.pkl")
        
        self.is_trained = True
    
    def predict_risk(
        self,
        rainfall_intensity: float,
        duration_hours: float,
        soil_saturation: float,
        drainage_capacity: float,
        elevation: float,
        slope: float = 2.0,
        upstream_area: float = 50.0,
        antecedent_rain_7d: float = 20.0,
        temperature: float = 25.0,
        humidity: float = 70.0,
        pressure: float = 1013.0,
        wind_speed: float = 15.0
    ) -> Dict:
        """
        Predict flood severity using model trained on real India flood data.
        
        Returns:
            Risk prediction with score, confidence, and level
        """
        if not self.is_trained:
            logger.error("model_not_trained")
            return self._fallback()
        
        try:
            # Prepare features in correct order
            features = np.array([[
                rainfall_intensity,
                duration_hours,
                soil_saturation,
                drainage_capacity,
                elevation,
                slope,
                upstream_area,
                antecedent_rain_7d,
                temperature,
                humidity,
                pressure,
                wind_speed
            ]])
            
            # Scale and predict
            features_scaled = self.scaler.transform(features)
            risk_score = self.model.predict(features_scaled)[0]
            risk_score = np.clip(risk_score, 0, 100)
            
            # Calculate confidence from model estimators
            if hasattr(self.model, 'estimators_'):
                predictions = np.array([
                    estimator.predict(features_scaled)[0]
                    for estimator in self.model.estimators_.ravel()
                ])
                variance = np.var(predictions)
                confidence = max(0.65, min(0.95, 1.0 - (variance / 150)))
            else:
                confidence = 0.80
            
            # Determine risk level (based on real incident thresholds)
            if risk_score >= 90:
                risk_level = "CRITICAL"  # Like 2018 Kerala floods
            elif risk_score >= 75:
                risk_level = "HIGH"      # Like 2020 Hyderabad floods
            elif risk_score >= 60:
                risk_level = "MEDIUM"    # Like 2022 Bangalore floods
            else:
                risk_level = "LOW"
            
            logger.info(
                "real_data_prediction",
                risk_score=round(risk_score, 1),
                confidence=round(confidence, 2),
                risk_level=risk_level
            )
            
            return {
                "risk_score": round(risk_score, 1),
                "confidence": round(confidence, 2),
                "risk_level": risk_level,
                "model": "GradientBoosting_RealData",
                "data_source": "India_Floods_2015-2024"
            }
            
        except Exception as e:
            logger.error("prediction_failed", error=str(e))
            return self._fallback()
    
    def _fallback(self) -> Dict:
        return {
            "risk_score": 50.0,
            "confidence": 0.5,
            "risk_level": "MEDIUM",
            "model": "fallback"
        }


# Singleton
real_ml_service = RealDataMLService()

__all__ = ["RealDataMLService", "real_ml_service"]