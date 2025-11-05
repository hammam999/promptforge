# تصميم تطبيق AI Context Agent

## نظرة عامة (Overview)

تطبيق AI Context Agent هو تطبيق سطح مكتب مبني بـ Python يستخدم معمارية متعددة الطبقات (Layered Architecture) لفصل المسؤوليات. يتكون من أربع طبقات رئيسية: طبقة الواجهة (Interface Layer)، طبقة الوكيل الذكي (Agent Layer)، طبقة نموذج الذكاء الاصطناعي (AI Model Layer)، وطبقة الذاكرة والسياق (Memory & Context Layer).

التطبيق يعمل كوكيل ذكي يحول أفكار المشاريع البسيطة إلى برومبتات هندسية متكاملة باستخدام Gemini Flash 2.5 و Agent Lightning و LangChain.

## المعمارية (Architecture)

### البنية العامة

```
┌─────────────────────────────────────────────────────────┐
│              Interface Layer (PyQt6)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐             │
│  │  Input   │  │  Preview │  │ History  │             │
│  │  Panel   │  │  Panel   │  │ Sidebar  │             │
│  └──────────┘  └──────────┘  └──────────┘             │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│         Agent Layer (Agent Lightning + LangChain)       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  Objective   │→ │   Context    │→ │   Prompt     │ │
│  │  Analyzer    │  │   Builder    │  │  Composer    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                           ↓                             │
│                  ┌──────────────┐                      │
│                  │   Prompt     │                      │
│                  │  Verifier    │                      │
│                  └──────────────┘                      │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│       AI Model Layer (Gemini Flash 2.5)                 │
│  ┌──────────────────────────────────────────────────┐  │
│  │     Google Generative AI SDK Integration         │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│    Memory & Context Layer (SQLite + JSON Cache)         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Prompt     │  │   Context    │  │    User      │ │
│  │   History    │  │    Cache     │  │ Preferences  │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```


### نمط المعمارية

التطبيق يتبع **Layered Architecture Pattern** مع **Agent-Based Design** للمكونات الذكية:

1. **Separation of Concerns**: كل طبقة لها مسؤولية واضحة ومحددة
2. **Dependency Inversion**: الطبقات العليا تعتمد على واجهات وليس تطبيقات محددة
3. **Asynchronous Processing**: العمليات الثقيلة تعمل في threads منفصلة
4. **Event-Driven Communication**: التواصل بين المكونات عبر signals/slots في PyQt6

## المكونات والواجهات (Components and Interfaces)

### 1. Interface Layer - طبقة الواجهة

#### MainWindow (النافذة الرئيسية)

المكون الرئيسي للواجهة المبني بـ PyQt6.

**المسؤوليات:**
- إدارة تخطيط الواجهة الرئيسية
- تنسيق التفاعل بين اللوحات المختلفة
- معالجة أحداث المستخدم

**الواجهة:**
```python
class MainWindow(QMainWindow):
    def __init__(self):
        """Initialize main window with all panels"""
        
    def setup_ui(self) -> None:
        """Setup the user interface layout"""
        
    def apply_theme(self, theme: Theme) -> None:
        """Apply dark or light theme"""
        
    def show_notification(self, message: str, level: NotificationLevel) -> None:
        """Display notification to user"""
```

#### InputPanel (لوحة الإدخال)

لوحة إدخال فكرة المشروع.

**المسؤوليات:**
- عرض حقل إدخال النص
- التحقق من صحة الإدخال
- إرسال الطلب للمعالجة

**الواجهة:**
```python
class InputPanel(QWidget):
    # Signals
    generate_requested = pyqtSignal(str)  # Emitted when user requests generation
    
    def __init__(self):
        """Initialize input panel"""
        
    def get_input_text(self) -> str:
        """Get the current input text"""
        
    def validate_input(self) -> bool:
        """Validate input meets requirements"""
        
    def clear_input(self) -> None:
        """Clear the input field"""
        
    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable input during processing"""
```

#### PreviewPanel (لوحة المعاينة)

لوحة عرض البرومبت المُولَّد.

**المسؤوليات:**
- عرض البرومبت بتنسيق منسق
- تطبيق syntax highlighting
- توفير وظائف النسخ والتصدير

**الواجهة:**
```python
class PreviewPanel(QWidget):
    # Signals
    copy_requested = pyqtSignal()
    export_requested = pyqtSignal(str)  # Export format
    
    def __init__(self):
        """Initialize preview panel"""
        
    def set_content(self, content: str, format: ContentFormat) -> None:
        """Set the preview content"""
        
    def apply_syntax_highlighting(self) -> None:
        """Apply syntax highlighting to content"""
        
    def copy_to_clipboard(self) -> None:
        """Copy content to clipboard"""
        
    def export_to_file(self, filepath: str, format: ExportFormat) -> None:
        """Export content to file"""
```


#### HistorySidebar (الشريط الجانبي للسجل)

الشريط الجانبي لعرض البرومبتات السابقة.

**المسؤوليات:**
- عرض قائمة البرومبتات السابقة
- توفير البحث والتصفية
- تحميل البرومبتات المحفوظة

**الواجهة:**
```python
class HistorySidebar(QWidget):
    # Signals
    prompt_selected = pyqtSignal(int)  # Prompt ID
    delete_requested = pyqtSignal(int)
    
    def __init__(self):
        """Initialize history sidebar"""
        
    def load_history(self, prompts: List[PromptRecord]) -> None:
        """Load prompt history"""
        
    def filter_by_type(self, project_type: str) -> None:
        """Filter prompts by project type"""
        
    def search(self, query: str) -> None:
        """Search prompts by keywords"""
        
    def refresh(self) -> None:
        """Refresh the history list"""
```

