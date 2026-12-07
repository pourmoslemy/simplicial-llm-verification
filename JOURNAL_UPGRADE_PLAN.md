# نقشه ارتقا مقاله به سطح مجله
# Journal Upgrade Plan

## وضعیت فعلی / Current Status

✅ **تمام اشکالات نقد همتا رفع شده است:**
- ادعاهای اعتبارسنجی انسانی حذف شد
- توضیح BFS و شاهد تضاد تصحیح شد  
- ارجاعات کتابشناختی کامل شد
- ادعاهای بیش از حد زمین‌گیر شدند
- محدودیت‌های مدل شفاف شدند

✅ **وضعیت کنونی: مناسب برای ارائه در کارگاه/کنفرانس**
- مقاله به‌عنوان "proof-of-concept" صادقانه قاب‌بندی شده
- مثال‌های طراحی‌شده شفاف هستند
- معماری و الگوریتم کامل است
- پیاده‌سازی مرجع موجود است

---

## الزامات ارتقا به مجله / Requirements for Journal Submission

### 1️⃣ **اعتبارسنجی تجربی واقعی** (CRITICAL)
**چیزی که الان وجود ندارد:**
- گزارش‌های واقعی از API های LLM جمع‌آوری نشده
- بررسی انسانی مستقل انجام نشده
- آمار دقت (precision/recall) محاسبه نشده

**چیزی که باید انجام شود:**

#### مرحله 1: جمع‌آوری داده (2-3 هفته)
```python
# 50-100 سناریو متنوع
scenarios = [
    # سناریوهای واقعی‌گرایانه (10-20 مورد)
    "Alice and Bob both support increasing research funding",
    "Charlie prefers Python over JavaScript",
    
    # معماهای اخلاقی (10-15 مورد)
    "Diana believes autonomous vehicles should prioritize passengers",
    
    # ادعاهای واقعی (15-20 مورد)
    "Eve thinks Paris is the capital of France",
    
    # مشخصات فنی (10-15 مورد)
    "Frank prefers REST API over GraphQL",
    
    # مفاهیم انتزاعی (10-15 مورد)
    "Grace values privacy over convenience"
]

# برای هر سناریو:
# 1. 4 عامل LLM جداگانه (GPT-4, Claude, Gemini, Llama)
# 2. استخراج 6 گزارش زوجی
# 3. ذخیره خروجی خام LLM
```

#### مرحله 2: بررسی انسانی (1-2 هفته)
```
برای هر چرخه ناسازگار شناسایی‌شده:
1. سه متخصص مستقل بررسی کنند:
   - آیا واقعاً خطای استخراج وجود دارد؟
   - کدام لبه احتمالاً اشتباه است؟
   
2. گروه کنترل: 50 چرخه تصادفی سازگار
   - آیا انسان‌ها خطا پیدا می‌کنند؟
   
3. محاسبه:
   - Precision: از موارد flagged شده، چند درصد واقعاً خطا بود؟
   - Recall: از خطاهای واقعی، چند درصد یافت شد؟
   - Inter-annotator agreement (Fleiss' kappa)
```

#### مرحله 3: تحلیل آماری (1 هفته)
```
- توزیع اندازه چرخه‌های ناسازگار
- همبستگی با پیچیدگی سناریو
- مقایسه بین ارائه‌دهندگان LLM مختلف
- تحلیل الگوهای خطا (systematic vs. random)
```

**محل اضافه شدن در مقاله:**
- Section 4 → "Experimental Validation"
- Section 5 → Update Discussion با نتایج تجربی
- جداول/نمودارها: distribution, precision/recall, example conflicts

---

### 2️⃣ **مقایسه با Baselines** (HIGH PRIORITY)

**روش‌های مقایسه:**

#### Baseline 1: بررسی تصادفی
```python
# انتخاب تصادفی N لبه برای بررسی دستی
# مقایسه: چند خطا در N لبه تصادفی vs. N لبه شاهد چرخه؟
```

#### Baseline 2: بررسی صرفاً مثلث‌ها
```python
# برای گراف‌های ناکامل، آیا صرفاً مثلث کافی است؟
# موارد C₄ چقدر رایج هستند؟
```

#### Baseline 3: Majority Voting
```python
# برای هر لبه، اگر 3 از 4 عامل موافق باشند؟
# دقت cycle-based vs. voting-based
```

**محل در مقاله:**
- Section 5.2 → "Comparison with Alternative Approaches"
- Table/Figure → Comparative accuracy

---

### 3️⃣ **تحلیل مقیاس‌پذیری** (MEDIUM)

**آزمایش‌های لازم:**

```python
# تست با تعداد عامل‌های مختلف
n_agents = [4, 6, 8, 10, 15, 20]

for n in n_agents:
    # اندازه‌گیری:
    - زمان اجرا (should be linear in edges)
    - حافظه مصرفی
    - تعداد چرخه‌های یافت‌شده
    - قابلیت تفسیر (آیا با 20 عامل هنوز قابل فهم است؟)
```

**محل در مقاله:**
- Section 5.3 → "Scalability Analysis"
- Figure → Runtime vs. n (تأیید linear complexity)

---

### 4️⃣ **گسترش نظری** (OPTIONAL برای مجله TOP-TIER)

**گسترش‌های ممکن:**

#### الف) قضرت‌های بیشتر
```
Theorem: محدودیت‌های زوجی در Z_m 
  - ternary judgments (0,1,2)
  - ordinal scales (1-5 stars)
  
Theorem: Probabilistic reports
  - P(same) ∈ [0,1]
  - معیار سازگاری تقریبی
```

#### ب) الگوریتم ترمیم
```
Problem: داده شده گزارش‌های ناسازگار، کمترین تعداد تغییر؟
Approach: 
  - Integer programming formulation
  - Greedy heuristic
  - Comparison با optimal
```

