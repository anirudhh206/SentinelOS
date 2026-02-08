"""
AI Service - Claude API integration for risk analysis and explanations.
"""
from typing import Optional
import json

from anthropic import AsyncAnthropic

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class AIService:
    """Service for AI-powered risk analysis using Claude."""
    
    def __init__(self):
        """Initialize AI service with Anthropic client."""
        if not settings.ANTHROPIC_API_KEY:
            logger.warning("anthropic_api_key_not_configured")
            self.client = None
        else:
            self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    async def generate_risk_explanation(
        self,
        risk_score: float,
        confidence: float,
        disaster_type: str,
        location_name: str,
        weather_data: Optional[dict] = None,
        historical_context: Optional[str] = None
    ) -> str:
        """
        Generate human-readable risk explanation using Claude.
        
        Args:
            risk_score: Risk score (0-100)
            confidence: Prediction confidence (0-1)
            disaster_type: Type of disaster (flood, heatwave, etc.)
            location_name: Location name
            weather_data: Optional weather data
            historical_context: Optional historical context
            
        Returns:
            Human-readable explanation
        """
        if not self.client:
            # Fallback to template-based explanation if no API key
            return self._generate_template_explanation(
                risk_score, disaster_type, location_name
            )
        
        try:
            # Build context for Claude
            context = self._build_context(
                risk_score,
                confidence,
                disaster_type,
                location_name,
                weather_data,
                historical_context
            )
            
            # Call Claude API
            message = await self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": context
                    }
                ]
            )
            
            # Extract explanation
            explanation = message.content[0].text
            
            logger.info(
                "ai_explanation_generated",
                location=location_name,
                risk_score=risk_score,
                tokens_used=message.usage.total_tokens
            )
            
            return explanation
            
        except Exception as e:
            logger.error("ai_explanation_failed", error=str(e))
            # Fallback to template
            return self._generate_template_explanation(
                risk_score, disaster_type, location_name
            )
    
    def _build_context(
        self,
        risk_score: float,
        confidence: float,
        disaster_type: str,
        location_name: str,
        weather_data: Optional[dict],
        historical_context: Optional[str]
    ) -> str:
        """Build context prompt for Claude."""
        
        # Risk level classification
        if risk_score >= 90:
            risk_level = "CRITICAL"
        elif risk_score >= 70:
            risk_level = "HIGH"
        elif risk_score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        prompt = f"""You are an AI assistant for ClimateOS, an early warning system for climate disasters.

Generate a clear, concise explanation for why we're issuing this risk assessment.

RISK ASSESSMENT:
- Location: {location_name}
- Disaster Type: {disaster_type}
- Risk Score: {risk_score}/100 ({risk_level})
- Confidence: {confidence:.0%}

"""
        
        if weather_data:
            prompt += f"\nWEATHER DATA:\n{json.dumps(weather_data, indent=2)}\n"
        
        if historical_context:
            prompt += f"\nHISTORICAL CONTEXT:\n{historical_context}\n"
        
        prompt += """
INSTRUCTIONS:
1. Explain WHY this risk level was determined (2-3 sentences)
2. Mention specific factors that contributed to the assessment
3. Keep it factual and clear - this will be sent to community members
4. Do NOT use technical jargon
5. Do NOT make recommendations (that comes separately)

Generate the explanation now:"""
        
        return prompt
    
    def _generate_template_explanation(
        self,
        risk_score: float,
        disaster_type: str,
        location_name: str
    ) -> str:
        """Generate template-based explanation when AI is unavailable."""
        
        if risk_score >= 90:
            severity = "critical"
            action = "Immediate action required."
        elif risk_score >= 70:
            severity = "high"
            action = "Prepare for potential disaster."
        elif risk_score >= 40:
            severity = "moderate"
            action = "Monitor situation closely."
        else:
            severity = "low"
            action = "No immediate action needed."
        
        return (
            f"{severity.capitalize()} risk of {disaster_type} detected in {location_name}. "
            f"Risk score: {risk_score}/100. {action} "
            f"This assessment is based on current weather patterns and historical data."
        )
    
    async def analyze_suppression_reason(
        self,
        risk_score: float,
        reason_code: str,
        context: dict
    ) -> str:
        """
        Generate explanation for why an alert was NOT sent.
        
        Args:
            risk_score: Risk score that triggered evaluation
            reason_code: Suppression reason code
            context: Additional context
            
        Returns:
            Human-readable explanation
        """
        if not self.client:
            return f"Alert suppressed: {reason_code}"
        
        try:
            prompt = f"""Explain why we did NOT send an alert despite detecting risk.

Risk Score: {risk_score}/100
Suppression Reason: {reason_code}
Context: {json.dumps(context, indent=2)}

Generate a clear 1-2 sentence explanation for our decision log:"""
            
            message = await self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=200,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return message.content[0].text
            
        except Exception as e:
            logger.error("ai_suppression_explanation_failed", error=str(e))
            return f"Alert suppressed due to: {reason_code}"


# Singleton instance
ai_service = AIService()


__all__ = ["AIService", "ai_service"]