### 2. Agent Layer - طبقة الوكيل الذكي

#### ObjectiveAnalyzer (محلل الأهداف)

يحلل فكرة المشروع ويستخرج المعلومات الأساسية.

**المسؤوليات:**
- تحليل نص الإدخال
- استخراج نوع المشروع والميزات
- تحديد التقنيات المناسبة
- طرح أسئلة توضيحية عند الحاجة

**الواجهة:**
```python
class ObjectiveAnalyzer:
    def __init__(self, llm_client: GeminiClient):
        """Initialize with LLM client"""
        
    async def analyze(self, project_idea: str) -> AnalysisResult:
        """Analyze project idea and extract objectives"""
        
    def extract_project_type(self, text: str) -> ProjectType:
        """Extract project type from text"""
        
    def identify_features(self, text: str) -> List[Feature]:
        """Identify required features"""
        
    def suggest_technologies(self, project_type: ProjectType, 
                           features: List[Feature]) -> TechStack:
        """Suggest appropriate technology stack"""
        
    def generate_clarifying_questions(self, analysis: AnalysisResult) -> List[str]:
        """Generate questions for ambiguous inputs"""
```

**نموذج البيانات:**
```python
@dataclass
class AnalysisResult:
    project_type: ProjectType
    features: List[Feature]
    target_audience: str
    suggested_tech: TechStack
    confidence_score: float
    needs_clarification: bool
    clarifying_questions: List[str]
```

#### ContextBuilder (بناء السياق)

ينسق السياقات المختلفة باستخدام Agent Lightning.

**المسؤوليات:**
- بناء System Context
- بناء Project Context
- تحديد Constraints
- تنسيق عمل الوكلاء الفرعيين

**الواجهة:**
```python
class ContextBuilder:
    def __init__(self, llm_client: GeminiClient):
        """Initialize with LLM client and agents"""
        
    async def build_context(self, analysis: AnalysisResult) -> ContextPackage:
        """Build complete context package"""
        
    async def build_system_context(self, tech_stack: TechStack) -> SystemContext:
        """Build system-level context"""
        
    async def build_project_context(self, features: List[Feature]) -> ProjectContext:
        """Build project-specific context"""
        
    async def identify_constraints(self, project_type: ProjectType) -> List[Constraint]:
        """Identify technical and business constraints"""
        
    def coordinate_agents(self) -> None:
        """Coordinate multiple Lightning agents"""
```

**نموذج البيانات:**
```python
@dataclass
class ContextPackage:
    system_context: SystemContext
    project_context: ProjectContext
    constraints: List[Constraint]
    metadata: Dict[str, Any]

@dataclass
class SystemContext:
    programming_language: str
    framework: str
    architecture_pattern: str
    development_environment: str

@dataclass
class ProjectContext:
    scope: str
    features: List[Feature]
    data_models: List[str]
    user_roles: List[str]
```


#### PromptComposer (مُركِّب البرومبت)

يدمج جميع المعلومات في برومبت هندسي متكامل.

**المسؤوليات:**
- دمج السياقات المختلفة
- تنسيق البرومبت بصيغة Markdown
- تطبيق قوالب البرومبتات
- ضمان الاتساق والوضوح

**الواجهة:**
```python
class PromptComposer:
    def __init__(self, template_manager: TemplateManager):
        """Initialize with template manager"""
        
    def compose(self, context: ContextPackage, analysis: AnalysisResult) -> str:
        """Compose final prompt from context and analysis"""
        
    def apply_template(self, template_name: str, data: Dict[str, Any]) -> str:
        """Apply a specific template"""
        
    def format_section(self, section_name: str, content: Any) -> str:
        """Format a specific section"""
        
    def ensure_consistency(self, prompt: str) -> str:
        """Ensure prompt consistency and clarity"""
```

**قوالب البرومبتات:**
```markdown
# Project: {project_name}

## Objective:
{objective_description}

## Technology Stack:
- Language: {programming_language}
- Framework: {framework}
- Database: {database}
- Architecture: {architecture_pattern}

## Key Context:
{context_details}

## Constraints:
{constraints_list}

## Implementation Phases:
{phases_list}
```

#### PromptVerifier (مُدقِّق البرومبت)

يتحقق من جودة واكتمال البرومبت المُولَّد.

**المسؤوليات:**
- التحقق من اكتمال الأقسام
- اكتشاف الغموض والثغرات
- التحقق من الاتساق المنطقي
- اقتراح التحسينات

**الواجهة:**
```python
class PromptVerifier:
    def __init__(self, llm_client: GeminiClient):
        """Initialize with LLM client"""
        
    async def verify(self, prompt: str) -> VerificationResult:
        """Verify prompt quality and completeness"""
        
    def check_completeness(self, prompt: str) -> List[Issue]:
        """Check if all required sections are present"""
        
    def detect_ambiguity(self, prompt: str) -> List[Issue]:
        """Detect ambiguous or unclear statements"""
        
    def verify_consistency(self, prompt: str) -> List[Issue]:
        """Verify logical consistency"""
        
    def suggest_improvements(self, issues: List[Issue]) -> List[Suggestion]:
        """Suggest improvements for identified issues"""
```

