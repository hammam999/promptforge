"""Application settings and configuration management."""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self) -> None:
        """Initialize settings by loading from .env file."""
        # Load from .env file
        env_path = Path('.env')
        if env_path.exists():
            load_dotenv(env_path)
        
        # API Configuration
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', '')
        
        # Application Settings
        self.app_name = os.getenv('APP_NAME', 'AI Context Agent')
        self.app_version = os.getenv('APP_VERSION', '0.1.0')
        self.debug = os.getenv('DEBUG', 'false').lower() == 'true'
        
        # Database Configuration
        self.database_path = Path(os.getenv('DATABASE_PATH', 'data/prompts.db'))
        
        # Cache Configuration
        self.cache_dir = Path(os.getenv('CACHE_DIR', 'data/cache'))
        self.cache_ttl = int(os.getenv('CACHE_TTL', '3600'))
        
        # UI Configuration
        self.default_theme = os.getenv('DEFAULT_THEME', 'dark')
        self.window_width = int(os.getenv('WINDOW_WIDTH', '1280'))
        self.window_height = int(os.getenv('WINDOW_HEIGHT', '800'))
        
        # API Configuration
        self.api_timeout = int(os.getenv('API_TIMEOUT', '30'))
        self.api_max_retries = int(os.getenv('API_MAX_RETRIES', '3'))
        self.api_retry_delay = float(os.getenv('API_RETRY_DELAY', '1.0'))
        
        # Generation Configuration
        self.max_prompt_length = int(os.getenv('MAX_PROMPT_LENGTH', '5000'))
        self.min_prompt_length = int(os.getenv('MIN_PROMPT_LENGTH', '10'))
        self.generation_timeout = int(os.getenv('GENERATION_TIMEOUT', '15'))
        
        # Logging Configuration
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        self.log_dir = Path(os.getenv('LOG_DIR', 'logs'))
        
        # Create necessary directories
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def validate_api_key(self) -> bool:
        """Validate that API key is present and has minimum length.
        
        Returns:
            bool: True if API key is valid, False otherwise
        """
        return bool(self.gemini_api_key) and len(self.gemini_api_key) > 20
    
    def get_database_url(self) -> str:
        """Get database connection URL.
        
        Returns:
            str: SQLite database URL
        """
        return f"sqlite:///{self.database_path}"


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create global settings instance.
    
    Returns:
        Settings: Global settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
