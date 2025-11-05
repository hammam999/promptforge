# نماذج البيانات - Data Models

هذا المستند يوثق جميع نماذج البيانات المستخدمة في تطبيق AI Context Agent.

## نظرة عامة

جميع النماذج مبنية باستخدام Pydantic v2 للحصول على:
- ✅ التحقق التلقائي من صحة البيانات (Validation)
- ✅ تحويل الأنواع التلقائي (Type Coercion)
- ✅ توليد JSON Schema
- ✅ رسائل خطأ واضحة
- ✅ دعم IDE ممتاز

## نماذج المشروع (Project Models)

### Feature

يمثل ميزة في المشروع.

**الحقول:**
- `name` (str): اسم الميزة (3-100 حرف)
- `description` (str): وصف تفصيلي (10-500 حرف)
- `priority` (Priority): أولوية الميزة (HIGH, MEDIUM, LOW)
- `complexity` (Complexity): تعقيد الميزة (SIMPLE, MODERATE, COMPLEX)

**مثال:**
```python
from models.project import Feature
from config.constants import Priority, Complexity

feature = Feature(
    name="User Authentication",
    description="Implement secure user login and registration with JWT tokens",
    priority=Priority.HIGH,
    complexity=Complexity.MODERATE
)
```

### TechStack

يمثل مجموعة التقنيات المستخدمة في المشروع.

**الحقول:**
- `language` (str): لغة البرمجة الأساسية (مطلوب)
- `framework` (Optional[str]): إطار العمل
- `database` (Optional[str]): نظام قاعدة البيانات
- `additional_tools` (List[str]): أدوات إضافية
- `justification` (str): تبرير اختيار التقنيات

**مثال:**
```python
from models.project import TechStack

stack = TechStack(
    language="Python",
    framework="FastAPI",
    database="PostgreSQL",
    additional_tools=["Redis", "Celery", "Docker"],
    justification="FastAPI for high performance async API"
)
```

### Constraint

يمثل قيد على المشروع.

**الحقول:**
- `type` (ConstraintType): نوع القيد (TECHNICAL, BUSINESS, PERFORMANCE, SECURITY)
- `description` (str): وصف القيد (10-500 حرف)
- `impact` (str): تأثير القيد على المشروع (10-500 حرف)

**مثال:**
```python
from models.project import Constraint
from config.constants import ConstraintType

constraint = Constraint(
    type=ConstraintType.PERFORMANCE,
    description="API response time must be under 200ms",
    impact="Requires caching strategy and optimized queries"
)
```

### ProjectIdea

يمثل فكرة مشروع كاملة مع جميع التفاصيل.

**الحقول:**
- `title` (str): عنوان المشروع (3-100 حرف)
- `description` (str): وصف المشروع (20-2000 حرف)
- `project_type` (ProjectType): نوع المشروع
- `features` (List[Feature]): قائمة الميزات (مطلوب واحد على الأقل)
- `tech_stack` (Optional[TechStack]): مجموعة التقنيات
- `constraints` (List[Constraint]): قائمة القيود
- `target_audience` (str): الجمهور المستهدف

## نماذج البرومبت (Prompt Models)

### PromptRecord

يمثل سجل برومبت محفوظ في قاعدة البيانات.

**الحقول:**
- `content` (str): محتوى البرومبت المُولَّد (50+ حرف)
- `project_idea` (str): فكرة المشروع الأصلية (10-5000 حرف)
- `project_type` (str): نوع المشروع
- `tech_stack` (str): مجموعة التقنيات كـ JSON
- `created_at` (datetime): وقت الإنشاء
- `tags` (List[str]): علامات للتصنيف
- `quality_score` (float): درجة الجودة (0.0-1.0)
- `id` (Optional[int]): معرف قاعدة البيانات
- `metadata` (Dict[str, Any]): بيانات إضافية

**ميزات خاصة:**
- يزيل العلامات المكررة تلقائياً
- يحول العلامات إلى أحرف صغيرة
- يتحقق من نطاق درجة الجودة

### AnalysisResult

يمثل نتيجة تحليل فكرة المشروع.

**الحقول:**
- `project_type` (str): نوع المشروع المُحدد
- `features` (List[str]): الميزات المُحددة
- `target_audience` (str): الجمهور المستهدف
- `suggested_tech` (Dict[str, Any]): التقنيات المقترحة
- `confidence_score` (float): درجة الثقة في التحليل (0.0-1.0)
- `needs_clarification` (bool): هل يحتاج توضيح؟
- `clarifying_questions` (List[str]): أسئلة التوضيح

**قواعد التحقق:**
- إذا كان `needs_clarification=True`، يجب وجود أسئلة توضيح

### ContextPackage

يمثل حزمة سياق كاملة لتوليد البرومبت.

**الحقول:**
- `system_context` (Dict[str, Any]): سياق النظام
- `project_context` (Dict[str, Any]): سياق المشروع
- `constraints` (List[Dict[str, Any]]): القيود
- `metadata` (Dict[str, Any]): بيانات إضافية

**قواعد التحقق:**
- يجب توفير واحد على الأقل من `system_context` أو `project_context`

### Issue

يمثل مشكلة تم اكتشافها أثناء التحقق من البرومبت.

**الحقول:**
- `severity` (IssueSeverity): مستوى الخطورة (CRITICAL, WARNING, INFO)
- `section` (str): القسم الذي وُجدت فيه المشكلة
- `description` (str): وصف المشكلة (10-500 حرف)
- `suggestion` (str): الحل المقترح (10-500 حرف)

### VerificationResult