**نموذج البيانات:**
```python
@dataclass
class VerificationResult:
    is_valid: bool
    issues: List[Issue]
    suggestions: List[Suggestion]
    quality_score: float

@dataclass
class Issue:
    severity: IssueSeverity  # CRITICAL, WARNING, INFO
    section: str
    description: str
    suggestion: str

class IssueSeverity(Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"
```

### 3. AI Model Layer - طبقة نموذج الذكاء الاصطناعي

#### GeminiClient (عميل Gemini)

يدير التواصل مع Gemini Flash 2.5 API.

**المسؤوليات:**
- إدارة الاتصال بـ API
- معالجة الطلبات والردود
- إدارة الأخطاء وإعادة المحاولة
- تتبع الاستخدام والحصص

**الواجهة:**
```python
class GeminiClient:
    def __init__(self, api_key: str, config: GeminiConfig):
        """Initialize Gemini client with API key"""
        
    async def generate_text(self, prompt: str, 
                           generation_config: GenerationConfig) -> str:
        """Generate text response"""
        
    async def generate_structured(self, prompt: str, 
                                  schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate structured JSON response"""
        
    async def generate_with_context(self, prompt: str, 
                                    context: List[str]) -> str:
        """Generate with additional context"""
        
    def handle_error(self, error: Exception) -> None:
        """Handle API errors with retry logic"""
        
    def get_usage_stats(self) -> UsageStats:
        """Get API usage statistics"""
```

**نموذج البيانات:**
```python
@dataclass
class GeminiConfig:
    model_name: str = "gemini-2.0-flash-exp"
    temperature: float = 0.7
    max_tokens: int = 8192
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0

@dataclass
class GenerationConfig:
    temperature: float
    top_p: float
    top_k: int
    max_output_tokens: int
    stop_sequences: List[str]
```

#### LangChainIntegration (تكامل LangChain)

يدير سلاسل LangChain للمعالجة المتقدمة.

**المسؤوليات:**
- إنشاء وإدارة Chains
- إدارة الذاكرة والسياق
- تنسيق عمل الوكلاء
- تتبع التنفيذ

**الواجهة:**
```python
class LangChainIntegration:
    def __init__(self, llm_client: GeminiClient):
        """Initialize with LLM client"""
        
    def create_analysis_chain(self) -> Chain:
        """Create chain for project analysis"""
        
    def create_verification_chain(self) -> Chain:
        """Create chain for prompt verification"""
        
    def create_agent_executor(self, tools: List[Tool]) -> AgentExecutor:
        """Create agent executor with tools"""
        
    def manage_memory(self, conversation_id: str) -> ConversationBufferMemory:
        """Manage conversation memory"""
```


### 4. Memory & Context Layer - طبقة الذاكرة والسياق

#### PromptRepository (مستودع البرومبتات)

يدير تخزين واسترجاع البرومبتات من قاعدة البيانات.

**المسؤوليات:**
- حفظ البرومبتات المُولَّدة
- استرجاع البرومبتات السابقة
- البحث والتصفية
- إدارة العلامات والتصنيفات

**الواجهة:**
```python
class PromptRepository:
    def __init__(self, db_path: str):
        """Initialize with database path"""
        
    def save_prompt(self, prompt: PromptRecord) -> int:
        """Save a prompt and return its ID"""
        
    def get_prompt(self, prompt_id: int) -> Optional[PromptRecord]:
        """Get a prompt by ID"""
        
    def get_all_prompts(self, limit: int = 100, offset: int = 0) -> List[PromptRecord]:
        """Get all prompts with pagination"""
        
    def search_prompts(self, query: str) -> List[PromptRecord]:
        """Search prompts by keywords"""
        
    def filter_by_type(self, project_type: str) -> List[PromptRecord]:
        """Filter prompts by project type"""
        
    def delete_prompt(self, prompt_id: int) -> bool:
        """Delete a prompt"""
        
    def clear_history(self) -> bool:
        """Clear all prompt history"""
```

**نموذج البيانات:**
```python
@dataclass
class PromptRecord:
    id: Optional[int]
    content: str
    project_type: str
    project_name: str
    technology_stack: str
    created_at: datetime
    tags: List[str]
    metadata: Dict[str, Any]
```

#### ContextCache (ذاكرة السياق)

يدير التخزين المؤقت للسياقات المستخدمة بشكل متكرر.

**المسؤوليات:**
- تخزين السياقات المتكررة
- استرجاع السياقات بسرعة
- إدارة صلاحية الذاكرة المؤقتة
- تحسين الأداء

**الواجهة:**
```python
class ContextCache:
    def __init__(self, cache_dir: str, ttl: int = 3600):
        """Initialize with cache directory and TTL"""
        
    def get(self, key: str) -> Optional[Any]:
        """Get cached context"""
        
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set cached context"""
        
    def invalidate(self, key: str) -> None:
        """Invalidate a cache entry"""
        
    def clear(self) -> None:
        """Clear all cache"""
        
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
```

#### PreferenceManager (مدير التفضيلات)

يدير تفضيلات المستخدم والتعلم التفاعلي.

**المسؤوليات:**
- حفظ تفضيلات المستخدم
- تتبع أنماط الاستخدام
- اقتراح التحسينات
- تطبيق التفضيلات تلقائياً

