"""User preferences data models."""

from datetime import datetime
from typing import List, Dict, Any, Tuple
from pydantic import BaseModel, Field, field_validator


class UserPreferences(BaseModel):
    """Represents user preferences.
    
    Attributes:
        preferred_languages: List of preferred programming languages
        preferred_frameworks: List of preferred frameworks
        architecture_style: Preferred architecture style
        prompt_style: Preferred prompt style (detailed/concise)
        auto_apply_suggestions: Auto-apply AI suggestions flag
        theme: UI theme (dark/light)
    """
    preferred_languages: List[str] = Field(
        default_factory=list,
        description="Preferred programming languages"
    )
    preferred_frameworks: List[str] = Field(
        default_factory=list,
        description="Preferred frameworks"
    )
    architecture_style: str = Field(
        default="layered",
        min_length=2,
        max_length=50,
        description="Architecture style"
    )
    prompt_style: str = Field(
        default="detailed",
        pattern="^(detailed|concise)$",
        description="Prompt style"
    )
    auto_apply_suggestions: bool = Field(
        default=False,
        description="Auto-apply suggestions flag"
    )
    theme: str = Field(
        default="dark",
        pattern="^(dark|light)$",
        description="UI theme"
    )
    
    @field_validator('preferred_languages', 'preferred_frameworks')
    @classmethod
    def validate_lists(cls, v: List[str]) -> List[str]:
        """Remove empty items and duplicates from lists."""
        cleaned = [item.strip() for item in v if item.strip()]
        return list(dict.fromkeys(cleaned))  # Remove duplicates
    
    @field_validator('architecture_style')
    @classmethod
    def validate_architecture_style(cls, v: str) -> str:
        """Validate architecture style."""
        if not v.strip():
            raise ValueError("Architecture style cannot be empty")
        return v.strip().lower()
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "preferred_languages": ["Python", "JavaScript", "Go"],
                    "preferred_frameworks": ["FastAPI", "React", "Django"],
                    "architecture_style": "microservices",
                    "prompt_style": "detailed",
                    "auto_apply_suggestions": True,
                    "theme": "dark"
                }
            ]
        }
    }


class UsageEvent(BaseModel):
    """Represents a usage event for tracking.
    
    Attributes:
        event_type: Type of event
        timestamp: Event timestamp
        data: Additional event data
    """
    event_type: str = Field(..., min_length=2, max_length=50, description="Event type")
    timestamp: datetime = Field(default_factory=datetime.now, description="Event timestamp")
    data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
    
    @field_validator('event_type')
    @classmethod
    def validate_event_type(cls, v: str) -> str:
        """Validate event type."""
        if not v.strip():
            raise ValueError("Event type cannot be empty")
        return v.strip().lower()
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "event_type": "prompt_generated",
                    "timestamp": "2024-01-01T12:00:00",
                    "data": {"project_type": "web_app", "duration_ms": 1500}
                }
            ]
        }
    }


class UsagePatterns(BaseModel):
    """Represents analyzed usage patterns.
    
    Attributes:
        most_used_languages: Languages with usage count
        most_used_project_types: Project types with usage count
        average_prompt_length: Average prompt length in characters
        generation_frequency: Prompts generated per day
    """
    most_used_languages: List[Tuple[str, int]] = Field(
        default_factory=list,
        description="Most used languages with counts"
    )
    most_used_project_types: List[Tuple[str, int]] = Field(
        default_factory=list,
        description="Most used project types with counts"
    )
    average_prompt_length: int = Field(
        default=0,
        ge=0,
        description="Average prompt length"
    )
    generation_frequency: float = Field(
        default=0.0,
        ge=0.0,
        description="Generation frequency per day"
    )
    
    @field_validator('most_used_languages', 'most_used_project_types')
    @classmethod
    def validate_usage_lists(cls, v: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
        """Validate usage lists have positive counts."""
        validated = []
        for item, count in v:
            if item.strip() and count >= 0:
                validated.append((item.strip(), count))
        # Sort by count descending
        return sorted(validated, key=lambda x: x[1], reverse=True)
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "most_used_languages": [("Python", 15), ("JavaScript", 10), ("Go", 5)],
                    "most_used_project_types": [("web_application", 20), ("api_service", 8)],
                    "average_prompt_length": 1500,
                    "generation_frequency": 2.5
                }
            ]
        }
    }


class PreferenceSuggestion(BaseModel):
    """Represents a preference suggestion based on usage patterns.
    
    Attributes:
        key: Preference key to update
        suggested_value: Suggested new value
        reason: Reason for suggestion
        confidence: Confidence score (0.0-1.0)
    """
    key: str = Field(..., min_length=2, max_length=50, description="Preference key")
    suggested_value: Any = Field(..., description="Suggested value")
    reason: str = Field(..., min_length=10, max_length=500, description="Suggestion reason")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    
    @field_validator('key')
    @classmethod
    def validate_key(cls, v: str) -> str:
        """Validate preference key."""
        if not v.strip():
            raise ValueError("Preference key cannot be empty")
        return v.strip()
    
    @field_validator('reason')
    @classmethod
    def validate_reason(cls, v: str) -> str:
        """Validate reason."""
        if not v.strip():
            raise ValueError("Reason cannot be empty")
        return v.strip()
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "key": "preferred_languages",
                    "suggested_value": ["Python", "JavaScript"],
                    "reason": "You've used Python in 80% of your recent projects",
                    "confidence": 0.85
                }
            ]
        }
    }
