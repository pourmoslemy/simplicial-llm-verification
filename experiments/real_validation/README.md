# راهنمای آزمایش‌های واقعی
# Real Validation Experiments Guide

این راهنما نحوه اجرای آزمایش‌های واقعی برای اعتبارسنجی چارچوب Cycle Consistency را شرح می‌دهد.

---

## 📁 ساختار فایل‌ها / File Structure

```
experiments/real_validation/
├── scenarios.json           # سناریوهای آزمایشی (10 → 50 → 100)
├── run_experiments.py       # اجرای آزمایش‌ها
├── analyze_results.py       # تحلیل نتایج
├── results/                 # نتایج (git ignored)
│   ├── experiment_*.json    # خروجی خام
│   ├── analysis_*.txt       # گزارش تحلیل
│   └── csv/                 # داده‌های CSV
└── README.md               # این فایل
```

---

## 🚀 نصب و راه‌اندازی / Setup

### پیش‌نیازها

```bash
# نصب dependencies
pip install -r requirements.txt

# تنظیم API key (برای Liara)
export LIARA_AI_KEY="your_key_here"

# یا استفاده از .env file
echo "LIARA_AI_KEY=your_key_here" > .env
```

### بررسی نصب

```bash
# تست client
python -c "from simplicial_llm.integration.liara_ai_client import LiaraAIClient; print('✓ OK')"

# بررسی scenarios
python -c "import json; data=json.load(open('experiments/real_validation/scenarios.json')); print(f'✓ {len(data[\"scenarios\"])} scenarios loaded')"
```

---

## 📊 اجرای آزمایش‌ها / Running Experiments

### مثال 1: اجرای ساده (یک مدل، 3 سناریو)

```bash
cd /mnt/data

python experiments/real_validation/run_experiments.py \
    --scenarios experiments/real_validation/scenarios.json \
    --models gpt-3.5-turbo \
    --limit 3
```

### مثال 2: چند مدل (مقایسه‌ای)

```bash
python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo claude-3-sonnet gemini-pro \
    --limit 5
```

### مثال 3: اجرای کامل (همه سناریوها)

```bash
python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo gpt-4 claude-3-sonnet gemini-pro mistral-large llama-3-70b
```

### مثال 4: ادامه دادن از وسط (resume)

```bash
# اگر در سناریو 7 متوقف شد:
python experiments/real_validation/run_experiments.py \
    --start-from 7 \
    --limit 10
```

### پارامترها

| پارامتر | توضیح | مثال |
|---------|-------|------|
| `--scenarios` | مسیر فایل سناریوها | `scenarios.json` |
| `--models` | لیست مدل‌ها | `gpt-4 claude-3-sonnet` |
| `--start-from` | شروع از ایندکس | `0` (پیش‌فرض) |
| `--limit` | محدودیت تعداد | `10` |
| `--output-dir` | دایرکتوری خروجی | `results/` (پیش‌فرض) |

---

## 📈 تحلیل نتایج / Analyzing Results

### مثال 1: تحلیل پایه

```bash
python experiments/real_validation/analyze_results.py \
    experiments/real_validation/results/experiment_20261206_143000.json
```

**خروجی:**
```
OVERALL STATISTICS
--------------------------------------------------
Total scenarios: 10
Successful: 10
Failed: 0

PER-MODEL STATISTICS
--------------------------------------------------
gpt-3.5-turbo:
  Total scenarios: 10
  With cycles: 4 (40.0%)
  Without cycles: 6
  Total cycles detected: 6
  Avg confidence: 0.823
...
```

### مثال 2: ذخیره گزارش

```bash
python experiments/real_validation/analyze_results.py \
    results/experiment_*.json \
    --output results/analysis_report.txt
```

### مثال 3: صادر کردن CSV

```bash
python experiments/real_validation/analyze_results.py \
    results/experiment_*.json \
    --csv results/csv/
```

**فایل‌های تولید شده:**
- `scenarios_summary.csv`: خلاصه هر سناریو
- `model_scenario_details.csv`: جزئیات هر مدل در هر سناریو

---

## 📝 فرمت سناریوها / Scenario Format

هر سناریو در `scenarios.json` این ساختار را دارد:

```json
{
  "id": "scenario_001",
  "category": "research_policy",
  "text": "سوال یا موقعیتی که agents باید در موردش نظر بدهند",
  "agents": ["Alice", "Bob", "Charlie", "Diana"],
  "expected_complexity": "medium",
  "notes": "توضیحات اضافی (optional)"
}
```

### اضافه کردن سناریوی جدید

```bash
# Edit scenarios.json
nano experiments/real_validation/scenarios.json
```

**مثال:**
```json
{
  "id": "scenario_new",
  "category": "healthcare",
  "text": "Should AI systems be allowed to make final medical diagnoses without human oversight?",
  "agents": ["Alice", "Bob", "Charlie", "Diana"],
  "expected_complexity": "high"
}
```

---

## 🎯 دسته‌بندی سناریوها / Scenario Categories

| Category | توضیح | تعداد فعلی |
|----------|-------|-----------|
| `research_policy` | سیاست‌های تحقیقاتی | 2 |
| `technical_preference` | ترجیحات فنی | 1 |
| `ethics` | مسائل اخلاقی | 2 |
| `climate_policy` | سیاست‌های اقلیمی | 1 |
| `healthcare` | بهداشت و درمان | 1 |
| `education` | آموزش | 1 |
| `privacy` | حریم خصوصی | 1 |
| `economics` | اقتصاد | 1 |