**الواجهة:**
```python
class PreferenceManager:
    def __init__(self, db_path: str):
        """Initialize with database path"""
        
    def get_preferences(self, user_id: str) -> UserPreferences:
        """Get user preferences"""
        
    def update_preference(self, user_id: str, key: str, value: Any) -> None:
        """Update a specific preference"""
        
    def track_usage(self, user_id: str, action: UsageAction) -> None:
        """Track user action for learning"""
        
    def analyze_patterns(self, user_id: str) -> UsagePatterns:
        """Analyze usage patterns"""
        
    def suggest_preferences(self, patterns: UsagePatterns) -> List[PreferenceSuggestion]:
        """Suggest preference updates based on patterns"""
```

**نموذج البيانات:**
```python
@dataclass
class UserPreferences:
    user_id: str
    preferred_languages: List[str]
    preferred_frameworks: List[str]
    architecture_patterns: List[str]
    prompt_style: str
    auto_apply_suggestions: bool
    theme: str

@dataclass
class UsagePatterns:
    most_used_languages: Dict[str, int]
    most_used_project_types: Dict[str, int]
    average_prompt_length: int
    common_features: List[str]
```

## نماذج البيانات (Data Models)

### نموذج المشروع (Project Model)

```python
class ProjectType(Enum):
    WEB_APPLICATION = "web_application"
    DESKTOP_APPLICATION = "desktop_application"
    MOBILE_APPLICATION = "mobile_application"
    API_SERVICE = "api_service"
    CLI_TOOL = "cli_tool"
    LIBRARY = "library"
    DATA_PIPELINE = "data_pipeline"

@dataclass
class Feature:
    name: str
    description: str
    priority: Priority
    complexity: Complexity

class Priority(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class Complexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"

@dataclass
class TechStack:
    language: str
    framework: Optional[str]
    database: Optional[str]
    additional_tools: List[str]
    justification: str

@dataclass
class Constraint:
    type: ConstraintType
    description: str
    impact: str

class ConstraintType(Enum):
    TECHNICAL = "technical"
    BUSINESS = "business"
    PERFORMANCE = "performance"
    SECURITY = "security"
```

### نموذج الواجهة (UI Model)

```python
class Theme(Enum):
    DARK = "dark"
    LIGHT = "light"

class ContentFormat(Enum):
    MARKDOWN = "markdown"
    PLAIN_TEXT = "plain_text"
    HTML = "html"

class ExportFormat(Enum):
    MARKDOWN = "md"
    TEXT = "txt"
    JSON = "json"
    PDF = "pdf"

class NotificationLevel(Enum):
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
```


## معالجة الأخطاء (Error Handling)

### استراتيجية معالجة الأخطاء

التطبيق يستخدم نهج متعدد المستويات لمعالجة الأخطاء:

#### 1. أخطاء واجهة المستخدم (UI Errors)

```python
class UIErrorHandler:
    @staticmethod
    def handle_validation_error(error: ValidationError) -> None:
        """Handle input validation errors"""
        # Display inline error message
        # Highlight problematic field
        # Provide correction suggestions
        
    @staticmethod
    def handle_display_error(error: DisplayError) -> None:
        """Handle display/rendering errors"""
        # Log error
        # Show fallback content
        # Notify user if critical
```

#### 2. أخطاء الوكيل الذكي (Agent Errors)

```python
class AgentErrorHandler:
    @staticmethod
    async def handle_analysis_error(error: AnalysisError) -> AnalysisResult:
        """Handle analysis failures"""
        # Retry with simplified prompt
        # Fall back to rule-based analysis
        # Request user clarification
        
    @staticmethod
    async def handle_generation_error(error: GenerationError) -> str:
        """Handle prompt generation failures"""
        # Retry with different parameters
        # Use cached similar prompts
        # Generate basic template
```

#### 3. أخطاء API (API Errors)

```python
class APIErrorHandler:
    @staticmethod
    async def handle_api_error(error: APIError) -> None:
        """Handle Gemini API errors"""
        if isinstance(error, RateLimitError):
            # Wait and retry with exponential backoff
            await asyncio.sleep(error.retry_after)
            # Retry request
        elif isinstance(error, AuthenticationError):
            # Notify user about invalid API key
            # Prompt for new API key
        elif isinstance(error, TimeoutError):
            # Retry with shorter timeout
            # Fall back to cached response
        else:
            # Log error
            # Show user-friendly message
            
    @staticmethod
    def implement_retry_logic(func: Callable, max_retries: int = 3) -> Any:
        """Implement exponential backoff retry"""
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                wait_time = 2 ** attempt
                time.sleep(wait_time)
```

#### 4. أخطاء قاعدة البيانات (Database Errors)

```python
class DatabaseErrorHandler:
    @staticmethod
    def handle_connection_error(error: ConnectionError) -> None:
        """Handle database connection errors"""
        # Attempt reconnection
        # Use in-memory fallback
        # Notify user
        
    @staticmethod
    def handle_query_error(error: QueryError) -> None:
        """Handle query execution errors"""
        # Log error details
        # Rollback transaction
        # Return empty result with error flag
```

### تسجيل الأخطاء (Error Logging)

```python
import logging
from pathlib import Path

class ErrorLogger:
    def __init__(self, log_dir: Path):
        self.logger = logging.getLogger("AIContextAgent")
        self.setup_logging(log_dir)
        
    def setup_logging(self, log_dir: Path) -> None:
        """Setup logging configuration"""
        log_file = log_dir / "app.log"
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.setLevel(logging.INFO)
        
    def log_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """Log error with context"""
        self.logger.error(
            f"Error: {str(error)}, Context: {context}",
            exc_info=True
        )
```

