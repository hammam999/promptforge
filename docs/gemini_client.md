# عميل Gemini API - Gemini Client

توثيق شامل لعميل Gemini API في تطبيق AI Context Agent.

## نظرة عامة

عميل Gemini يوفر:
- ✅ تكامل كامل مع Gemini 2.0 Flash API
- ✅ Retry logic مع exponential backoff
- ✅ معالجة أخطاء شاملة
- ✅ Timeout handling
- ✅ تتبع استخدام API وإحصائيات
- ✅ دعم أنماط مختلفة (text, JSON, contextual)

## المكونات

### 1. GeminiConfig - إعدادات العميل

```python
@dataclass
class GeminiConfig:
    model_name: str = "gemini-2.0-flash-exp"
    temperature: float = 0.7
    max_tokens: int = 8192
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
```

**الحقول:**
- `model_name`: اسم نموذج Gemini
- `temperature`: درجة الحرارة للتوليد (0.0-1.0)
- `max_tokens`: الحد الأقصى للـ tokens
- `timeout`: مهلة الطلب بالثواني
- `max_retries`: عدد محاولات إعادة المحاولة
- `retry_delay`: التأخير الأولي بين المحاولات

**مثال:**
```python
from ai.gemini_client import GeminiConfig

# إعدادات افتراضية
config = GeminiConfig()

# إعدادات مخصصة
custom_config = GeminiConfig(
    temperature=0.5,
    max_tokens=4096,
    timeout=60,
    max_retries=5
)
```

### 2. APIUsageStats - إحصائيات الاستخدام

```python
@dataclass
class APIUsageStats:
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_tokens: int = 0
    total_time: float = 0.0
    
    @property
    def average_time(self) -> float
    
    @property
    def success_rate(self) -> float
```

**الخصائص المحسوبة:**
- `average_time`: متوسط وقت الطلب
- `success_rate`: نسبة النجاح (0.0-1.0)

**مثال:**
```python
stats = client.get_stats()
print(f"Total requests: {stats.total_requests}")
print(f"Success rate: {stats.success_rate:.1%}")
print(f"Average time: {stats.average_time:.2f}s")
print(f"Total tokens: {stats.total_tokens}")
```

### 3. GeminiClient - العميل الرئيسي

#### التهيئة

```python
from ai.gemini_client import GeminiClient, GeminiConfig

# باستخدام API key من الإعدادات
client = GeminiClient()

# باستخدام API key مخصص
client = GeminiClient(api_key="your_api_key_here")

# مع إعدادات مخصصة
config = GeminiConfig(temperature=0.5, max_retries=5)
client = GeminiClient(api_key="your_key", config=config)
```

#### العمليات الأساسية

**1. توليد نص (Text Generation)**

```python
async def generate_simple_text():
    client = GeminiClient()
    
    prompt = "Explain what is a REST API in simple terms"
    response = await client.generate_text(prompt)
    
    print(response)
```

**مع معاملات مخصصة:**
```python
response = await client.generate_text(
    prompt="Write a short poem about coding",
    temperature=0.9,  # أكثر إبداعاً
    max_tokens=500
)
```

**2. توليد JSON منظم (Structured JSON)**

```python
async def generate_json():
    client = GeminiClient()
    
    prompt = """
    Analyze this project idea: "Build a todo app"
    Return the analysis as JSON with: type, features, complexity
    """
    
    result = await client.generate_structured(prompt)
    
    print(f"Type: {result['type']}")
    print(f"Features: {result['features']}")
    print(f"Complexity: {result['complexity']}")
```

**مع schema محدد:**
```python
schema = {
    "type": "object",
    "properties": {
        "project_type": {"type": "string"},
        "features": {"type": "array"},
        "estimated_time": {"type": "string"}
    }
}

result = await client.generate_structured(
    prompt="Analyze: Build an e-commerce platform",
    schema=schema,
    temperature=0.3  # أكثر دقة
)
```

**3. توليد مع سياق (Contextual Generation)**

```python
async def generate_with_context():
    client = GeminiClient()
    
    context = [
        "The user prefers Python and FastAPI",
        "The project should be scalable",
        "Budget is limited"
    ]
    
    prompt = "Suggest a tech stack for a web API project"
    
    response = await client.generate_with_context(
        prompt=prompt,
        context=context
    )
    
    print(response)
```

## الميزات المتقدمة

### 1. Retry Logic مع Exponential Backoff

