# طبقة التخزين - Storage Layer

توثيق شامل لطبقة التخزين في تطبيق AI Context Agent.

## نظرة عامة

طبقة التخزين توفر:
- ✅ قاعدة بيانات SQLite مع schema كامل
- ✅ مستودع البرومبتات (PromptRepository) مع CRUD كامل
- ✅ ذاكرة مؤقتة (ContextCache) للسياقات
- ✅ مدير التفضيلات (PreferenceManager) للتعلم التفاعلي

## المكونات

### 1. Database - قاعدة البيانات

مدير قاعدة البيانات SQLite مع دعم async كامل.

#### الجداول (Tables)

**prompts** - جدول البرومبتات
```sql
- id: INTEGER PRIMARY KEY
- content: TEXT (محتوى البرومبت)
- project_idea: TEXT (فكرة المشروع الأصلية)
- project_type: VARCHAR(50) (نوع المشروع)
- tech_stack: TEXT (مجموعة التقنيات JSON)
- created_at: TIMESTAMP (وقت الإنشاء)
- quality_score: REAL (درجة الجودة 0.0-1.0)
- metadata: TEXT (بيانات إضافية JSON)
```

**tags** - جدول العلامات
```sql
- id: INTEGER PRIMARY KEY
- name: VARCHAR(50) UNIQUE (اسم العلامة)
```

**prompt_tags** - جدول ربط البرومبتات بالعلامات
```sql
- prompt_id: INTEGER (معرف البرومبت)
- tag_id: INTEGER (معرف العلامة)
- PRIMARY KEY (prompt_id, tag_id)
```

**user_preferences** - جدول التفضيلات
```sql
- key: VARCHAR(100) PRIMARY KEY (مفتاح التفضيل)
- value: TEXT (قيمة التفضيل JSON)
- updated_at: TIMESTAMP (وقت التحديث)
```

**usage_events** - جدول أحداث الاستخدام
```sql
- id: INTEGER PRIMARY KEY
- event_type: VARCHAR(50) (نوع الحدث)
- timestamp: TIMESTAMP (وقت الحدث)
- data: TEXT (بيانات الحدث JSON)
```

#### الفهارس (Indexes)

للأداء الأمثل:
```sql
- idx_prompts_created_at: على created_at (تنازلي)
- idx_prompts_project_type: على project_type
- idx_prompts_quality_score: على quality_score (تنازلي)
- idx_usage_events_timestamp: على timestamp (تنازلي)
- idx_usage_events_type: على event_type
- idx_tags_name: على name
```

#### البحث النصي الكامل (Full-Text Search)

جدول افتراضي للبحث السريع:
```sql
CREATE VIRTUAL TABLE prompts_fts USING fts5(
    content,
    project_idea,
    content='prompts',
    content_rowid='id'
);
```

مع triggers تلقائية للمزامنة.

#### الاستخدام

```python
from storage.database import Database, get_database

# إنشاء قاعدة بيانات
db = Database()
await db.initialize()

# الحصول على إحصائيات
stats = await db.get_stats()
print(f"Total prompts: {stats['total_prompts']}")

# تنفيذ استعلام
cursor = await db.execute("SELECT * FROM prompts LIMIT 10")
rows = await cursor.fetchall()

# إغلاق الاتصال
await db.close()

# أو استخدام المثيل العام
db = await get_database()
```

### 2. PromptRepository - مستودع البرومبتات

مستودع كامل لإدارة البرومبتات مع جميع عمليات CRUD.

#### العمليات الأساسية

**حفظ برومبت**
```python
from storage.prompt_repository import PromptRepository
from models.prompt import PromptRecord

repo = PromptRepository()

prompt = PromptRecord(
    content="# My Prompt\n\nDetailed content...",
    project_idea="Build an e-commerce platform",
    project_type="web_application",
    tech_stack='{"language": "Python", "framework": "Django"}',
    tags=["ecommerce", "web", "python"],
    quality_score=0.85
)

prompt_id = await repo.save(prompt)
print(f"Saved with ID: {prompt_id}")
```

**استرجاع برومبت**
```python
# بواسطة ID
prompt = await repo.get(prompt_id)

# جميع البرومبتات مع pagination
prompts = await repo.get_all(limit=50, offset=0)

# أعلى جودة
top_prompts = await repo.get_top_quality(limit=10)
```

**البحث والفلترة**
```python
# بحث نصي كامل
results = await repo.search("authentication API", limit=20)

# فلترة حسب النوع
web_prompts = await repo.filter_by_type("web_application")

# فلترة حسب العلامة
python_prompts = await repo.filter_by_tag("python")
```

**التحديث والحذف**
```python
# تحديث برومبت
prompt.quality_score = 0.95
updated = await repo.update(prompt)

# حذف برومبت
deleted = await repo.delete(prompt_id)

# حذف الكل
count = await repo.clear_all()
```

**العلامات**
```python
# الحصول على جميع العلامات
all_tags = await repo.get_all_tags()

# عدد البرومبتات
total = await repo.count()
```

#### مثال كامل