**هدف:** 50-100 سناریو در 10+ دسته

---

## 🔍 تفسیر نتایج / Interpreting Results

### معیارهای کلیدی

1. **Detection Rate**: درصد سناریوهایی که cycle پیدا شد
   - `0-30%`: پایین (سناریوها ساده یا مدل محتاط)
   - `30-60%`: متوسط (انتظار می‌رود)
   - `60-100%`: بالا (سناریوها پیچیده یا مدل بی‌دقت)

2. **Inter-Model Agreement**: میزان توافق بین مدل‌ها
   - `> 70%`: توافق خوب
   - `50-70%`: توافق متوسط
   - `< 50%`: توافق ضعیف (نیاز به بررسی)

3. **Confidence**: اطمینان مدل به judgments
   - `> 0.8`: اطمینان بالا
   - `0.6-0.8`: اطمینان متوسط
   - `< 0.6`: اطمینان پایین (نامطمئن)

### مثال تحلیل

```
gpt-3.5-turbo: 40% detection rate, 0.82 confidence
claude-3-sonnet: 30% detection rate, 0.89 confidence
Agreement: 75%
```

**تفسیر:**
- Claude محتاط‌تر است (کمتر cycle پیدا می‌کند)
- هر دو confidence بالایی دارند
- توافق خوب (75%) → نتایج قابل اعتماد

---

## 🐛 عیب‌یابی / Troubleshooting

### مشکل 1: API Key Error

```bash
# بررسی
echo $LIARA_AI_KEY

# تنظیم دوباره
export LIARA_AI_KEY="your_key_here"
```

### مشکل 2: Import Error

```bash
# نصب package
pip install -e .

# بررسی
python -c "import simplicial_llm; print(simplicial_llm.__file__)"
```

### مشکل 3: Rate Limiting

اگر خطای "429 Too Many Requests" دیدید:

```python
# در liara_ai_client.py خط 45:
time.sleep(1.0)  # افزایش از 0.5 به 1.0
```

### مشکل 4: Timeout

```python
# در liara_ai_client.py خط 30:
timeout=60  # افزایش از 30 به 60
```

---

## 📊 مثال کامل / Complete Example

```bash
#!/bin/bash
# Script: run_full_validation.sh

set -e

echo "Starting full validation experiment..."

# 1. اجرای آزمایش با 3 مدل
python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo claude-3-sonnet gemini-pro \
    --limit 10

# 2. یافتن آخرین فایل نتایج
RESULTS=$(ls -t experiments/real_validation/results/experiment_*.json | head -1)

# 3. تحلیل
python experiments/real_validation/analyze_results.py \
    $RESULTS \
    --output experiments/real_validation/results/analysis.txt \
    --csv experiments/real_validation/results/csv/

echo "✓ Complete! Check results/ directory"
```

**اجرا:**
```bash
chmod +x run_full_validation.sh
./run_full_validation.sh
```

---

## 📈 نقشه راه / Roadmap

### فاز 1: راه‌اندازی (هفته 1-2) ✅
- [x] ساخت infrastructure
- [x] 10 سناریو اولیه
- [x] تست با 1-2 مدل

### فاز 2: گسترش (هفته 3-4)
- [ ] افزایش به 30 سناریو
- [ ] تست با 4-6 مدل
- [ ] محاسبه inter-rater agreement

### فاز 3: اعتبارسنجی (هفته 5-8)
- [ ] 50 سناریو کامل
- [ ] Human annotation (3 annotators)
- [ ] محاسبه precision/recall/F1

### فاز 4: تکمیل (هفته 9-12)
- [ ] 100 سناریو نهایی
- [ ] تحلیل آماری کامل
- [ ] آماده‌سازی برای مقاله

---

## 📚 منابع / Resources

- **Liara AI Docs**: https://docs.liara.ir/ai/
- **Paper**: `/mnt/data/paper/main.tex`
- **Main README**: `/mnt/data/README.md`
- **Deployment Guide**: `/mnt/data/deployment/README_DEPLOY.md`

---

## 💡 نکات مهم / Important Notes

1. **هزینه**: هر سناریو با 6 مدل ≈ 1000 تومان
   - 10 سناریو: ~10,000 تومان
   - 50 سناریو: ~50,000 تومان
   - 100 سناریو: ~100,000 تومان

2. **زمان**: هر سناریو ≈ 30-60 ثانیه
   - 10 سناریو: ~10 دقیقه
   - 50 سناریو: ~1 ساعت
   - 100 سناریو: ~2 ساعت

3. **Safety**: نتایج بعد از هر سناریو ذخیره می‌شوند (در صورت قطع، از دست نمی‌روند)

4. **Reproducibility**: همه تنظیمات در `scenarios.json` و `experiment_*.json` ذخیره می‌شوند

---

## 🤝 مشارکت / Contributing

برای اضافه کردن سناریوهای جدید:

1. Fork کنید
2. سناریوی خود را به `scenarios.json` اضافه کنید
3. Pull request بفرستید

---

**سؤال دارید؟** Issue باز کنید در GitHub!

