"""Tests for ContextBuilder."""

import pytest
from unittest.mock import Mock, AsyncMock, patch

# Add src to path
import sys
sys.path.insert(0, 'src')

from agent.context_builder import ContextBuilder
from models.prompt import AnalysisResult, ContextPackage
from models.project import Constraint
from config.constants import ConstraintType


@pytest.fixture
def mock_client():
    """Create a mock Gemini client."""
    client = Mock()
    client.generate_structured = AsyncMock()
    client.generate_text = AsyncMock()
    return client


@pytest.fixture
def sample_analysis():
    """Create a sample analysis result."""
    return AnalysisResult(
        project_type="web_application",
        features=["User authentication", "Product catalog", "Shopping cart"],
        target_audience="Online shoppers",
        suggested_tech={
            "language": "Python",
            "framework": "FastAPI",
            "database": "PostgreSQL",
            "additional_tools": ["Redis", "Docker"],
            "justification": "FastAPI for performance"
        },
        confidence_score=0.85,
        needs_clarification=False,
        clarifying_questions=[]
    )


@pytest.fixture
def context_builder(mock_client):
    """Create a ContextBuilder instance with mock client."""
    return ContextBuilder(client=mock_client)


class TestContextBuilder:
    """Test suite for ContextBuilder."""
    
    @pytest.mark.asyncio
    async def test_build_context_success(self, context_builder, mock_client, sample_analysis):
        """Test successful context building."""
        # Mock responses
        mock_client.generate_structured.side_effect = [
            # System context response
            {
                "architecture_pattern": "MVC",
                "development_environment": "Python 3.10+",
                "best_practices": ["Use type hints", "Write tests"],
                "folder_structure": "src/, tests/, docs/",
                "testing_strategy": "pytest"
            },
            # Project context response
            {
                "scope": "E-commerce platform",
                "objectives": ["Sell products", "Manage inventory"],
                "data_models": ["User", "Product", "Order"],
                "user_roles": ["Customer", "Admin"],
                "core_workflows": ["Browse", "Purchase"],
                "integration_points": ["Payment gateway"]
            },
            # Constraints response
            [
                {
                    "type": "performance",
                    "description": "Response time under 200ms",
                    "impact": "Requires caching"
                }
            ]
        ]
        
        # Build context
        result = await context_builder.build_context(sample_analysis)
        
        # Verify result
        assert isinstance(result, ContextPackage)
        assert result.system_context is not None
        assert result.project_context is not None
        assert len(result.constraints) > 0
        assert result.metadata['confidence_score'] == 0.85
    
    @pytest.mark.asyncio
    async def test_build_system_context(self, context_builder, mock_client, sample_analysis):
        """Test building system context."""
        mock_client.generate_structured.return_value = {
            "architecture_pattern": "Layered Architecture",
            "development_environment": "Python with FastAPI",
            "best_practices": ["SOLID principles", "Testing"],
            "folder_structure": "Standard structure",
            "testing_strategy": "Unit and integration tests"
        }
        
        result = await context_builder.build_system_context(sample_analysis)
        
        assert result['programming_language'] == "Python"
        assert result['framework'] == "FastAPI"
        assert result['database'] == "PostgreSQL"
        assert 'architecture_pattern' in result
    
    @pytest.mark.asyncio
    async def test_build_project_context(self, context_builder, mock_client, sample_analysis):
        """Test building project context."""
        mock_client.generate_structured.return_value = {
            "scope": "Build e-commerce platform",
            "objectives": ["Enable online sales"],
            "data_models": ["User", "Product"],
            "user_roles": ["Customer"],
            "core_workflows": ["Shopping"],
            "integration_points": []
        }
        
        result = await context_builder.build_project_context(sample_analysis)
        
        assert result['project_type'] == "web_application"
        assert result['target_audience'] == "Online shoppers"
        assert len(result['features']) == 3
        assert 'scope' in result
    
    @pytest.mark.asyncio
    async def test_identify_constraints(self, context_builder, mock_client, sample_analysis):
        """Test identifying constraints."""
        mock_client.generate_structured.return_value = [
            {
                "type": "performance",
                "description": "API must respond in under 200ms",
                "impact": "Requires optimization and caching"
            },
            {
                "type": "security",
                "description": "Data must be encrypted",
                "impact": "Use HTTPS and encryption"
            }
        ]
        
        result = await context_builder.identify_constraints(sample_analysis)
        
        assert len(result) >= 2
        assert all(isinstance(c, Constraint) for c in result)
        assert any(c.type == ConstraintType.PERFORMANCE for c in result)
    
    @pytest.mark.asyncio
    async def test_build_context_with_invalid_analysis(self, context_builder):
        """Test build_context with invalid analysis."""
        with pytest.raises(ValueError, match="Analysis result is required"):
            await context_builder.build_context(None)
    
    @pytest.mark.asyncio
    async def test_fallback_to_defaults_on_error(self, context_builder, mock_client, sample_analysis):
        """Test fallback to default values when AI generation fails."""
        # Make generate_structured raise an exception
        mock_client.generate_structured.side_effect = Exception("API error")
        
        # Should still return valid context using defaults
        system_context = await context_builder.build_system_context(sample_analysis)
        
        assert system_context is not None
        assert 'programming_language' in system_context
        assert 'architecture_pattern' in system_context