## استراتيجية الاختبار (Testing Strategy)

### 1. اختبارات الوحدة (Unit Tests)

اختبار كل مكون بشكل منفصل:

```python
# tests/test_objective_analyzer.py
import pytest
from unittest.mock import Mock, AsyncMock

class TestObjectiveAnalyzer:
    @pytest.fixture
    def analyzer(self):
        mock_client = Mock()
        return ObjectiveAnalyzer(mock_client)
        
    @pytest.mark.asyncio
    async def test_analyze_web_project(self, analyzer):
        """Test analyzing a web project idea"""
        idea = "تطبيق ويب لإدارة المهام"
        result = await analyzer.analyze(idea)
        
        assert result.project_type == ProjectType.WEB_APPLICATION
        assert len(result.features) > 0
        assert result.confidence_score > 0.7
        
    @pytest.mark.asyncio
    async def test_analyze_ambiguous_input(self, analyzer):
        """Test handling ambiguous input"""
        idea = "تطبيق"
        result = await analyzer.analyze(idea)
        
        assert result.needs_clarification == True
        assert len(result.clarifying_questions) > 0
```

### 2. اختبارات التكامل (Integration Tests)

اختبار التفاعل بين المكونات:

```python
# tests/test_prompt_generation_flow.py
import pytest

class TestPromptGenerationFlow:
    @pytest.mark.asyncio
    async def test_full_generation_flow(self, app_context):
        """Test complete prompt generation flow"""
        # Arrange
        idea = "نظام إدارة مخزون لمتجر إلكتروني"
        
        # Act
        analyzer = ObjectiveAnalyzer(app_context.gemini_client)
        analysis = await analyzer.analyze(idea)
        
        builder = ContextBuilder(app_context.gemini_client)
        context = await builder.build_context(analysis)
        
        composer = PromptComposer(app_context.template_manager)
        prompt = composer.compose(context, analysis)
        
        verifier = PromptVerifier(app_context.gemini_client)
        verification = await verifier.verify(prompt)
        
        # Assert
        assert verification.is_valid == True
        assert len(prompt) > 100
        assert "Technology Stack" in prompt
```

### 3. اختبارات الواجهة (UI Tests)

اختبار واجهة المستخدم:

```python
# tests/test_ui.py
import pytest
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt

class TestMainWindow:
    def test_input_validation(self, qtbot, main_window):
        """Test input field validation"""
        input_panel = main_window.input_panel
        
        # Test empty input
        input_panel.input_field.clear()
        assert input_panel.validate_input() == False
        
        # Test valid input
        input_panel.input_field.setText("تطبيق ويب")
        assert input_panel.validate_input() == True
        
    def test_generate_button_click(self, qtbot, main_window):
        """Test generate button functionality"""
        with qtbot.waitSignal(main_window.input_panel.generate_requested):
            QTest.mouseClick(
                main_window.input_panel.generate_button,
                Qt.MouseButton.LeftButton
            )
```

### 4. اختبارات الأداء (Performance Tests)

اختبار أداء التطبيق:

```python
# tests/test_performance.py
import pytest
import time

class TestPerformance:
    @pytest.mark.asyncio
    async def test_generation_speed(self, app_context):
        """Test prompt generation completes within time limit"""
        idea = "تطبيق موبايل للتجارة الإلكترونية"
        
        start_time = time.time()
        # Run full generation flow
        result = await app_context.generate_prompt(idea)
        end_time = time.time()
        
        duration = end_time - start_time
        assert duration < 15.0  # Must complete within 15 seconds
        
    def test_ui_responsiveness(self, qtbot, main_window):
        """Test UI remains responsive during processing"""
        # Simulate long-running operation
        # Verify UI thread is not blocked
        assert main_window.isEnabled() == True
```


## التدفق التفصيلي (Detailed Flow)

### تدفق توليد البرومبت (Prompt Generation Flow)

```mermaid
sequenceDiagram
    participant User
    participant InputPanel
    participant MainWindow
    participant ObjectiveAnalyzer
    participant ContextBuilder
    participant GeminiClient
    participant PromptComposer
    participant PromptVerifier
    participant PreviewPanel
    participant PromptRepository

    User->>InputPanel: Enter project idea
    User->>InputPanel: Click "Generate"
    InputPanel->>InputPanel: Validate input
    InputPanel->>MainWindow: Emit generate_requested signal
    MainWindow->>MainWindow: Disable UI, show progress
    
    MainWindow->>ObjectiveAnalyzer: analyze(project_idea)
    ObjectiveAnalyzer->>GeminiClient: generate_text(analysis_prompt)
    GeminiClient-->>ObjectiveAnalyzer: analysis_response
    ObjectiveAnalyzer-->>MainWindow: AnalysisResult
    
    alt Needs Clarification
        MainWindow->>User: Show clarifying questions
        User->>MainWindow: Provide answers
        MainWindow->>ObjectiveAnalyzer: analyze(updated_idea)
    end
    
    MainWindow->>ContextBuilder: build_context(analysis)
    ContextBuilder->>GeminiClient: generate_structured(context_prompt)
    GeminiClient-->>ContextBuilder: context_data
    ContextBuilder-->>MainWindow: ContextPackage
    
    MainWindow->>PromptComposer: compose(context, analysis)
    PromptComposer-->>MainWindow: generated_prompt
    
    MainWindow->>PromptVerifier: verify(generated_prompt)
    PromptVerifier->>GeminiClient: generate_text(verification_prompt)
    GeminiClient-->>PromptVerifier: verification_response
    PromptVerifier-->>MainWindow: VerificationResult
    
    alt Has Critical Issues
        MainWindow->>PromptComposer: compose(with_fixes)
        PromptComposer-->>MainWindow: fixed_prompt
    end
    
    MainWindow->>PreviewPanel: set_content(prompt)
    MainWindow->>PromptRepository: save_prompt(prompt_record)
    MainWindow->>MainWindow: Enable UI, hide progress
    MainWindow->>User: Display generated prompt
```

