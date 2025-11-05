"""Tests for Gemini API client."""

import pytest
from unittest.mock import Mock, patch, AsyncMock
import asyncio

# Import components
import sys
sys.path.insert(0, 'src')

from ai.gemini_client import GeminiClient, GeminiConfig, APIUsageStats


class TestGeminiConfig:
    """Tests for GeminiConfig."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = GeminiConfig()
        assert config.model_name == "gemini-2.0-flash-exp"
        assert config.temperature == 0.7
        assert config.max_tokens == 8192
        assert config.timeout == 30
        assert config.max_retries == 3
        assert config.retry_delay == 1.0
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = GeminiConfig(
            model_name="custom-model",
            temperature=0.5,
            max_tokens=4096,
            timeout=60,
            max_retries=5,
            retry_delay=2.0
        )
        assert config.model_name == "custom-model"
        assert config.temperature == 0.5
        assert config.max_tokens == 4096


class TestAPIUsageStats:
    """Tests for APIUsageStats."""
    
    def test_initial_stats(self):
        """Test initial statistics."""
        stats = APIUsageStats()
        assert stats.total_requests == 0
        assert stats.successful_requests == 0
        assert stats.failed_requests == 0
        assert stats.total_tokens == 0
        assert stats.total_time == 0.0
        assert stats.average_time == 0.0
        assert stats.success_rate == 0.0
    
    def test_average_time_calculation(self):
        """Test average time calculation."""
        stats = APIUsageStats(
            total_requests=5,
            total_time=10.0
        )
        assert stats.average_time == 2.0
    
    def test_success_rate_calculation(self):
        """Test success rate calculation."""
        stats = APIUsageStats(
            total_requests=10,
            successful_requests=8,
            failed_requests=2
        )
        assert stats.success_rate == 0.8


class TestGeminiClient:
    """Tests for GeminiClient."""
    
    def test_client_initialization_without_api_key(self):
        """Test that client raises error without API key."""
        with patch('ai.gemini_client.get_settings') as mock_settings:
            mock_settings.return_value.gemini_api_key = ""
            
            with pytest.raises(ValueError, match="API key is required"):
                GeminiClient()
    
    def test_client_initialization_with_api_key(self):
        """Test client initialization with API key."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel'):
                client = GeminiClient(api_key="test_key_12345678901234567890")
                assert client.api_key == "test_key_12345678901234567890"
                assert isinstance(client.stats, APIUsageStats)
    
    def test_empty_prompt_validation(self):
        """Test that empty prompts are rejected."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel'):
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                with pytest.raises(ValueError, match="Prompt cannot be empty"):
                    asyncio.run(client.generate_text(""))
                
                with pytest.raises(ValueError, match="Prompt cannot be empty"):
                    asyncio.run(client.generate_text("   "))
    
    def test_get_stats(self):
        """Test getting statistics."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel'):
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                stats = client.get_stats()
                assert isinstance(stats, APIUsageStats)
                assert stats.total_requests == 0
    
    def test_reset_stats(self):
        """Test resetting statistics."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel'):
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                # Modify stats
                client.stats.total_requests = 10
                client.stats.successful_requests = 8
                
                # Reset
                client.reset_stats()
                
                # Verify reset
                assert client.stats.total_requests == 0
                assert client.stats.successful_requests == 0
    
    def test_check_rate_limit(self):
        """Test rate limit checking."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel'):
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                # Initially should allow
                assert client.check_rate_limit() is True
                
                # Simulate many failures
                client.stats.total_requests = 20
                client.stats.successful_requests = 2
                client.stats.failed_requests = 18
                
                # Should not allow (success rate < 0.3)
                assert client.check_rate_limit() is False


class TestGeminiClientIntegration:
    """Integration tests for GeminiClient (require mocking)."""
    
    @pytest.mark.asyncio
    async def test_generate_text_success(self):
        """Test successful text generation."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel') as mock_model_class:
                # Mock the model and response
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = "Generated response text"
                mock_model.generate_content.return_value = mock_response
                mock_model_class.return_value = mock_model
                
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                # Generate text
                result = await client.generate_text("Test prompt")
                
                # Verify
                assert result == "Generated response text"
                assert client.stats.total_requests == 1
                assert client.stats.successful_requests == 1
    
    @pytest.mark.asyncio
    async def test_generate_structured_json(self):
        """Test structured JSON generation."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel') as mock_model_class:
                # Mock the model and response
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = '{"key": "value", "number": 42}'
                mock_model.generate_content.return_value = mock_response
                mock_model_class.return_value = mock_model
                
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                # Generate structured
                result = await client.generate_structured("Test prompt")
                
                # Verify
                assert isinstance(result, dict)
                assert result["key"] == "value"
                assert result["number"] == 42
    
    @pytest.mark.asyncio
    async def test_generate_with_context(self):
        """Test generation with context."""
        with patch('ai.gemini_client.genai.configure'):
            with patch('ai.gemini_client.genai.GenerativeModel') as mock_model_class:
                # Mock the model and response
                mock_model = Mock()
                mock_response = Mock()
                mock_response.text = "Contextual response"
                mock_model.generate_content.return_value = mock_response
                mock_model_class.return_value = mock_model
                
                client = GeminiClient(api_key="test_key_12345678901234567890")
                
                # Generate with context
                result = await client.generate_with_context(
                    "Main prompt",
                    ["Context 1", "Context 2"]
                )
                
                # Verify
                assert result == "Contextual response"
                
                # Verify context was included in prompt
                call_args = mock_model.generate_content.call_args
                prompt_used = call_args[0][0]
                assert "Context 1" in prompt_used
                assert "Context 2" in prompt_used
                assert "Main prompt" in prompt_used


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