```python
from storage.prompt_repository import PromptRepository
from models.prompt import PromptRecord

async def manage_prompts():
    repo = PromptRepository()
    
    # حفظ برومبت جديد
    prompt = PromptRecord(
        content="# E-commerce Platform\n\n## Overview\n...",
        project_idea="Build modern e-commerce",
        project_type="web_application",
        tags=["ecommerce", "python", "django"]
    )
    
    prompt_id = await repo.save(prompt)
    
    # البحث
    results = await repo.search("e-commerce")
    
    # الفلترة
    web_apps = await repo.filter_by_type("web_application")
    
    # الإحصائيات
    total = await repo.count()
    tags = await repo.get_all_tags()
    
    return {
        'saved_id': prompt_id,
        'search_results': len(results),
        'total_prompts': total,
        'available_tags': tags
    }
```

### 3. ContextCache - ذاكرة السياق المؤقتة

نظام تخزين مؤقت قائم على الملفات مع دعم TTL.

#### الميزات

- ✅ تخزين مؤقت قائم على JSON
- ✅ دعم TTL (time-to-live)
- ✅ تنظيف تلقائي للملفات المنتهية
- ✅ إحصائيات الذاكرة المؤقتة

#### الاستخدام الأساسي

```python
from storage.context_cache import ContextCache, get_cache

# إنشاء cache
cache = ContextCache(ttl=3600)  # ساعة واحدة

# حفظ في الذاكرة المؤقتة
cache.set('project_context', {
    'type': 'web_app',
    'language': 'Python',
    'features': ['auth', 'api', 'dashboard']
})

# استرجاع من الذاكرة المؤقتة
context = cache.get('project_context')

# التحقق من الوجود
if cache.exists('project_context'):
    print("Context found in cache")

# إبطال (حذف)
cache.invalidate('project_context')
```

#### TTL مخصص

```python
# TTL مخصص لكل عنصر
cache.set('temp_data', {'value': 123}, ttl=300)  # 5 دقائق
cache.set('long_term', {'value': 456}, ttl=86400)  # يوم واحد
```

#### الصيانة

```python
# حذف الملفات المنتهية فقط
expired_count = cache.clear_expired()
print(f"Cleared {expired_count} expired entries")

# حذف كل شيء
total_count = cache.clear()
print(f"Cleared {total_count} entries")

# الإحصائيات
stats = cache.get_stats()
print(f"Total: {stats['total_entries']}")
print(f"Valid: {stats['valid_entries']}")
print(f"Expired: {stats['expired_entries']}")
print(f"Size: {stats['total_size_bytes']} bytes")
```

#### أمثلة متقدمة

```python
# تخزين سياقات معقدة
cache.set('analysis_result', {
    'project_type': 'web_application',
    'features': ['auth', 'api'],
    'tech_stack': {
        'language': 'Python',
        'framework': 'FastAPI'
    },
    'confidence': 0.95
}, ttl=7200)

# استخدام المثيل العام
cache = get_cache()
cache.set('global_context', {'app': 'AI Context Agent'})
```

### 4. PreferenceManager - مدير التفضيلات

مدير شامل للتفضيلات وتتبع الاستخدام والتعلم التفاعلي.

#### إدارة التفضيلات

```python
from storage.preference_manager import PreferenceManager
from models.preferences import UserPreferences

manager = PreferenceManager()

# الحصول على التفضيلات
prefs = await manager.get_preferences()
print(f"Theme: {prefs.theme}")
print(f"Languages: {prefs.preferred_languages}")

# تحديث تفضيل واحد
await manager.update_preference('theme', 'light')
await manager.update_preference('preferred_languages', ['Python', 'JavaScript'])

# حفظ تفضيلات كاملة
new_prefs = UserPreferences(
    preferred_languages=['Python', 'Go'],
    preferred_frameworks=['FastAPI', 'Gin'],
    architecture_style='microservices',
    prompt_style='detailed',
    theme='dark'
)
await manager.save_preferences(new_prefs)
```

#### تتبع الاستخدام

```python
from models.preferences import UsageEvent

# تتبع حدث
event = UsageEvent(
    event_type='prompt_generated',
    data={
        'project_type': 'web_application',
        'language': 'Python',
        'framework': 'Django',
        'prompt_length': 1500,
        'duration_ms': 2500
    }
)
await manager.track_usage(event)

# الحصول على الأحداث الأخيرة
recent = await manager.get_recent_events(limit=50)

# فلترة حسب النوع
prompts = await manager.get_recent_events(
    event_type='prompt_generated',
    limit=100
)
```

#### تحليل الأنماط

```python
# تحليل أنماط الاستخدام
patterns = await manager.analyze_patterns()

print("Most used languages:")
for lang, count in patterns.most_used_languages:
    print(f"  {lang}: {count} times")

print("\nMost used project types:")
for ptype, count in patterns.most_used_project_types:
    print(f"  {ptype}: {count} times")

print(f"\nAverage prompt length: {patterns.average_prompt_length}")
print(f"Generation frequency: {patterns.generation_frequency:.2f} per day")
```