### تدفق التكامل مع IDE (IDE Integration Flow)

```mermaid
sequenceDiagram
    participant User
    participant PreviewPanel
    participant ClipboardManager
    participant WebSocketBridge
    participant IDE

    User->>PreviewPanel: Click "Copy"
    PreviewPanel->>ClipboardManager: copy_to_clipboard(prompt)
    ClipboardManager->>System: Set clipboard content
    ClipboardManager-->>PreviewPanel: Success notification
    
    alt WebSocket Connected
        ClipboardManager->>WebSocketBridge: send_prompt(prompt)
        WebSocketBridge->>IDE: WebSocket message
        IDE-->>WebSocketBridge: Acknowledgment
        WebSocketBridge-->>PreviewPanel: IDE sync success
    end
    
    PreviewPanel->>User: Show success message
```

## هيكل المشروع (Project Structure)

```
ai-context-agent/
├── src/
│   ├── main.py                      # Entry point
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py              # Application settings
│   │   └── constants.py             # Constants
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py           # Main window
│   │   ├── input_panel.py           # Input panel
│   │   ├── preview_panel.py         # Preview panel
│   │   ├── history_sidebar.py       # History sidebar
│   │   ├── themes.py                # Theme definitions
│   │   └── syntax_highlighter.py    # Syntax highlighting
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── objective_analyzer.py    # Objective analyzer
│   │   ├── context_builder.py       # Context builder
│   │   ├── prompt_composer.py       # Prompt composer
│   │   └── prompt_verifier.py       # Prompt verifier
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── gemini_client.py         # Gemini API client
│   │   └── langchain_integration.py # LangChain integration
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── prompt_repository.py     # Prompt repository
│   │   ├── context_cache.py         # Context cache
│   │   ├── preference_manager.py    # Preference manager
│   │   └── database.py              # Database setup
│   ├── models/
│   │   ├── __init__.py
│   │   ├── project.py               # Project models
│   │   ├── prompt.py                # Prompt models
│   │   └── preferences.py           # Preference models
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── error_handler.py         # Error handling
│   │   ├── logger.py                # Logging
│   │   └── validators.py            # Input validators
│   └── integration/
│       ├── __init__.py
│       ├── clipboard_manager.py     # Clipboard operations
│       ├── websocket_bridge.py      # WebSocket bridge
│       └── file_watcher.py          # File watcher
├── tests/
│   ├── __init__.py
│   ├── test_objective_analyzer.py
│   ├── test_context_builder.py
│   ├── test_prompt_composer.py
│   ├── test_ui.py
│   └── test_integration.py
├── resources/
│   ├── templates/                   # Prompt templates
│   ├── themes/                      # UI themes
│   └── icons/                       # Application icons
├── data/
│   ├── prompts.db                   # SQLite database
│   └── cache/                       # Cache directory
├── docs/
│   ├── architecture.md
│   ├── api.md
│   └── user_guide.md
├── requirements.txt                 # Python dependencies
├── pyproject.toml                   # Poetry configuration
├── .env.example                     # Environment variables template
└── README.md
```

## التبعيات التقنية (Technical Dependencies)

### المكتبات الأساسية

```toml
[tool.poetry.dependencies]
python = "^3.10"
PyQt6 = "^6.6.0"
google-generativeai = "^0.3.0"
langchain = "^0.1.0"
langchain-google-genai = "^0.0.6"
aiosqlite = "^0.19.0"
pyperclip = "^1.8.2"
watchdog = "^3.0.0"
websockets = "^12.0"
pydantic = "^2.5.0"
python-dotenv = "^1.0.0"
aiohttp = "^3.9.0"

[tool.poetry.dev-dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"
pytest-qt = "^4.2.0"
pytest-cov = "^4.1.0"
black = "^23.12.0"
mypy = "^1.7.0"
ruff = "^0.1.0"
```

## الأمان (Security)

### إدارة مفاتيح API

```python
# config/settings.py
from pathlib import Path
from dotenv import load_dotenv
import os

class Settings:
    def __init__(self):
        # Load from .env file
        env_path = Path('.env')
        load_dotenv(env_path)
        
        # Get API key from environment
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment")
            
    def validate_api_key(self) -> bool:
        """Validate API key format"""
        return len(self.gemini_api_key) > 20
```

### تشفير البيانات الحساسة

```python
from cryptography.fernet import Fernet

class SecureStorage:
    def __init__(self, key: bytes):
        self.cipher = Fernet(key)
        
    def encrypt(self, data: str) -> bytes:
        """Encrypt sensitive data"""
        return self.cipher.encrypt(data.encode())
        
    def decrypt(self, encrypted_data: bytes) -> str:
        """Decrypt sensitive data"""
        return self.cipher.decrypt(encrypted_data).decode()
```

## الأداء والتحسين (Performance Optimization)

### 1. التخزين المؤقت (Caching)