يمثل نتيجة التحقق من البرومبت.

**الحقول:**
- `is_valid` (bool): هل البرومبت صالح؟
- `issues` (List[Issue]): المشاكل المُكتشفة
- `suggestions` (List[str]): اقتراحات التحسين
- `quality_score` (float): درجة الجودة الإجمالية (0.0-1.0)

**قواعد التحقق:**
- إذا كان `is_valid=False`، يجب وجود مشكلة واحدة على الأقل بمستوى CRITICAL

## نماذج التفضيلات (Preference Models)

### UserPreferences

يمثل تفضيلات المستخدم.

**الحقول:**
- `preferred_languages` (List[str]): لغات البرمجة المفضلة
- `preferred_frameworks` (List[str]): أطر العمل المفضلة
- `architecture_style` (str): نمط المعمارية المفضل (افتراضي: "layered")
- `prompt_style` (str): نمط البرومبت ("detailed" أو "concise")
- `auto_apply_suggestions` (bool): تطبيق الاقتراحات تلقائياً (افتراضي: False)
- `theme` (str): ثيم الواجهة ("dark" أو "light")

**ميزات خاصة:**
- يزيل العناصر المكررة من القوائم
- يتحقق من صحة قيم `prompt_style` و `theme`

### UsageEvent

يمثل حدث استخدام للتتبع.

**الحقول:**
- `event_type` (str): نوع الحدث (2-50 حرف)
- `timestamp` (datetime): وقت الحدث
- `data` (Dict[str, Any]): بيانات الحدث الإضافية

### UsagePatterns

يمثل أنماط الاستخدام المُحللة.

**الحقول:**
- `most_used_languages` (List[Tuple[str, int]]): اللغات الأكثر استخداماً مع العدد
- `most_used_project_types` (List[Tuple[str, int]]): أنواع المشاريع الأكثر استخداماً
- `average_prompt_length` (int): متوسط طول البرومبت
- `generation_frequency` (float): تكرار التوليد (برومبتات/يوم)

**ميزات خاصة:**
- يرتب القوائم تلقائياً حسب العدد (تنازلياً)
- يتحقق من أن الأعداد موجبة

### PreferenceSuggestion

يمثل اقتراح تفضيل بناءً على أنماط الاستخدام.

**الحقول:**
- `key` (str): مفتاح التفضيل المراد تحديثه
- `suggested_value` (Any): القيمة المقترحة
- `reason` (str): سبب الاقتراح (10-500 حرف)
- `confidence` (float): درجة الثقة (0.0-1.0)

## أمثلة الاستخدام

### إنشاء فكرة مشروع كاملة

```python
from models.project import ProjectIdea, Feature, TechStack
from config.constants import ProjectType, Priority, Complexity

project = ProjectIdea(
    title="E-commerce Platform",
    description="A modern e-commerce platform with real-time inventory",
    project_type=ProjectType.WEB_APPLICATION,
    features=[
        Feature(
            name="Product Catalog",
            description="Browse and search products with filters",
            priority=Priority.HIGH,
            complexity=Complexity.MODERATE
        ),
        Feature(
            name="Shopping Cart",
            description="Add items to cart and checkout",
            priority=Priority.HIGH,
            complexity=Complexity.SIMPLE
        )
    ],
    tech_stack=TechStack(
        language="Python",
        framework="Django",
        database="PostgreSQL"
    ),
    target_audience="Small to medium businesses"
)
```

### حفظ برومبت

```python
from models.prompt import PromptRecord
from datetime import datetime

record = PromptRecord(
    content="# E-commerce Platform\n\n## Overview\n...",
    project_idea="Build an e-commerce platform",
    project_type="web_application",
    tech_stack='{"language": "Python", "framework": "Django"}',
    tags=["ecommerce", "web", "python"],
    quality_score=0.85
)
```

### تحليل نتيجة

```python
from models.prompt import AnalysisResult

result = AnalysisResult(
    project_type="web_application",
    features=["User auth", "Product catalog", "Payment"],
    target_audience="Online shoppers",
    suggested_tech={"language": "Python", "framework": "Django"},
    confidence_score=0.9,
    needs_clarification=False
)
```

## التصدير والاستيراد

جميع النماذج تدعم التصدير إلى JSON والاستيراد منه:

```python
# التصدير إلى JSON
json_data = feature.model_dump_json()

# التصدير إلى dict
dict_data = feature.model_dump()

# الاستيراد من dict
feature = Feature.model_validate(dict_data)

# الاستيراد من JSON
feature = Feature.model_validate_json(json_data)
```

## معالجة الأخطاء

```python
from pydantic import ValidationError

try:
    feature = Feature(
        name="AB",  # Too short
        description="Test",
        priority=Priority.HIGH,
        complexity=Complexity.SIMPLE
    )
except ValidationError as e:
    print(e.errors())
    # [{'type': 'string_too_short', 'loc': ('name',), ...}]
```

## الاختبارات

جميع النماذج لديها اختبارات شاملة في `tests/test_models.py`:

```bash
# تشغيل اختبارات النماذج
pytest tests/test_models.py -v

# تشغيل اختبار محدد
pytest tests/test_models.py::TestFeatureModel::test_valid_feature -v
```

## الملاحظات

- ✅ جميع النماذج تستخدم Pydantic v2
- ✅ التحقق التلقائي من صحة البيانات
- ✅ رسائل خطأ واضحة ومفيدة
- ✅ دعم كامل للـ type hints
- ✅ توثيق شامل في docstrings
- ✅ أمثلة في JSON Schema