**محل در مقاله:**
- Section 3.4 → "Extensions to Multi-valued Judgments"
- Section 6 → "Minimal Repair Algorithms"

---

### 5️⃣ **بحث و محدودیت‌های عمیق‌تر** (REQUIRED)

**چیزهایی که باید اضافه شود:**

#### الف) چه زمانی ابزار شکست می‌خورد
```
Case studies واقعی:
1. رابطه‌ای که واقعاً non-transitive است
   - تشابه بصری
   - فرد A را به B ترجیح می‌دهد (rock-paper-scissors)

2. مفهوم‌سازی چندگانه
   - "همان" در کدام حوزه معنایی؟

3. تغییرات زمانی
   - عقاید در طول بحث تغییر می‌کند
```

#### ب) هزینه‌های محاسباتی واقعی
```
- هزینه API (GPT-4: $0.03/1K tokens)
- مقایسه با بررسی دستی کامل
- نقطه سر به سر: n کجاست که اتوماسیون ارزش دارد؟
```

**محل در مقاله:**
- Section 7 → "Limitations and When NOT to Use This Tool"
- Section 8 → "Cost-Benefit Analysis"

---

## جدول زمانی پیشنهادی / Suggested Timeline

| مرحله | مدت زمان | خروجی |
|-------|---------|-------|
| **Week 1-2**: طراحی آزمایش | 2 هفته | 50-100 سناریو + پروتکل بررسی انسانی |
| **Week 3-5**: جمع‌آوری داده | 3 هفته | گزارش‌های خام LLM |
| **Week 6-7**: بررسی انسانی | 2 هفته | annotated dataset + inter-rater agreement |
| **Week 8-9**: تحلیل آماری | 2 هفته | precision/recall/F1 + significance tests |
| **Week 10**: baseline comparison | 1 هفته | جداول مقایسه |
| **Week 11**: نوشتن بخش Experiments | 1 هفته | Section 4 کامل |
| **Week 12**: بازنگری Discussion/Conclusion | 1 هفته | Sections 5-6 بروزرسانی |
| **Week 13**: بازبینی نهایی | 1 هفته | مقاله آماده ارسال |

**زمان کل: ~3 ماه**

---

## بودجه تخمینی / Estimated Budget

### هزینه‌های API
```
100 scenarios × 4 agents × 6 pairwise queries = 2400 LLM calls
Average: ~500 tokens/call
Total: 1.2M tokens

GPT-4: ~$36
Claude: ~$30
Gemini: ~$15
Llama (open): ~$0

Total LLM cost: ~$80-100
```

### هزینه‌های بررسی انسانی
```
3 annotators
~50 flagged cycles + 50 control = 100 items
~5 min/item = 500 min = 8.3 hours per annotator
Total: 25 person-hours

At $20/hour: ~$500
```

**بودجه کل: ~$600**

---

## اولویت‌بندی برای مجلات مختلف / Journal Tier Priorities

### 🔴 TOP-TIER (NeurIPS, ICML, JAIR)
**الزام:** همه موارد 1-5 بالا
- اعتبارسنجی تجربی کامل (100+ سناریو)
- مقایسه با 3+ baseline
- تحلیل مقیاس‌پذیری تا 20 عامل
- گسترش نظری (Z_m یا probabilistic)
- بحث عمیق محدودیت‌ها

### 🟡 MID-TIER (AAMAS, IJCAI)
**الزام:** موارد 1-3
- اعتبارسنجی تجربی (50+ سناریو)
- مقایسه با 2 baseline
- تحلیل مقیاس‌پذیری اولیه

### 🟢 DOMAIN-SPECIFIC (AI Communications, Expert Systems)
**الزام:** مورد 1
- اعتبارسنجی تجربی اولیه (20-30 سناریو)
- case studies کاربردی
- تمرکز بر کاربرد عملی

---

## نکات مهم / Important Notes

### چیزهایی که نباید تغییر کند:
✅ معماری و الگوریتم‌ها (قوی هستند)
✅ اثبات ریاضی (صحیح است)
✅ پیاده‌سازی (کامل و documented است)

### چیزهایی که باید اضافه شود:
❗ داده‌های تجربی واقعی
❗ بررسی انسانی
❗ تحلیل آماری
❗ مقایسه با baselines

---

## توصیه نهایی / Final Recommendation

**مسیر پیشنهادی:**

1. **فوری (1-2 هفته)**: ارسال به کارگاه/کنفرانس با وضعیت فعلی
   - مزایا: بازخورد سریع، visibility، networking
   - هدف: NeurIPS workshop, IJCAI workshop

2. **موازی (3 ماه)**: انجام اعتبارسنجی تجربی
   - جمع‌آوری 50-100 سناریو واقعی
   - بررسی انسانی + آمار
   - مقایسه baselines

3. **نهایی (ماه 4)**: ارسال نسخه ژورنال
   - هدف: AAMAS (mid-tier) یا JAIR (top-tier)
   - شامل همه نتایج تجربی

**چرا این مسیر؟**
- وضعیت فعلی برای ارائه اولیه کافی است
- اعتبارسنجی تجربی زمان‌بر است (3 ماه)
- دو publication بهتر از یکی است (workshop + journal)
- بازخورد workshop به بهبود نسخه ژورنال کمک می‌کند

---

## فایل‌های مرجع / Reference Files

- `/mnt/data/paper/main.tex` - مقاله فعلی (آماده workshop)
- `/mnt/data/PEER_REVIEW_ISSUES.md` - نقدهای رفع شده
- `/mnt/data/STATUS_FINAL_READY.md` - checklist نهایی

**وضعیت: آماده برای کارگاه، نیاز به کار تجربی برای ژورنال**