- استخدام ذاكرة مؤقتة للسياقات المتكررة
- تخزين نتائج التحليل للمشاريع المشابهة
- تقليل استدعاءات API بنسبة 30%

### 2. المعالجة غير المتزامنة (Async Processing)

- جميع عمليات API تعمل بشكل غير متزامن
- واجهة المستخدم تبقى مستجيبة دائماً
- استخدام QThread لعمليات الخلفية

### 3. تحسين قاعدة البيانات (Database Optimization)

```sql
-- Indexes for faster queries
CREATE INDEX idx_prompts_created_at ON prompts(created_at);
CREATE INDEX idx_prompts_project_type ON prompts(project_type);
CREATE INDEX idx_prompts_tags ON prompts_tags(tag);

-- Full-text search
CREATE VIRTUAL TABLE prompts_fts USING fts5(content, project_name);
```

## قابلية التوسع (Extensibility)

### نظام الإضافات (Plugin System)

```python
class PluginInterface:
    """Interface for plugins"""
    
    def on_prompt_generated(self, prompt: str) -> str:
        """Hook called after prompt generation"""
        pass
        
    def on_analysis_complete(self, analysis: AnalysisResult) -> AnalysisResult:
        """Hook called after analysis"""
        pass

class PluginManager:
    def __init__(self):
        self.plugins: List[PluginInterface] = []
        
    def register_plugin(self, plugin: PluginInterface) -> None:
        """Register a new plugin"""
        self.plugins.append(plugin)
        
    def execute_hook(self, hook_name: str, *args, **kwargs) -> Any:
        """Execute plugin hooks"""
        result = args[0] if args else None
        for plugin in self.plugins:
            hook = getattr(plugin, hook_name, None)
            if hook:
                result = hook(result, *args[1:], **kwargs)
        return result
```

## الاعتبارات المستقبلية (Future Considerations)

1. **دعم نماذج متعددة**: إضافة دعم لـ Claude و GPT-4
2. **وضع Offline**: استخدام نماذج محلية صغيرة
3. **مشاركة البرومبتات**: نظام مشاركة مع الفريق
4. **شرح البرومبت**: ميزة "Explain Prompt"
5. **تحسين تلقائي**: ميزة "Auto-Refine"
6. **تصدير متقدم**: تصدير إلى PDF مع تنسيق احترافي
7. **تكامل CI/CD**: دمج مع أنظمة التطوير المستمر

#### PromptComposer (مُركِّب البرومبت)

يدمج جميع المكونات في برومبت هندسي متكامل.

**المسؤوليات:**
- دمج السياقات المختلفة
- تنسيق البرومبت بصيغة Markdown
- تطبيق قوالب البرومبتات
- إضافة الأمثلة والتوضيحات

**الواجهة:**
```python
class PromptComposer:
    def __init__(self, template_manager: TemplateManager):
        """Initialize with template manager"""
        
    def compose(self, context: ContextPackage, analysis: AnalysisResult) -> str:
        """Compose final prompt from context and analysis"""
        
    def apply_template(self, template_name: str, data: Dict[str, Any]) -> str:
        """Apply a specific template"""
        
    def format_markdown(self, content: str) -> str:
        """Format content as Markdown"""
        
    def add_examples(self, prompt: str, project_type: ProjectType) -> str:
        """Add relevant examples to prompt"""
```

#### PromptVerifier (مُدقِّق البرومبت)

يتحقق من جودة واكتمال البرومبت المُولَّد.

**المسؤوليات:**
- التحقق من اكتمال الأقسام
- اكتشاف الغموض والثغرات
- التحقق من الاتساق المنطقي
- اقتراح التحسينات

**الواجهة:**
```python
class PromptVerifier:
    def __init__(self, llm_client: GeminiClient):
        """Initialize with LLM client"""
        
    async def verify(self, prompt: str) -> VerificationResult:
        """Verify prompt quality and completeness"""
        
    def check_completeness(self, prompt: str) -> List[Issue]:
        """Check if all required sections are present"""
        
    def detect_ambiguity(self, prompt: str) -> List[Issue]:
        """Detect ambiguous or unclear statements"""
        
    def verify_consistency(self, prompt: str) -> List[Issue]:
        """Verify logical consistency"""
        
    def suggest_improvements(self, issues: List[Issue]) -> List[Suggestion]:
        """Suggest improvements for identified issues"""
```

**نموذج البيانات:**
```python
@dataclass
class VerificationResult:
    is_valid: bool
    issues: List[Issue]
    suggestions: List[Suggestion]
    quality_score: float

@dataclass
class Issue:
    severity: IssueSeverity  # CRITICAL, WARNING, INFO
    section: str
    description: str
    suggestion: str

class IssueSeverity(Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"
```

### 3. AI Model Layer - طبقة نموذج الذكاء الاصطناعي

#### GeminiClient (عميل Gemini)

يدير الاتصال مع Gemini Flash 2.5 API.

**المسؤوليات:**
- إدارة المصادقة مع API
- إرسال الطلبات واستقبال الردود
- معالجة الأخطاء وإعادة المحاولة
- إدارة معدل الطلبات (Rate Limiting)

