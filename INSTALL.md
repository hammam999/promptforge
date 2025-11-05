# دليل التثبيت - Installation Guide

## المتطلبات الأساسية - Prerequisites

- Python 3.10 أو أحدث
- pip (مدير حزم Python)
- مفتاح API من Google Gemini

## طريقة التثبيت 1: باستخدام Poetry (موصى به)

### 1. تثبيت Poetry

```bash
# على Linux/macOS
curl -sSL https://install.python-poetry.org | python3 -

# على Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

### 2. تثبيت التبعيات

```bash
poetry install
```

### 3. إعداد ملف البيئة

```bash
cp .env.example .env
```

ثم قم بتحرير ملف `.env` وأضف مفتاح Gemini API الخاص بك:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 4. تشغيل التطبيق

```bash
poetry run python src/main.py
```

## طريقة التثبيت 2: باستخدام pip

### 1. إنشاء بيئة افتراضية

```bash
# على Linux/macOS
python3 -m venv venv
source venv/bin/activate

# على Windows
python -m venv venv
venv\Scripts\activate
```

### 2. تثبيت التبعيات

```bash
pip install -r requirements.txt
```

### 3. إعداد ملف البيئة

```bash
cp .env.example .env
```

ثم قم بتحرير ملف `.env` وأضف مفتاح Gemini API الخاص بك:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 4. تشغيل التطبيق

```bash
python src/main.py
```

## الحصول على مفتاح Gemini API

1. اذهب إلى [Google AI Studio](https://makersuite.google.com/app/apikey)
2. قم بتسجيل الدخول بحساب Google الخاص بك
3. انقر على "Create API Key"
4. انسخ المفتاح وضعه في ملف `.env`

## التحقق من التثبيت

للتحقق من أن التثبيت تم بنجاح:

```bash
# مع Poetry
poetry run python src/main.py

# مع pip
python src/main.py
```

يجب أن ترى رسالة تأكيد تشير إلى أن التطبيق تم تهيئته بنجاح.

## استكشاف الأخطاء - Troubleshooting

### خطأ: GEMINI_API_KEY not found

تأكد من:
- وجود ملف `.env` في المجلد الرئيسي للمشروع
- أن المفتاح مكتوب بشكل صحيح في ملف `.env`
- عدم وجود مسافات إضافية حول علامة `=`

### خطأ: ModuleNotFoundError

تأكد من تثبيت جميع التبعيات:
```bash
# مع Poetry
poetry install

# مع pip
pip install -r requirements.txt
```

### خطأ: Python version

تأكد من استخدام Python 3.10 أو أحدث:
```bash
python --version
# أو
python3 --version
```

## التطوير - Development

لتشغيل الاختبارات:
```bash
# مع Poetry
poetry run pytest

# مع pip
pytest
```

لفحص جودة الكود:
```bash
# مع Poetry
poetry run black src/
poetry run ruff check src/

# مع pip
black src/
ruff check src/
```

## الدعم

إذا واجهت أي مشاكل، يرجى:
1. التحقق من قسم استكشاف الأخطاء أعلاه
2. البحث في Issues الموجودة في المستودع
3. فتح Issue جديد مع تفاصيل المشكلة
