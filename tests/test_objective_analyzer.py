"""Tests for ObjectiveAnalyzer."""

import pytest
from unittest.mock import Mock, AsyncMock, patch

# Import components
import sys
sys.path.insert(0, 'src')

from agent.objective_analyzer import ObjectiveAnalyzer
from models.prompt import AnalysisResult


class TestObjectiveAnalyzer:
    """Tests for ObjectiveAnalyzer."""
    
    def test_initialization(self):
        """Test analyzer initialization."""
        with patch('agent.objective_analyzer.get_gemini_client'):
            analyzer = ObjectiveAnalyzer()
            assert analyzer.client is not None
    
    def test_initialization_with_custom_client(self):
        """Test analyzer initialization with custom client."""
        mock_client = Mock()
        analyzer = ObjectiveAnalyzer(client=mock_client)
        assert analyzer.client == mock_client
    
    @pytest.mark.asyncio
    async def test_analyze_empty_idea(self):
        """Test that empty project idea raises error."""
        mock_client = Mock()
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        with pytest.raises(ValueError, match="Project idea cannot be empty"):
            await analyzer.analyze("")
        
        with pytest.raises(ValueError, match="Project idea cannot be empty"):
            await analyzer.analyze("   ")
    
    @pytest.mark.asyncio
    async def test_extract_project_type(self):
        """Test project type extraction."""
        mock_client = Mock()
        mock_client.generate_text = AsyncMock(return_value="web_application")
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        project_type = await analyzer.extract_project_type("Build a todo app")
        
        assert project_type == "web_application"
        mock_client.generate_text.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_extract_project_type_invalid_response(self):
        """Test project type extraction with invalid response."""
        mock_client = Mock()
        mock_client.generate_text = AsyncMock(return_value="invalid_type")
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        # Should default to web_application
        project_type = await analyzer.extract_project_type("Build something")
        
        assert project_type == "web_application"
    
    @pytest.mark.asyncio
    async def test_identify_features_from_list(self):
        """Test feature identification from list response."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value=["User authentication", "Task management", "Notifications"]
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        features = await analyzer.identify_features("Build a todo app")
        
        assert len(features) == 3
        assert "User authentication" in features
        assert "Task management" in features
    
    @pytest.mark.asyncio
    async def test_identify_features_from_dict(self):
        """Test feature identification from dict response."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value={"features": ["Feature 1", "Feature 2"]}
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        features = await analyzer.identify_features("Build an app")
        
        assert len(features) == 2
        assert "Feature 1" in features
    
    @pytest.mark.asyncio
    async def test_suggest_technologies(self):
        """Test technology suggestion."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value={
                'language': 'Python',
                'framework': 'FastAPI',
                'database': 'PostgreSQL',
                'additional_tools': ['Redis', 'Docker'],
                'justification': 'FastAPI for performance'
            }
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        tech = await analyzer.suggest_technologies("Build an API", "api_service")
        
        assert tech['language'] == 'Python'
        assert tech['framework'] == 'FastAPI'
        assert tech['database'] == 'PostgreSQL'
        assert len(tech['additional_tools']) == 2
    
    @pytest.mark.asyncio
    async def test_suggest_technologies_fallback(self):
        """Test technology suggestion with fallback."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(side_effect=Exception("API error"))
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        # Should return default tech stack
        tech = await analyzer.suggest_technologies("Build an API", "api_service")
        
        assert 'language' in tech
        assert 'justification' in tech
    
    @pytest.mark.asyncio
    async def test_generate_clarifying_questions_clear_idea(self):
        """Test clarifying questions for clear idea."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value={
                'is_clear': True,
                'confidence': 0.9,
                'questions': []
            }
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        questions = await analyzer.generate_clarifying_questions("Build a clear todo app")
        
        assert len(questions) == 0
    
    @pytest.mark.asyncio
    async def test_generate_clarifying_questions_vague_idea(self):
        """Test clarifying questions for vague idea."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value={
                'is_clear': False,
                'confidence': 0.5,
                'questions': [
                    "What features do you need?",
                    "Who is the target audience?"
                ]
            }
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        questions = await analyzer.generate_clarifying_questions("Build something")
        
        assert len(questions) == 2
        assert "What features" in questions[0]
    
    @pytest.mark.asyncio
    async def test_generate_clarifying_questions_low_confidence(self):
        """Test clarifying questions with low confidence."""
        mock_client = Mock()
        mock_client.generate_structured = AsyncMock(
            return_value={
                'is_clear': True,
                'confidence': 0.6,
                'questions': ["What is the main purpose?"]
            }
        )
        
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        # With min_confidence=0.7, should return questions
        questions = await analyzer.generate_clarifying_questions(
            "Build an app",
            min_confidence=0.7
        )
        
        assert len(questions) == 1
    
    def test_get_default_tech_stack_web(self):
        """Test default tech stack for web application."""
        mock_client = Mock()
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        tech = analyzer._get_default_tech_stack('web_application')
        
        assert tech['language'] == 'Python'
        assert tech['framework'] == 'FastAPI'
        assert 'justification' in tech
    
    def test_get_default_tech_stack_mobile(self):
        """Test default tech stack for mobile application."""
        mock_client = Mock()
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        tech = analyzer._get_default_tech_stack('mobile_application')
        
        assert tech['language'] == 'Dart'
        assert tech['framework'] == 'Flutter'
    
    def test_get_default_tech_stack_unknown(self):
        """Test default tech stack for unknown type."""
        mock_client = Mock()
        analyzer = ObjectiveAnalyzer(client=mock_client)
        
        # Should default to web_application
        tech = analyzer._get_default_tech_stack('unknown_type')
        
        assert tech['language'] == 'Python'
        assert tech['framework'] == 'FastAPI'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
