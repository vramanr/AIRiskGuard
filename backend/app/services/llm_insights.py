import os
import json
from typing import Dict, List
from datetime import datetime

try:
    from openai import OpenAI, AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from app.database import Insight

class LLMInsightsService:
    """Service for generating LLM-based insights"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        self.client = None
        
        if OPENAI_AVAILABLE and self.api_key:
            self.client = AsyncOpenAI(api_key=self.api_key)
    
    async def generate_insight(self, context: Dict) -> Dict:
        """Generate insight using LLM"""
        # Prepare prompt
        prompt = self._create_prompt(context)
        
        # Generate explanation using LLM (or fallback if not available)
        if OPENAI_AVAILABLE and self.api_key:
            try:
                response = await self._call_openai(prompt)
                explanation = response.get("explanation", "Risk analysis generated")
                key_findings = response.get("key_findings", [])
                recommendations = response.get("recommendations", [])
            except Exception as e:
                # Fallback to rule-based explanation
                explanation, key_findings, recommendations = self._generate_fallback_insight(context)
        else:
            # Fallback to rule-based explanation
            explanation, key_findings, recommendations = self._generate_fallback_insight(context)
        
        return {
            "explanation": explanation,
            "key_findings": key_findings,
            "recommendations": recommendations,
            "confidence": 0.85
        }
    
    def _create_prompt(self, context: Dict) -> str:
        """Create prompt for LLM"""
        prompt = f"""
Analyze the following financial risk scenario and provide a clear, professional explanation:

Entity ID: {context.get('entity_id', 'Unknown')}
Risk Score: {context.get('risk_score', 0):.2f}
Risk Level: {context.get('risk_level', 'Unknown')}
Risk Factors: {', '.join(context.get('factors', []))}

Transaction Data: {json.dumps(context.get('transaction_data', {}), indent=2)}
Anomaly Data: {json.dumps(context.get('anomaly_data', {}), indent=2)}

Please provide:
1. A clear explanation of why this entity/transaction is flagged as risky
2. Key findings (3-5 bullet points)
3. Recommendations for action (3-5 bullet points)

Format your response as JSON with keys: explanation, key_findings (array), recommendations (array)
"""
        return prompt
    
    async def _call_openai(self, prompt: str) -> Dict:
        """Call OpenAI API"""
        if not OPENAI_AVAILABLE or not self.client:
            return {}
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a financial risk analyst expert. Provide clear, professional risk analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            
            # Try to parse JSON response
            try:
                return json.loads(content)
            except:
                # If not JSON, return as explanation
                return {
                    "explanation": content,
                    "key_findings": [],
                    "recommendations": []
                }
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _generate_fallback_insight(self, context: Dict) -> tuple:
        """Generate fallback insight without LLM"""
        risk_score = context.get("risk_score", 0)
        risk_level = context.get("risk_level", "medium")
        factors = context.get("factors", [])
        
        explanation = f"""
This {context.get('entity_id', 'entity')} has been flagged with a {risk_level} risk level (score: {risk_score:.2f}).
The primary contributing factors include: {', '.join(factors[:3])}.
"""
        
        key_findings = [
            f"Risk score of {risk_score:.2f} indicates {risk_level} risk level",
            f"Multiple risk factors detected: {len(factors)} factors identified",
            "Transaction pattern deviates from normal behavior"
        ]
        
        recommendations = [
            "Review transaction history for this entity",
            "Consider additional verification if risk score is high",
            "Monitor entity activity closely for the next 24-48 hours",
            "Contact entity for verification if risk level is critical"
        ]
        
        return explanation, key_findings, recommendations
    
    async def get_insight(self, risk_id: str) -> Dict:
        """Get stored insight"""
        # This would query the database
        # For now, return None
        return None
    
    async def get_entity_insights(self, entity_id: str, limit: int = 10) -> List[Dict]:
        """Get all insights for an entity"""
        # This would query the database
        # For now, return empty list
        return []

