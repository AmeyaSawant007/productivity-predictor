from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class MetricsResponse(BaseModel):
    """Response model for computed metrics"""
    focus_score: float  # 0-100
    productivity_score: float  # 0-100
    sleep_quality_score: float  # 0-100
    notification_load_score: float  # 0-100 (higher = more notifications)
    device_dependency_score: float  # 0-100 (higher = more dependent)
    trend_focus: str = "stable"  # up, down, stable
    trend_productivity: str = "stable"
    trend_sleep: str = "stable"
    trend_notifications: str = "stable"


class InsightItem(BaseModel):
    """Individual insight"""
    title: str
    description: str
    confidence: float  # 0-100
    metric_support: str  # which metric supports this insight


class InsightsResponse(BaseModel):
    """Response model for insights"""
    insights: List[InsightItem]
    summary: str


class PersonaScore(BaseModel):
    """Score for a persona"""
    name: str
    match_percentage: float  # 0-100
    traits: List[str]
    explanation: str


class PersonasResponse(BaseModel):
    """Response model for persona classification"""
    top_personas: List[PersonaScore]
    dominant_persona: str


class WarRoomStatusResponse(BaseModel):
    """Response model for war room status"""
    status: str  # thriving, overloaded, distracted, imbalanced, unknown
    status_color: str  # green, yellow, orange, red, gray
    overall_score: float  # 0-100
    primary_threat: str  # description of main issue
    secondary_threat: Optional[str] = None


class DataSummaryResponse(BaseModel):
    """Response model for data summary"""
    total_days: int
    date_range: str
    records_processed: int


class PredictionResponse(BaseModel):
    """Response model for productivity prediction"""
    predicted_productivity: Optional[float] = None
    confidence: Optional[str] = None
    error: Optional[str] = None
