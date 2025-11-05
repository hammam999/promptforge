"""Project-related data models."""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from config.constants import ProjectType, Priority, Complexity, ConstraintType


class Feature(BaseModel):
    """Represents a project feature.
    
    Attributes:
        name: Feature name (3-100 characters)
        description: Detailed feature description (10-500 characters)
        priority: Feature priority level
        complexity: Feature complexity level
    """
    name: str = Field(..., min_length=3, max_length=100, description="Feature name")
    description: str = Field(..., min_length=10, max_length=500, description="Feature description")
    priority: Priority = Field(..., description="Feature priority")
    complexity: Complexity = Field(..., description="Feature complexity")
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate feature name is not empty after stripping."""
        if not v.strip():
            raise ValueError("Feature name cannot be empty or whitespace")
        return v.strip()
    
    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate feature description is not empty after stripping."""
        if not v.strip():
            raise ValueError("Feature description cannot be empty or whitespace")
        return v.strip()
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "User Authentication",
                    "description": "Implement secure user login and registration with JWT tokens",
                    "priority": "high",
                    "complexity": "moderate"
                }
            ]
        }
    }


class TechStack(BaseModel):
    """Represents technology stack for a project.
    
    Attributes:
        language: Primary programming language
        framework: Optional framework name
        database: Optional database system
        additional_tools: List of additional tools and libraries
        justification: Reasoning for technology choices
    """
    language: str = Field(..., min_length=2, max_length=50, description="Programming language")
    framework: Optional[str] = Field(None, max_length=50, description="Framework name")
    database: Optional[str] = Field(None, max_length=50, description="Database system")
    additional_tools: List[str] = Field(default_factory=list, description="Additional tools")
    justification: str = Field(default="", max_length=1000, description="Technology justification")
    
    @field_validator('language')
    @classmethod
    def validate_language(cls, v: str) -> str:
        """Validate language name is not empty after stripping."""
        if not v.strip():
            raise ValueError("Language cannot be empty or whitespace")
        return v.strip()
    
    @field_validator('framework', 'database')
    @classmethod
    def validate_optional_fields(cls, v: Optional[str]) -> Optional[str]:
        """Validate optional fields are not empty strings."""
        if v is not None and not v.strip():
            return None
        return v.strip() if v else None
    
    @field_validator('additional_tools')
    @classmethod
    def validate_tools(cls, v: List[str]) -> List[str]:
        """Remove empty tool names."""
        return [tool.strip() for tool in v if tool.strip()]
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "language": "Python",
                    "framework": "FastAPI",
                    "database": "PostgreSQL",
                    "additional_tools": ["Redis", "Celery", "Docker"],
                    "justification": "FastAPI for high performance async API, PostgreSQL for reliability"
                }
            ]
        }
    }


class Constraint(BaseModel):
    """Represents a project constraint.
    
    Attributes:
        type: Type of constraint
        description: Detailed constraint description
        impact: Impact on the project
    """
    type: ConstraintType = Field(..., description="Constraint type")
    description: str = Field(..., min_length=10, max_length=500, description="Constraint description")
    impact: str = Field(..., min_length=10, max_length=500, description="Constraint impact")
    
    @field_validator('description', 'impact')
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
                    "type": "performance",
                    "description": "API response time must be under 200ms",
                    "impact": "Requires caching strategy and optimized database queries"
                }
            ]
        }
    }


class ProjectIdea(BaseModel):
    """Represents a complete project idea with all details.
    
    Attributes:
        title: Project title
        description: Project description
        project_type: Type of project
        features: List of project features
        tech_stack: Technology stack
        constraints: List of constraints
        target_audience: Target users/audience
    """
    title: str = Field(..., min_length=3, max_length=100, description="Project title")
    description: str = Field(..., min_length=20, max_length=2000, description="Project description")
    project_type: ProjectType = Field(..., description="Project type")
    features: List[Feature] = Field(default_factory=list, description="Project features")
    tech_stack: Optional[TechStack] = Field(None, description="Technology stack")
    constraints: List[Constraint] = Field(default_factory=list, description="Project constraints")
    target_audience: str = Field(default="", max_length=500, description="Target audience")
    
    @field_validator('title')
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Validate project title."""
        if not v.strip():
            raise ValueError("Project title cannot be empty")
        return v.strip()
    
    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate project description."""
        if not v.strip():
            raise ValueError("Project description cannot be empty")
        return v.strip()
    
    @field_validator('features')
    @classmethod
    def validate_features(cls, v: List[Feature]) -> List[Feature]:
        """Validate at least one feature is provided."""
        if not v:
            raise ValueError("At least one feature must be provided")
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "E-commerce Platform",
                    "description": "A modern e-commerce platform with real-time inventory management",
                    "project_type": "web_application",
                    "features": [],
                    "tech_stack": None,
                    "constraints": [],
                    "target_audience": "Small to medium businesses"
                }
            ]
        }
    }