**الواجهة:**
```python
class GeminiClient:
    def __init__(self, api_key: str, config: GeminiConfig):
        """Initialize with API key and configuration"""
        
    async def generate_text(self, prompt: str, 
                           generation_config: GenerationConfig) -> str:
        """Generate text response"""
        
    async def generate_structured(self, prompt: str, 
                                  schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate structured JSON response"""
        
    async def analyze_with_context(self, prompt: str, 
                                   context: List[str]) -> str:
        """Generate with additional context"""
        
    def handle_error(self, error: Exception) -> None:
        """Handle API errors with retry logic"""
        
    def check_rate_limit(self) -> bool:
        """Check if rate limit allows request"""
```

**نموذج البيانات:**
```python
@dataclass
class GeminiConfig:
    model_name: str = "gemini-2.0-flash-exp"
    temperature: float = 0.7
    max_tokens: int = 8192
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0

@dataclass
class GenerationConfig:
    temperature: float
    top_p: float
    top_k: int
    max_output_tokens: int
    stop_sequences: List[str]
```


### 4. Memory & Context Layer - طبقة الذاكرة والسياق

#### PromptRepository (مستودع البرومبتات)

يدير تخزين واسترجاع البرومبتات من قاعدة البيانات.

**المسؤوليات:**
- حفظ البرومبتات المُولَّدة
- استرجاع البرومبتات السابقة
- البحث والتصفية
- إدارة العلامات والتصنيفات

**الواجهة:**
```python
class PromptRepository:
    def __init__(self, db_path: str):
        """Initialize with database path"""
        
    def save_prompt(self, prompt: PromptRecord) -> int:
        """Save a prompt and return its ID"""
        
    def get_prompt(self, prompt_id: int) -> Optional[PromptRecord]:
        """Get a prompt by ID"""
        
    def get_all_prompts(self, limit: int = 100, offset: int = 0) -> List[PromptRecord]:
        """Get all prompts with pagination"""
        
    def search_prompts(self, query: str) -> List[PromptRecord]:
        """Search prompts by keywords"""
        
    def filter_by_type(self, project_type: str) -> List[PromptRecord]:
        """Filter prompts by project type"""
        
    def delete_prompt(self, prompt_id: int) -> bool:
        """Delete a prompt"""
        
    def clear_history(self) -> bool:
        """Clear all prompt history"""
```

**نموذج البيانات:**
```python
@dataclass
class PromptRecord:
    id: Optional[int]
    content: str
    project_idea: str
    project_type: str
    tech_stack: str
    created_at: datetime
    tags: List[str]
    quality_score: float
```

#### ContextCache (ذاكرة السياق)

يدير التخزين المؤقت للسياقات المستخدمة بشكل متكرر.

**المسؤوليات:**
- تخزين السياقات الشائعة
- استرجاع السياقات بسرعة
- إدارة صلاحية الذاكرة المؤقتة
- تحسين الأداء

**الواجهة:**
```python
class ContextCache:
    def __init__(self, cache_dir: str, ttl: int = 3600):
        """Initialize with cache directory and TTL"""
        
    def get(self, key: str) -> Optional[Any]:
        """Get cached context"""
        
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set cached context"""
        
    def invalidate(self, key: str) -> None:
        """Invalidate a cache entry"""
        
    def clear(self) -> None:
        """Clear all cache"""
        
    def get_stats(self) -> CacheStats:
        """Get cache statistics"""
```

#### PreferenceManager (مدير التفضيلات)

يدير تفضيلات المستخدم والتعلم التفاعلي.

**المسؤوليات:**
- تخزين تفضيلات المستخدم
- تتبع أنماط الاستخدام
- اقتراح التحسينات
- تطبيق التفضيلات تلقائياً

**الواجهة:**
```python
class PreferenceManager:
    def __init__(self, db_path: str):
        """Initialize with database path"""
        
    def get_preferences(self) -> UserPreferences:
        """Get user preferences"""
        
    def update_preference(self, key: str, value: Any) -> None:
        """Update a specific preference"""
        
    def track_usage(self, event: UsageEvent) -> None:
        """Track usage event for learning"""
        
    def analyze_patterns(self) -> UsagePatterns:
        """Analyze usage patterns"""
        
    def suggest_preferences(self) -> List[PreferenceSuggestion]:
        """Suggest preference updates based on usage"""
```

**نموذج البيانات:**
```python
@dataclass
class UserPreferences:
    preferred_languages: List[str]
    preferred_frameworks: List[str]
    architecture_style: str
    prompt_style: str
    auto_apply_suggestions: bool
    theme: str

@dataclass
class UsageEvent:
    event_type: str
    timestamp: datetime
    data: Dict[str, Any]

@dataclass
class UsagePatterns:
    most_used_languages: List[Tuple[str, int]]
    most_used_project_types: List[Tuple[str, int]]
    average_prompt_length: int
    generation_frequency: float
```

## نماذج البيانات (Data Models)

### قاعدة البيانات SQLite

```sql
-- Prompts table
CREATE TABLE prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    project_idea TEXT NOT NULL,
    project_type VARCHAR(50),
    tech_stack TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quality_score REAL,
    metadata JSON
);

-- Tags table
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL
);

-- Prompt tags junction table
CREATE TABLE prompt_tags (
    prompt_id INTEGER,
    tag_id INTEGER,
    FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (prompt_id, tag_id)
);

-- User preferences table
CREATE TABLE user_preferences (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Usage events table
CREATE TABLE usage_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    data JSON
);

-- Indexes for performance
CREATE INDEX idx_prompts_created_at ON prompts(created_at DESC);
CREATE INDEX idx_prompts_project_type ON prompts(project_type);
CREATE INDEX idx_usage_events_timestamp ON usage_events(timestamp DESC);
```

