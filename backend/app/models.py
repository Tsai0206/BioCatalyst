"""
Pydantic models for request/response validation.
Shared schemas between frontend and backend.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union
from datetime import datetime
from enum import Enum


class ProcessingStage(str, Enum):
    """Processing stages in the Catalyst workflow"""
    data_ingestion = "data_ingestion"
    feature_extraction = "feature_extraction"
    compliance_audit = "compliance_audit"
    reflection_loop = "reflection_loop"
    reporting = "reporting"
    error = "error"


class VerificationStatus(str, Enum):
    """Compliance verification status"""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ReflectionEntry(BaseModel):
    """Single entry in the reflection log"""
    agent_id: str = Field(..., description="Agent identifier: 'Alpha' or 'Sigma'")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    content: str = Field(..., description="Message content")
    context_hash: Optional[str] = Field(None, description="State hash at this moment")


class ProcessingParams(BaseModel):
    """Signal processing parameters from Agent Alpha"""
    filter_type: str
    cutoff_hz: float
    order: int
    sampling_rate: float = 100.0


class Features(BaseModel):
    """Extracted signal features"""
    rms_magnitude: float
    step_count: int
    processing_params: ProcessingParams


class ComplianceRisk(BaseModel):
    """Compliance risk identified by Agent Sigma"""
    severity: str = Field(..., description="CRITICAL, WARNING, INFO")
    message: str
    suggestion: Optional[str] = None
    iso_clause: Optional[str] = None


class AnalysisRequest(BaseModel):
    """Request for signal analysis"""
    file_name: str
    metadata: Optional[Dict[str, Union[str, float, int]]] = {}


class AnalysisResponse(BaseModel):
    """Complete analysis result"""
    task_id: str
    status: str
    progress: int = Field(..., ge=0, le=100)
    current_stage: ProcessingStage
    verification_status: VerificationStatus
    features: Optional[Features] = None
    compliance_risks: List[ComplianceRisk] = []
    reflection_history: List[ReflectionEntry] = []
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
