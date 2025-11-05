"""Gemini API client for interacting with Google's Gemini model."""

import asyncio
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from config.settings import get_settings
from config.constants import GEMINI_MODEL_NAME, GEMINI_DEFAULT_TEMPERATURE, GEMINI_MAX_TOKENS


@dataclass
class GeminiConfig:
    """Configuration for Gemini API client.
    
    Attributes:
        model_name: Name of the Gemini model to use
        temperature: Sampling temperature (0.0-1.0)
        max_tokens: Maximum output tokens
        timeout: Request timeout in seconds
        max_retries: Maximum number of retry attempts
        retry_delay: Initial retry delay in seconds
    """
    model_name: str = GEMINI_MODEL_NAME
    temperature: float = GEMINI_DEFAULT_TEMPERATURE
    max_tokens: int = GEMINI_MAX_TOKENS
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0


@dataclass
class APIUsageStats:
    """Statistics for API usage tracking.
    
    Attributes:
        total_requests: Total number of requests made
        successful_requests: Number of successful requests
        failed_requests: Number of failed requests
        total_tokens: Total tokens used (approximate)
        total_time: Total time spent on requests (seconds)
        average_time: Average request time (seconds)
    """
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_tokens: int = 0
    total_time: float = 0.0
    
    @property
    def average_time(self) -> float:
        """Calculate average request time."""
        if self.total_requests == 0:
            return 0.0
        return self.total_time / self.total_requests
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.total_requests == 0:
            return 0.0
        return self.successful_requests / self.total_requests


class GeminiClient:
    """Client for interacting with Google's Gemini API.
    
    Provides text generation with retry logic, error handling, and usage tracking.
    """
    
    def __init__(self, api_key: Optional[str] = None, config: Optional[GeminiConfig] = None) -> None:
        """Initialize Gemini client.
        
        Args:
            api_key: Gemini API key. If None, uses settings.
            config: Client configuration. If None, uses defaults.
        """
        settings = get_settings()
        self.api_key = api_key or settings.gemini_api_key
        self.config = config or GeminiConfig()
        self.stats = APIUsageStats()
        
        # Validate API key
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Initialize model
        self.model = genai.GenerativeModel(self.config.model_name)
    
    async def generate_text(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text response from prompt.
        
        Args:
            prompt: Input prompt text
            temperature: Sampling temperature (overrides config)
            max_tokens: Maximum output tokens (overrides config)
            
        Returns:
            Generated text response
            
        Raises:
            ValueError: If prompt is empty
            Exception: If generation fails after retries
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        
        # Prepare generation config
        gen_config = GenerationConfig(
            temperature=temperature or self.config.temperature,
            max_output_tokens=max_tokens or self.config.max_tokens
        )
        
        # Generate with retry logic
        return await self._generate_with_retry(prompt, gen_config)
    
    async def generate_structured(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """Generate structured JSON response.
        
        Args:
            prompt: Input prompt text
            schema: Expected JSON schema (optional)
            temperature: Sampling temperature (overrides config)
            
        Returns:
            Parsed JSON response as dictionary
            
        Raises:
            ValueError: If prompt is empty or response is not valid JSON
            Exception: If generation fails after retries
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        
        # Add JSON instruction to prompt
        json_prompt = f"{prompt}\n\nPlease respond with valid JSON only."
        if schema:
            json_prompt += f"\n\nExpected schema: {schema}"
        
        # Generate text
        response_text = await self.generate_text(json_prompt, temperature=temperature)
        
        # Parse JSON
        import json
        try:
            # Try to extract JSON from markdown code blocks
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}")
    
    async def generate_with_context(
        self,
        prompt: str,
        context: List[str],
        temperature: Optional[float] = None
    ) -> str:
        """Generate text with additional context.
        
        Args:
            prompt: Main prompt text
            context: List of context strings to prepend
            temperature: Sampling temperature (overrides config)
            
        Returns:
            Generated text response
        """
        # Build contextual prompt
        context_text = "\n\n".join(context)
        full_prompt = f"Context:\n{context_text}\n\n{prompt}"
        
        return await self.generate_text(full_prompt, temperature=temperature)
    
    async def _generate_with_retry(
        self,
        prompt: str,
        gen_config: GenerationConfig
    ) -> str:
        """Generate text with exponential backoff retry logic.
        
        Args:
            prompt: Input prompt
            gen_config: Generation configuration
            
        Returns:
            Generated text
            
        Raises:
            Exception: If all retries fail
        """
        last_error = None
        retry_delay = self.config.retry_delay
        
        for attempt in range(self.config.max_retries):
            try:
                # Track request
                self.stats.total_requests += 1
                start_time = time.time()
                
                # Generate (run in thread pool since it's blocking)
                loop = asyncio.get_event_loop()
                response = await asyncio.wait_for(
                    loop.run_in_executor(
                        None,
                        lambda: self.model.generate_content(
                            prompt,
                            generation_config=gen_config
                        )
                    ),
                    timeout=self.config.timeout
                )
                
                # Track success
                elapsed = time.time() - start_time
                self.stats.successful_requests += 1
                self.stats.total_time += elapsed
                
                # Estimate tokens (rough approximation)
                self.stats.total_tokens += len(prompt.split()) + len(response.text.split())
                
                return response.text
            
            except asyncio.TimeoutError:
                last_error = Exception(f"Request timed out after {self.config.timeout}s")
                self.stats.failed_requests += 1
            
            except Exception as e:
                last_error = e
                self.stats.failed_requests += 1
                
                # Check if error is retryable
                error_str = str(e).lower()
                if any(x in error_str for x in ["rate limit", "quota", "429", "503", "timeout"]):
                    # Retryable error
                    if attempt < self.config.max_retries - 1:
                        await asyncio.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                else:
                    # Non-retryable error, raise immediately
                    raise
            
            # If we get here, we're retrying
            if attempt < self.config.max_retries - 1:
                await asyncio.sleep(retry_delay)
                retry_delay *= 2
        
        # All retries failed
        raise Exception(f"Failed after {self.config.max_retries} attempts: {last_error}")
    
    def get_stats(self) -> APIUsageStats:
        """Get API usage statistics.
        
        Returns:
            Current usage statistics
        """
        return self.stats
    
    def reset_stats(self) -> None:
        """Reset usage statistics."""
        self.stats = APIUsageStats()
    
    def check_rate_limit(self) -> bool:
        """Check if rate limit allows request.
        
        This is a simple implementation. In production, you'd want
        more sophisticated rate limiting.
        
        Returns:
            True if request is allowed, False otherwise
        """
        # Simple check: if success rate is very low, might be rate limited
        if self.stats.total_requests > 10 and self.stats.success_rate < 0.3:
            return False
        return True


# Global client instance
_client_instance: Optional[GeminiClient] = None


def get_gemini_client(api_key: Optional[str] = None) -> GeminiClient:
    """Get or create global Gemini client instance.
    
    Args:
        api_key: Optional API key. If None, uses settings.
        
    Returns:
        GeminiClient instance
    """
    global _client_instance
    if _client_instance is None:
        _client_instance = GeminiClient(api_key=api_key)
    return _client_instance
