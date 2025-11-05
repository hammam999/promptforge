"""Application constants."""

from enum import Enum


class ProjectType(Enum):
    """Project type enumeration."""
    WEB_APPLICATION = "web_application"
    DESKTOP_APPLICATION = "desktop_application"
    MOBILE_APPLICATION = "mobile_application"
    API_SERVICE = "api_service"
    CLI_TOOL = "cli_tool"
    LIBRARY = "library"
    DATA_PIPELINE = "data_pipeline"


class Priority(Enum):
    """Feature priority enumeration."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Complexity(Enum):
    """Feature complexity enumeration."""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


class ConstraintType(Enum):
    """Constraint type enumeration."""
    TECHNICAL = "technical"
    BUSINESS = "business"
    PERFORMANCE = "performance"
    SECURITY = "security"


class Theme(Enum):
    """UI theme enumeration."""
    DARK = "dark"
    LIGHT = "light"


class ContentFormat(Enum):
    """Content format enumeration."""
    MARKDOWN = "markdown"
    PLAIN_TEXT = "plain_text"
    HTML = "html"


class ExportFormat(Enum):
    """Export format enumeration."""
    MARKDOWN = "md"
    TEXT = "txt"
    JSON = "json"
    PDF = "pdf"


class NotificationLevel(Enum):
    """Notification level enumeration."""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"


class IssueSeverity(Enum):
    """Issue severity enumeration."""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


# Gemini Model Configuration
GEMINI_MODEL_NAME = "gemini-2.0-flash-exp"
GEMINI_DEFAULT_TEMPERATURE = 0.7
GEMINI_MAX_TOKENS = 8192

# UI Constants
MIN_WINDOW_WIDTH = 1024
MIN_WINDOW_HEIGHT = 768
SPLITTER_SIZES = [300, 700, 300]  # Left sidebar, center, right sidebar

# Validation Constants
MIN_INPUT_LENGTH = 10
MAX_INPUT_LENGTH = 5000

# Cache Constants
DEFAULT_CACHE_TTL = 3600  # 1 hour in seconds

# Database Constants
DB_VERSION = 1