العميل يعيد المحاولة تلقائياً عند الأخطاء القابلة لإعادة المحاولة:

```python
# الأخطاء القابلة لإعادة المحاولة:
# - Rate limit (429)
# - Service unavailable (503)
# - Timeout
# - Quota exceeded

# يعيد المحاولة مع تأخير متزايد:
# المحاولة 1: فوري
# المحاولة 2: بعد 1 ثانية
# المحاولة 3: بعد 2 ثانية
# المحاولة 4: بعد 4 ثواني
```

**مثال:**
```python
try:
    response = await client.generate_text(prompt)
except Exception as e:
    # فشلت جميع المحاولات
    print(f"Failed after {client.config.max_retries} attempts: {e}")
```

### 2. Timeout Handling

```python
# Timeout افتراضي: 30 ثانية
client = GeminiClient()

# Timeout مخصص
config = GeminiConfig(timeout=60)
client = GeminiClient(config=config)

try:
    response = await client.generate_text(long_prompt)
except asyncio.TimeoutError:
    print("Request timed out")
```

### 3. تتبع الاستخدام

```python
client = GeminiClient()

# إجراء عدة طلبات
await client.generate_text("Prompt 1")
await client.generate_text("Prompt 2")
await client.generate_text("Prompt 3")

# الحصول على الإحصائيات
stats = client.get_stats()
print(f"Total requests: {stats.total_requests}")
print(f"Successful: {stats.successful_requests}")
print(f"Failed: {stats.failed_requests}")
print(f"Success rate: {stats.success_rate:.1%}")
print(f"Average time: {stats.average_time:.2f}s")
print(f"Total tokens: {stats.total_tokens}")

# إعادة تعيين الإحصائيات
client.reset_stats()
```

### 4. فحص Rate Limit

```python
if client.check_rate_limit():
    response = await client.generate_text(prompt)
else:
    print("Rate limit might be exceeded, waiting...")
    await asyncio.sleep(60)
```

## أمثلة عملية

### مثال 1: تحليل فكرة مشروع

```python
async def analyze_project_idea(idea: str):
    client = GeminiClient()
    
    prompt = f"""
    Analyze this project idea: "{idea}"
    
    Provide:
    1. Project type
    2. Key features (list)
    3. Suggested tech stack
    4. Complexity level
    5. Estimated development time
    
    Return as JSON.
    """
    
    try:
        analysis = await client.generate_structured(prompt)
        return analysis
    except Exception as e:
        print(f"Analysis failed: {e}")
        return None

# استخدام
result = await analyze_project_idea("Build a real-time chat application")
print(result)
```

### مثال 2: توليد برومبت هندسي

```python
async def generate_engineering_prompt(project_idea: str, context: dict):
    client = GeminiClient()
    
    # بناء السياق
    context_list = [
        f"Project type: {context.get('type', 'unknown')}",
        f"Target audience: {context.get('audience', 'general')}",
        f"Tech preferences: {', '.join(context.get('tech', []))}",
        f"Constraints: {', '.join(context.get('constraints', []))}"
    ]
    
    prompt = f"""
    Create a comprehensive engineering prompt for: "{project_idea}"
    
    Include:
    - Architecture overview
    - Technology stack with justification
    - Implementation phases
    - Key considerations
    - Testing strategy
    """
    
    response = await client.generate_with_context(
        prompt=prompt,
        context=context_list,
        temperature=0.7
    )
    
    return response

# استخدام
context = {
    'type': 'web_application',
    'audience': 'small businesses',
    'tech': ['Python', 'FastAPI', 'PostgreSQL'],
    'constraints': ['limited budget', 'quick deployment']
}

prompt = await generate_engineering_prompt(
    "E-commerce platform with inventory management",
    context
)
```

### مثال 3: معالجة الأخطاء الشاملة

```python
async def safe_generate(prompt: str, max_attempts: int = 3):
    """توليد آمن مع معالجة أخطاء شاملة."""
    client = GeminiClient()
    
    for attempt in range(max_attempts):
        try:
            # التحقق من rate limit
            if not client.check_rate_limit():
                print("Rate limit warning, waiting...")
                await asyncio.sleep(30)
                continue
            
            # التوليد
            response = await client.generate_text(
                prompt,
                temperature=0.7
            )
            
            # نجح
            return {
                'success': True,
                'response': response,
                'attempt': attempt + 1,
                'stats': client.get_stats()
            }
        
        except ValueError as e:
            # خطأ في المدخلات
            return {
                'success': False,
                'error': f"Invalid input: {e}",
                'attempt': attempt + 1
            }
        
        except asyncio.TimeoutError:
            print(f"Timeout on attempt {attempt + 1}")
            if attempt < max_attempts - 1:
                await asyncio.sleep(5)
                continue
        
        except Exception as e:
            print(f"Error on attempt {attempt + 1}: {e}")
            if attempt < max_attempts - 1:
                await asyncio.sleep(2)
                continue
    
    # فشلت جميع المحاولات
    return {
        'success': False,
        'error': 'All attempts failed',
        'stats': client.get_stats()
    }
```

