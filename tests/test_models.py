"""Tests for data models."""

import pytest
from datetime import datetime
from pydantic import ValidationError

# Import models
import sys
sys.path.insert(0, 'src')

from models.project import Feature, TechStack, Constraint, ProjectIdea
from models.prompt import PromptRecord, AnalysisResult, ContextPackage, Issue, VerificationResult
from models.preferences import UserPreferences, UsageEvent, UsagePatterns, PreferenceSuggestion
from config.constants import Priority, Complexity, ConstraintType, IssueSeverity, ProjectType


class TestFeatureModel:
    """Tests for Feature model."""
    
    def test_valid_feature(self):
        """Test creating a valid feature."""
        feature = Feature(
            name="User Authentication",
            description="Implement secure user login and registration",
            priority=Priority.HIGH,
            complexity=Complexity.MODERATE
        )
        assert feature.name == "User Authentication"
        assert feature.priority == Priority.HIGH
    
    def test_feature_name_too_short(self):
        """Test feature name validation."""
        with pytest.raises(ValidationError):
            Feature(
                name="AB",  # Too short
                description="Test description here",
                priority=Priority.HIGH,
                complexity=Complexity.SIMPLE
            )
    
    def test_feature_strips_whitespace(self):
        """Test that whitespace is stripped."""
        feature = Feature(
            name="  Test Feature  ",
            description="  Test description  ",
            priority=Priority.MEDIUM,
            complexity=Complexity.SIMPLE
        )
        assert feature.name == "Test Feature"
        assert feature.description == "Test description"


class TestTechStackModel:
    """Tests for TechStack model."""
    
    def test_valid_tech_stack(self):
        """Test creating a valid tech stack."""
        stack = TechStack(
            language="Python",
            framework="FastAPI",
            database="PostgreSQL",
            additional_tools=["Redis", "Docker"],
            justification="High performance requirements"
        )
        assert stack.language == "Python"
        assert len(stack.additional_tools) == 2
    
    def test_tech_stack_minimal(self):
        """Test tech stack with only required fields."""
        stack = TechStack(language="JavaScript")
        assert stack.language == "JavaScript"
        assert stack.framework is None
        assert stack.additional_tools == []
    
    def test_tech_stack_removes_empty_tools(self):
        """Test that empty tools are removed."""
        stack = TechStack(
            language="Python",
            additional_tools=["Redis", "", "  ", "Docker"]
        )
        assert len(stack.additional_tools) == 2
        assert "" not in stack.additional_tools


class TestPromptRecordModel:
    """Tests for PromptRecord model."""
    
    def test_valid_prompt_record(self):
        """Test creating a valid prompt record."""
        record = PromptRecord(
            content="# Project Prompt\n\nThis is a detailed prompt for the project...",
            project_idea="Build an e-commerce platform",
            project_type="web_application",
            tech_stack='{"language": "Python"}',
            tags=["ecommerce", "web"]
        )
        assert record.quality_score == 0.0  # Default
        assert len(record.tags) == 2
    
    def test_prompt_record_quality_score_validation(self):
        """Test quality score must be between 0 and 1."""
        with pytest.raises(ValidationError):
            PromptRecord(
                content="Test prompt content that is long enough to pass validation",
                project_idea="Test project idea",
                project_type="web_app",
                quality_score=1.5  # Invalid
            )
    
    def test_prompt_record_removes_duplicate_tags(self):
        """Test that duplicate tags are removed."""
        record = PromptRecord(
            content="Test prompt content that is long enough to pass validation",
            project_idea="Test project",
            project_type="web_app",
            tags=["python", "web", "Python", "WEB"]
        )
        assert len(record.tags) == 2  # Only unique lowercase tags


class TestAnalysisResultModel:
    """Tests for AnalysisResult model."""
    
    def test_valid_analysis_result(self):
        """Test creating a valid analysis result."""
        result = AnalysisResult(
            project_type="web_application",
            features=["Authentication", "Dashboard"],
            target_audience="Business users",
            suggested_tech={"language": "Python"},
            confidence_score=0.85,
            needs_clarification=False
        )
        assert result.confidence_score == 0.85
        assert not result.needs_clarification
    
    def test_analysis_needs_clarification_validation(self):
        """Test that clarifying questions are required when needed."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                project_type="web_app",
                confidence_score=0.5,
                needs_clarification=True,
                clarifying_questions=[]  # Should have questions
            )


class TestUserPreferencesModel:
    """Tests for UserPreferences model."""
    
    def test_valid_preferences(self):
        """Test creating valid user preferences."""
        prefs = UserPreferences(
            preferred_languages=["Python", "JavaScript"],
            preferred_frameworks=["Django", "React"],
            architecture_style="microservices",
            prompt_style="detailed",
            theme="dark"
        )
        assert len(prefs.preferred_languages) == 2
        assert prefs.theme == "dark"
    
    def test_preferences_default_values(self):
        """Test default preference values."""
        prefs = UserPreferences()
        assert prefs.architecture_style == "layered"
        assert prefs.prompt_style == "detailed"
        assert prefs.auto_apply_suggestions is False
    
    def test_preferences_invalid_prompt_style(self):
        """Test invalid prompt style."""
        with pytest.raises(ValidationError):
            UserPreferences(prompt_style="invalid")


class TestVerificationResultModel:
    """Tests for VerificationResult model."""
    
    def test_valid_verification_result(self):
        """Test creating a valid verification result."""
        result = VerificationResult(
            is_valid=True,
            issues=[],
            suggestions=["Add more examples"],
            quality_score=0.9
        )
        assert result.is_valid
        assert result.quality_score == 0.9
    
    def test_invalid_prompt_needs_critical_issue(self):
        """Test that invalid prompts must have critical issues."""
        with pytest.raises(ValidationError):
            VerificationResult(
                is_valid=False,
                issues=[],  # No critical issues
                suggestions=[],
                quality_score=0.3
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
