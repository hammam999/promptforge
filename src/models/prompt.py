"""Prompt-related data models."""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator, model_validator
from config.constants import IssueSeverity


class PromptRecord(BaseModel):
    """Represents a stored prompt record.
    
    Attributes:
        content: The generated prompt content
        project_idea: Original project idea text
        project_type: Type of project
        tech_stack: Technology stack as JSON string
        created_at: Timestamp of creation
        tags: List of tags for categorization
        quality_score: Quality score (0.0-1.0)
        id: Database ID (optional)
        metadata: Additional metadata
    """
    content: str = Field(..., min_length=50, description="Generated prompt content")
    project_idea: str = Field(..., min_length=10, max_length=5000, description="Original project idea")
    project_type: str = Field(..., min_length=2, max_length=50, description="Project type")
    tech_stack: str = Field(default="", max_length=1000, description="Technology stack JSON")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    quality_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Quality score")
    id: Optional[int] = Field(None, description="Database ID")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @field_validator('content', 'project_idea')
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        """Validate text fields are not empty after stripping."""
        if not v.strip():
            raise ValueError("Field cannot be empty or whitespace")
        return v.strip()
    
    @field_validator('tags')
    @classmethod
    def validate_tags(cls, v: List[str]) -> List[str]:
        """Remove empty tags and duplicates."""
        cleaned = [tag.strip().lower() for tag in v if tag.strip()]
        return list(dict.fromkeys(cleaned))  # Remove duplicates while preserving order
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "content": "# Project: E-commerce Platform\n\n## Overview\n...",
                    "project_idea": "Build an e-commerce platform",
                    "project_type": "web_application",
                    "tech_stack": '{"language": "Python", "framework": "Django"}',
                    "tags": ["ecommerce", "web", "python"],
                    "quality_score": 0.85
                }
            ]
        }
    }


class AnalysisResult(BaseModel):
    """Represents the result of project idea analysis.
    
    Attributes:
        project_type: Identified project type
        features: List of identified features
        target_audience: Identified target audience
        suggested_tech: Suggested technology stack
        confidence_score: Confidence in analysis (0.0-1.0)
        needs_clarification: Whether clarification is needed
        clarifying_questions: List of questions for clarification
    """
    project_type: str = Field(..., min_length=2, max_length=50, description="Project type")
    features: List[str] = Field(default_factory=list, description="Identified features")
    target_audience: str = Field(default="", max_length=500, description="Target audience")
    suggested_tech: Dict[str, Any] = Field(default_factory=dict, description="Suggested technologies")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Analysis confidence")
    needs_clarification: bool = Field(default=False, description="Needs clarification flag")
    clarifying_questions: List[str] = Field(default_factory=list, description="Clarifying questions")
    
    @field_validator('features')
    @classmethod
    def validate_features(cls, v: List[str]) -> List[str]:
        """Remove empty features."""
        return [f.strip() for f in v if f.strip()]
    
    @field_validator('clarifying_questions')
    @classmethod
    def validate_questions(cls, v: List[str]) -> List[str]:
        """Remove empty questions."""
        return [q.strip() for q in v if q.strip()]
    
    @model_validator(mode='after')
    def validate_clarification_logic(self) -> 'AnalysisResult':
        """Ensure clarifying questions exist when clarification is needed."""
        if self.needs_clarification and not self.clarifying_questions:
            raise ValueError("Clarifying questions must be provided when needs_clarification is True")
        return self
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "project_type": "web_application",
                    "features": ["User authentication", "Product catalog", "Shopping cart"],
                    "target_audience": "Online shoppers",
                    "suggested_tech": {"language": "Python", "framework": "Django"},
                    "confidence_score": 0.85,
                    "needs_clarification": False,
                    "clarifying_questions": []
                }
            ]
        }
    }


class ContextPackage(BaseModel):
    """Represents a complete context package for prompt generation.
    
    Attributes:
        system_context: System-level context information
        project_context: Project-specific context
        constraints: List of constraints
        metadata: Additional metadata
    """
    system_context: Dict[str, Any] = Field(default_factory=dict, description="System context")
    project_context: Dict[str, Any] = Field(default_factory=dict, description="Project context")
    constraints: List[Dict[str, Any]] = Field(default_factory=list, description="Constraints")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @model_validator(mode='after')
    def validate_contexts_not_empty(self) -> 'ContextPackage':
        """Ensure at least one context is provided."""
        if not self.system_context and not self.project_context:
            raise ValueError("At least one of system_context or project_context must be provided")
        return self
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "system_context": {"os": "Linux", "python_version": "3.10"},
                    "project_context": {"type": "web_app", "scale": "medium"},
                    "constraints": [{"type": "performance", "value": "< 200ms"}],
                    "metadata": {"generated_at": "2024-01-01T00:00:00"}
                }
            ]
        }
    }


class Issue(BaseModel):
    """Represents an issue found during prompt verification.
    
    Attributes:
        severity: Issue severity level
        section: Section where issue was found
        description: Issue description
        suggestion: Suggested fix
    """
    severity: IssueSeverity = Field(..., description="Issue severity")
    section: str = Field(..., min_length=1, max_length=100, description="Section name")
    description: str = Field(..., min_length=10, max_length=500, description="Issue description")
    suggestion: str = Field(..., min_length=10, max_length=500, description="Suggested fix")
    
    @field_validator('section', 'description', 'suggestion')
    @classmethod
    def validate_text_fields(cls, v: str) -> str:
        """Validate text fields are not empty after stripping."""
        if not v.strip():
            raise ValueError("Field cannot be empty or whitespace")
        return v.strip()
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "severity": "warning",
                    "section": "Architecture",
                    "description": "Missing database schema details",
                    "suggestion": "Add detailed database schema with table relationships"
                }
            ]
        }
    }


class VerificationResult(BaseModel):
    """Represents the result of prompt verification.
    
    Attributes:
        is_valid: Whether the prompt is valid
        issues: List of identified issues
        suggestions: List of improvement suggestions
        quality_score: Overall quality score (0.0-1.0)
    """
    is_valid: bool = Field(..., description="Validity flag")
    issues: List[Issue] = Field(default_factory=list, description="Identified issues")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")
    quality_score: float = Field(..., ge=0.0, le=1.0, description="Quality score")
    
    @field_validator('suggestions')
    @classmethod
    def validate_suggestions(cls, v: List[str]) -> List[str]:
        """Remove empty suggestions."""
        return [s.strip() for s in v if s.strip()]
    
    @model_validator(mode='after')
    def validate_validity_logic(self) -> 'VerificationResult':
        """Ensure critical issues exist when prompt is invalid."""
        if not self.is_valid:
            has_critical = any(issue.severity == IssueSeverity.CRITICAL for issue in self.issues)
            if not has_critical:
                raise ValueError("Invalid prompts must have at least one CRITICAL issue")
        return self
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "is_valid": True,
                    "issues": [],
                    "suggestions": ["Consider adding more examples", "Clarify error handling"],
                    "quality_score": 0.92
                }
            ]
        }
    }