### مثال 4: استخدام المثيل العام

```python
from ai.gemini_client import get_gemini_client

async def use_global_client():
    # الحصول على المثيل العام
    client = get_gemini_client()
    
    # استخدام العميل
    response = await client.generate_text("Hello, Gemini!")
    
    # الإحصائيات مشتركة عبر جميع الاستخدامات
    stats = client.get_stats()
    
    return response
```

## معالجة الأخطاء

### أنواع الأخطاء

**1. ValueError**
```python
# Prompt فارغ
try:
    await client.generate_text("")
except ValueError as e:
    print(f"Invalid input: {e}")
```

**2. TimeoutError**
```python
# انتهت المهلة
try:
    await client.generate_text(very_long_prompt)
except asyncio.TimeoutError:
    print("Request timed out")
```

**3. API Errors**
```python
# أخطاء API (rate limit, quota, etc.)
try:
    await client.generate_text(prompt)
except Exception as e:
    if "rate limit" in str(e).lower():
        print("Rate limit exceeded")
    elif "quota" in str(e).lower():
        print("Quota exceeded")
    else:
        print(f"API error: {e}")
```

### أفضل الممارسات

**1. استخدم try-except دائماً**
```python
try:
    response = await client.generate_text(prompt)
except Exception as e:
    # معالجة الخطأ
    logger.error(f"Generation failed: {e}")
    response = None
```

**2. راقب الإحصائيات**
```python
stats = client.get_stats()
if stats.success_rate < 0.5:
    print("Warning: Low success rate!")
```

**3. استخدم timeout مناسب**
```python
# للـ prompts القصيرة
config = GeminiConfig(timeout=15)

# للـ prompts الطويلة
config = GeminiConfig(timeout=60)
```

**4. أعد تعيين الإحصائيات دورياً**
```python
# كل 100 طلب
if client.stats.total_requests >= 100:
    client.reset_stats()
```

## الأداء

### نصائح التحسين

**1. استخدم temperature مناسب**
```python
# للمهام التحليلية (أكثر دقة)
response = await client.generate_text(prompt, temperature=0.3)

# للمهام الإبداعية (أكثر تنوع)
response = await client.generate_text(prompt, temperature=0.9)
```

**2. حدد max_tokens بحكمة**
```python
# للردود القصيرة
response = await client.generate_text(prompt, max_tokens=500)

# للردود الطويلة
response = await client.generate_text(prompt, max_tokens=4096)
```

**3. استخدم الذاكرة المؤقتة للنتائج**
```python
from storage.context_cache import get_cache

async def cached_generate(prompt: str):
    cache = get_cache()
    
    # محاولة الحصول من الذاكرة المؤقتة
    cached = cache.get(f"gemini:{prompt}")
    if cached:
        return cached
    
    # التوليد
    response = await client.generate_text(prompt)
    
    # الحفظ في الذاكرة المؤقتة
    cache.set(f"gemini:{prompt}", response, ttl=3600)
    
    return response
```

## الاختبار

جميع المكونات لديها اختبارات شاملة في `tests/test_gemini_client.py`:

```bash
# تشغيل جميع الاختبارات
pytest tests/test_gemini_client.py -v

# اختبار مكون محدد
pytest tests/test_gemini_client.py::TestGeminiClient -v
```

## الملاحظات

- ✅ جميع العمليات async
- ✅ Retry logic تلقائي
- ✅ معالجة أخطاء شاملة
- ✅ تتبع استخدام مفصل
- ✅ دعم أنماط متعددة
- ✅ Timeout قابل للتخصيص
- ⚠️ يتطلب google-generativeai للتشغيل
- ⚠️ يحتاج API key صالح

## المراجع

- [Gemini API Documentation](https://ai.google.dev/docs)
- [google-generativeai Python SDK](https://github.com/google/generative-ai-python)
