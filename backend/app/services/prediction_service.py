"""
Prediction Service - Business logic for creating intelligent predictions.
"""
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.repositories.prediction_repo import PredictionRepository
from app.schemas.prediction import PredictionCreate
from app.services.ai_service import ai_service
from app.services.weather_service import weather_service

logger = get_logger(__name__)


class PredictionService:
    """Service for intelligent prediction creation."""
    
    @staticmethod
    async def create_intelligent_prediction(
        db: AsyncSession,
        location_id: str,
        location_name: str,
        latitude: float,
        longitude: float,
        disaster_type: str = "flood"
    ):
        """
        Create an intelligent prediction with AI-generated explanation.
        
        This method:
        1. Fetches weather data
        2. Calculates risk score
        3. Generates AI explanation
        4. Saves prediction to database
        
        Args:
            db: Database session
            location_id: Unique location identifier
            location_name: Human-readable location name
            latitude: Location latitude
            longitude: Location longitude
            disaster_type: Type of disaster to predict
            
        Returns:
            Created prediction
        """
        logger.info(
            "creating_intelligent_prediction",
            location=location_name,
            disaster_type=disaster_type
        )
        
        # Step 1: Fetch weather data
        weather_data = await weather_service.get_current_weather(latitude, longitude)
        
        # Step 2: Calculate risk score (simplified algorithm for now)
        risk_assessment = PredictionService._calculate_risk(
            weather_data, 
            disaster_type
        )
        
        # Step 3: Generate AI explanation
        explanation = await ai_service.generate_risk_explanation(
            risk_score=risk_assessment["risk_score"],
            confidence=risk_assessment["confidence"],
            disaster_type=disaster_type,
            location_name=location_name,
            weather_data=weather_data,
            historical_context=None  # TODO: Add historical data
        )
        
        # Step 4: Determine event time estimate
        lead_time_hours = PredictionService._estimate_lead_time(
            risk_assessment["risk_score"],
            disaster_type
        )
        event_time = datetime.utcnow() + timedelta(hours=lead_time_hours)
        
        # Step 5: Create prediction object
        prediction_data = PredictionCreate(
            location_id=location_id,
            location_name=location_name,
            latitude=latitude,
            longitude=longitude,
            disaster_type=disaster_type,
            risk_score=risk_assessment["risk_score"],
            confidence=risk_assessment["confidence"],
            risk_level=risk_assessment["risk_level"],
            prediction_time=datetime.utcnow(),
            event_time_estimate=event_time,
            lead_time_hours=lead_time_hours,
            explanation=explanation,
            data_sources="openweather,claude_ai",
            data_quality_score=risk_assessment["data_quality"]
        )
        
        # Step 6: Save to database
        prediction = await PredictionRepository.create(db, prediction_data)
        
        logger.info(
            "intelligent_prediction_created",
            prediction_id=prediction.id,
            risk_score=prediction.risk_score,
            confidence=prediction.confidence
        )
        
        return prediction
    
    @staticmethod
    def _calculate_risk(weather_data: Optional[dict], disaster_type: str) -> dict:
        """
        Calculate risk score based on weather data.
        
        This is a simplified algorithm. In production, this would use:
        - Machine learning models (LSTM)
        - Historical flood data
        - River level sensors
        - Satellite imagery analysis
        
        Args:
            weather_data: Current weather data
            disaster_type: Type of disaster
            
        Returns:
            Dict with risk_score, confidence, risk_level, data_quality
        """
        if not weather_data:
            return {
                "risk_score": 50.0,
                "confidence": 0.3,
                "risk_level": "MEDIUM",
                "data_quality": 0.3
            }
        
        risk_score = 0.0
        confidence = 0.7
        data_quality = 0.8 if not weather_data.get("_mock") else 0.5
        
        if disaster_type == "flood":
            # Rainfall contribution
            rainfall_1h = weather_data.get("rainfall_1h", 0)
            rainfall_3h = weather_data.get("rainfall_3h", 0)
            
            if rainfall_3h > 50:  # Heavy rain
                risk_score += 40
                confidence = 0.85
            elif rainfall_3h > 20:  # Moderate rain
                risk_score += 25
            elif rainfall_1h > 10:
                risk_score += 15
            
            # Humidity contribution
            humidity = weather_data.get("humidity", 0)
            if humidity > 85:
                risk_score += 15
            elif humidity > 70:
                risk_score += 8
            
            # Pressure contribution (low pressure = more rain likely)
            pressure = weather_data.get("pressure", 1013)
            if pressure < 1000:
                risk_score += 20
                confidence = 0.9
            elif pressure < 1010:
                risk_score += 10
            
            # Temperature (affects evaporation)
            temp = weather_data.get("temperature", 25)
            if temp > 30:
                risk_score += 5
        
        elif disaster_type == "heatwave":
            temp = weather_data.get("temperature", 25)
            humidity = weather_data.get("humidity", 50)
            
            if temp > 40:
                risk_score += 60
                confidence = 0.95
            elif temp > 35:
                risk_score += 40
            elif temp > 30:
                risk_score += 20
            
            # High humidity makes heat feel worse
            if humidity > 70:
                risk_score += 15
        
        # Cap risk score at 100
        risk_score = min(risk_score, 100.0)
        
        # Determine risk level
        if risk_score >= 90:
            risk_level = "CRITICAL"
        elif risk_score >= 70:
            risk_level = "HIGH"
        elif risk_score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "risk_score": round(risk_score, 1),
            "confidence": confidence,
            "risk_level": risk_level,
            "data_quality": data_quality
        }
    
    @staticmethod
    def _estimate_lead_time(risk_score: float, disaster_type: str) -> float:
        """
        Estimate lead time in hours before disaster occurs.
        
        Args:
            risk_score: Calculated risk score
            disaster_type: Type of disaster
            
        Returns:
            Estimated hours until event
        """
        if disaster_type == "flood":
            # Higher risk = sooner event (inverse relationship)
            if risk_score >= 90:
                return 6.0  # Critical - 6 hours
            elif risk_score >= 70:
                return 18.0  # High - 18 hours
            elif risk_score >= 40:
                return 48.0  # Medium - 2 days
            else:
                return 72.0  # Low - 3 days
        
        elif disaster_type == "heatwave":
            if risk_score >= 90:
                return 12.0
            elif risk_score >= 70:
                return 24.0
            else:
                return 48.0
        
        return 24.0  # Default


# Singleton instance
prediction_service = PredictionService()


__all__ = ["PredictionService", "prediction_service"]