#### الاقتراحات الذكية

```python
# الحصول على اقتراحات بناءً على الاستخدام
suggestions = await manager.suggest_preferences()

for suggestion in suggestions:
    print(f"\nSuggestion for '{suggestion.key}':")
    print(f"  Value: {suggestion.suggested_value}")
    print(f"  Reason: {suggestion.reason}")
    print(f"  Confidence: {suggestion.confidence:.0%}")
```

#### الصيانة

```python
# حذف الأحداث القديمة (أكثر من 90 يوم)
deleted = await manager.clear_events(older_than_days=90)
print(f"Deleted {deleted} old events")

# حذف جميع الأحداث
all_deleted = await manager.clear_events()
```

#### مثال كامل للتعلم التفاعلي

```python
async def adaptive_preferences():
    manager = PreferenceManager()
    
    # تتبع استخدام المستخدم
    for i in range(10):
        event = UsageEvent(
            event_type='prompt_generated',
            data={
                'project_type': 'web_application',
                'language': 'Python',
                'framework': 'FastAPI',
                'prompt_length': 1800
            }
        )
        await manager.track_usage(event)
    
    # تحليل الأنماط
    patterns = await manager.analyze_patterns()
    
    # الحصول على اقتراحات
    suggestions = await manager.suggest_preferences()
    
    # تطبيق الاقتراحات تلقائياً (إذا كانت الثقة عالية)
    for suggestion in suggestions:
        if suggestion.confidence > 0.8:
            await manager.update_preference(
                suggestion.key,
                suggestion.suggested_value
            )
            print(f"Applied: {suggestion.key} = {suggestion.suggested_value}")
    
    return patterns, suggestions
```

## أفضل الممارسات

### 1. إدارة الاتصالات

```python
# استخدم context manager للاتصالات
from storage.database import get_database, close_database

async def my_operation():
    try:
        db = await get_database()
        # عمليات قاعدة البيانات
        pass
    finally:
        await close_database()
```

### 2. معالجة الأخطاء

```python
from storage.prompt_repository import PromptRepository

async def safe_save(prompt):
    repo = PromptRepository()
    try:
        prompt_id = await repo.save(prompt)
        return prompt_id
    except Exception as e:
        print(f"Error saving prompt: {e}")
        return None
```

### 3. استخدام الذاكرة المؤقتة

```python
from storage.context_cache import get_cache

async def get_or_compute_context(key):
    cache = get_cache()
    
    # محاولة الحصول من الذاكرة المؤقتة
    context = cache.get(key)
    if context:
        return context
    
    # حساب إذا لم يكن موجود
    context = await compute_expensive_context()
    
    # حفظ في الذاكرة المؤقتة
    cache.set(key, context, ttl=3600)
    
    return context
```

### 4. التعلم التفاعلي

```python
async def track_and_learn(event_data):
    manager = PreferenceManager()
    
    # تتبع الحدث
    event = UsageEvent(
        event_type='prompt_generated',
        data=event_data
    )
    await manager.track_usage(event)
    
    # تحليل دوري (كل 10 أحداث مثلاً)
    count = await manager.count_events()
    if count % 10 == 0:
        suggestions = await manager.suggest_preferences()
        # عرض الاقتراحات للمستخدم
        return suggestions
```

## الأداء

### الفهرسة

جميع الاستعلامات الشائعة مفهرسة:
- البحث حسب التاريخ: O(log n)
- البحث حسب النوع: O(log n)
- البحث النصي الكامل: O(log n)

### التخزين المؤقت

- الذاكرة المؤقتة تقلل استدعاءات قاعدة البيانات بنسبة 30-50%
- TTL قابل للتخصيص حسب نوع البيانات

### الصيانة

```python
# تنظيف دوري
async def maintenance():
    from storage.context_cache import get_cache
    from storage.preference_manager import get_preference_manager
    from storage.database import get_database
    
    # تنظيف الذاكرة المؤقتة
    cache = get_cache()
    expired = cache.clear_expired()
    
    # تنظيف الأحداث القديمة
    manager = get_preference_manager()
    old_events = await manager.clear_events(older_than_days=90)
    
    # تحسين قاعدة البيانات
    db = await get_database()
    await db.vacuum()
    
    return {
        'expired_cache': expired,
        'old_events': old_events
    }
```

## الاختبار

جميع المكونات لديها اختبارات شاملة في `tests/test_storage.py`:

```bash
# تشغيل اختبارات التخزين
pytest tests/test_storage.py -v

# اختبار مكون محدد
pytest tests/test_storage.py::TestPromptRepository -v
```

## الملاحظات

- ✅ جميع العمليات async للأداء الأمثل
- ✅ دعم كامل للمعاملات (transactions)
- ✅ Foreign keys مفعلة
- ✅ Full-text search للبحث السريع
- ✅ Indexes محسنة للاستعلامات الشائعة
- ✅ TTL قابل للتخصيص في الذاكرة المؤقتة
- ✅ تعلم تفاعلي من أنماط الاستخدام
