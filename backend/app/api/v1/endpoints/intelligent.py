"""
Intelligent prediction endpoints.
Uses AI and weather data to generate smart predictions.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.prediction_service import prediction_service
from app.schemas.prediction import PredictionResponse
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


class IntelligentPredictionRequest(BaseModel):
    """Request schema for intelligent prediction."""
    
    location_id: str = Field(..., max_length=100, description="Unique location ID")
    location_name: str = Field(..., max_length=200, description="Location name")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    disaster_type: str = Field(
        default="flood",
        pattern="^(flood|heatwave|drought|cyclone)$",
        description="Type of disaster to predict"
    )


@router.post("/predict", response_model=PredictionResponse, status_code=201)
async def create_intelligent_prediction(
    request: IntelligentPredictionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create an AI-powered intelligent prediction.
    
    This endpoint:
    1. Fetches real-time weather data
    2. Analyzes risk using our algorithm
    3. Generates AI explanation using Claude
    4. Saves prediction to database
    
    Example request:
```json
    {
      "location_id": "PATNA_001",
      "location_name": "Patna District, Bihar",
      "latitude": 25.5941,
      "longitude": 85.1376,
      "disaster_type": "flood"
    }
```
    
    Returns:
        Prediction with AI-generated explanation
    """
    try:
        prediction = await prediction_service.create_intelligent_prediction(
            db=db,
            location_id=request.location_id,
            location_name=request.location_name,
            latitude=request.latitude,
            longitude=request.longitude,
            disaster_type=request.disaster_type
        )
        
        logger.info(
            "intelligent_prediction_created_via_api",
            prediction_id=prediction.id,
            location=request.location_name
        )
        
        return prediction
        
    except Exception as e:
        logger.error("intelligent_prediction_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create intelligent prediction: {str(e)}"
        )


@router.post("/analyze", response_model=dict)
async def analyze_location(
    request: IntelligentPredictionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze a location without saving prediction.
    
    Useful for:
    - Testing the system
    - Getting quick risk assessment
    - Validating locations
    
    Returns:
        Risk analysis without creating database record
    """
    from app.services.weather_service import weather_service
    
    try:
        # Get weather data
        weather_data = await weather_service.get_current_weather(
            request.latitude,
            request.longitude
        )
        
        # Calculate risk
        from app.services.prediction_service import PredictionService
        risk_assessment = PredictionService._calculate_risk(
            weather_data,
            request.disaster_type
        )
        
        return {
            "location": request.location_name,
            "disaster_type": request.disaster_type,
            "weather": weather_data,
            "risk_assessment": risk_assessment,
            "recommendation": (
                "Send alert immediately" if risk_assessment["risk_score"] >= 70
                else "Monitor closely" if risk_assessment["risk_score"] >= 40
                else "No immediate action needed"
            )
        }
        
    except Exception as e:
        logger.error("location_analysis_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


__all__ = ["router"]