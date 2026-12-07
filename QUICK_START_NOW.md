# ⚡ راهنمای سریع اقدامات فوری
# Quick Action Guide - Next Steps

**هدف**: شروع deployment و empirical validation در کمترین زمان ممکن

---

## 🎯 اقدامات امروز (2-3 ساعت)

### ✅ چک‌لیست آمادگی

قبل از شروع، این موارد را تأیید کنید:

```bash
# 1. بررسی فایل‌های کلیدی
ls -lh paper/main.tex                    # ✓ Paper آماده است
ls -lh simplicial_llm/                   # ✓ Code آماده است
ls -lh experiments/real_validation/      # ✓ Experiments آماده است
ls -lh deployment/                       # ✓ Deployment configs آماده است

# 2. بررسی dependencies
python -c "import simplicial_llm; print('✓ Package OK')"

# 3. بررسی scenarios
python -c "import json; d=json.load(open('experiments/real_validation/scenarios.json')); print(f'✓ {len(d[\"scenarios\"])} scenarios ready')"
```

همه ✓ دارند? عالی! ادامه دهید 👇

---

## 📝 اقدام 1: Compile و بررسی نهایی Paper (30 دقیقه)

### روش A: استفاده از Overleaf (پیشنهادی)

```
1. برو به: https://www.overleaf.com
2. کلیک: New Project → Upload Project
3. فایل paper/ را zip کن:
   cd /mnt/data
   zip -r paper.zip paper/
4. Upload paper.zip به Overleaf
5. منتظر بمان تا compile شود (auto)
6. بررسی کن: هیچ error نداره؟
7. Download PDF: کلیک روی PDF icon
```

### روش B: Local Compilation

```bash
cd /mnt/data/paper

# Compile
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex

# بررسی
ls -lh main.pdf
# باید ~200-300 KB باشه

# مشاهده
# macOS: open main.pdf
# Linux: evince main.pdf یا xdg-open main.pdf
```

### بررسی نهایی (Checklist)

قبل از submission، این موارد را چک کن:

- [ ] Abstract کمتر از 200 کلمه است
- [ ] همه figures نمایش داده می‌شوند
- [ ] References به درستی format شده‌اند
- [ ] Page limit رعایت شده (معمولاً 8-10 pages)
- [ ] هیچ [??] یا [Citation needed] نیست
- [ ] Theorem و Proof واضح هستند
- [ ] Examples (C₄ و K₄) واضح هستند

همه چک شد؟ ✅ آماده برای submission!

---

## 🚀 اقدام 2: راه‌اندازی GitHub Repository (30 دقیقه)

### روش A: استفاده از GitHub CLI (سریع‌تر)

```bash
cd /mnt/data

# نصب GitHub CLI (اگر نداری)
# macOS: brew install gh
# Linux: sudo apt install gh  یا  sudo snap install gh
# Windows: scoop install gh  یا  choco install gh

# Login
gh auth login
# انتخاب: GitHub.com → HTTPS → Yes (authenticate) → Browser

# ساخت repo
gh repo create simplicial-llm-verification \
    --public \
    --description "Cycle Consistency Verification for Multi-Agent LLM Systems" \
    --source=. \
    --remote=origin

# Initial commit
git add .
git commit -m "Initial: Cycle Consistency Framework + Empirical Infrastructure

- Research paper (workshop-ready)
- Production-ready implementation
- Multi-model experiment infrastructure
- Liara deployment configuration
- Comprehensive documentation"

# Push
git push -u origin main
```

### روش B: دستی (via GitHub.com)

```bash
# 1. برو به GitHub.com → New Repository
#    Name: simplicial-llm-verification
#    Description: Cycle Consistency Verification for Multi-Agent LLM Systems
#    Public ✓
#    DON'T initialize with README (ما داریم)

# 2. Local setup
cd /mnt/data
git init
git add .
git commit -m "Initial: Cycle Consistency Framework + Empirical Infrastructure"

# 3. Connect & push
git remote add origin https://github.com/YOUR_USERNAME/simplicial-llm-verification.git
git branch -M main
git push -u origin main
```

### تأیید

```bash
# بررسی remote
git remote -v
# باید origin را نشان بدهد

# بررسی status
git status
# باید "nothing to commit, working tree clean" بگوید
```

✅ GitHub ready! URL: `https://github.com/YOUR_USERNAME/simplicial-llm-verification`

---

## 🧪 اقدام 3: تست Local (قبل از Liara) - (20 دقیقه)

قبل از deploy در Liara، بیایید local test کنیم:

### نصب و Setup

```bash
cd /mnt/data

# نصب در editable mode
pip install -e .

# بررسی
python -c "from simplicial_llm.integration.liara_ai_client import LiaraAIClient; print('✓ Import OK')"
```

### گرفتن API Key از Liara

```
1. برو به: https://console.liara.ir/ai
2. اگر account نداری، sign up کن
3. برو به AI → API Keys
4. کلیک: Create New Key
5. کپی کن API key را
```

### تست با یک سناریوی ساده

```bash
# تنظیم API key
export LIARA_AI_KEY="your_key_here"

# تست اتصال
python -c "
from simplicial_llm.integration.liara_ai_client import LiaraAIClient
client = LiaraAIClient()
result = client.query_pairwise(
    'Alice', 'Bob',
    'Should we use Python or JavaScript?',
    model='gpt-3.5-turbo'
)
print('✓ Connection OK')
print(f'Result: {result[\"judgment\"]} (confidence: {result[\"confidence\"]})')
"
```

اگر کار کرد ✅ → ادامه بده!

### اجرای یک mini-experiment (3 scenarios)

```bash
cd /mnt/data

# اجرا
python experiments/real_validation/run_experiments.py \
    --scenarios experiments/real_validation/scenarios.json \
    --models gpt-3.5-turbo \
    --limit 3 \
    --output-dir experiments/real_validation/results/

# بررسی نتایج
ls -lh experiments/real_validation/results/
# باید یک فایل experiment_*.json ببینی

# تحلیل
python experiments/real_validation/analyze_results.py \
    experiments/real_validation/results/experiment_*.json
```

**انتظار**: باید statistics را ببینی (success rate, cycle detection, etc.)

✅ اگر همه‌چیز OK بود، آماده برای Liara deployment هستی!

---

## ☁️ اقدام 4: Deploy در Liara (30 دقیقه)

### نصب Liara CLI

```bash
# npm داری؟
npm --version

# اگر نداری:
# macOS: brew install node
# Linux: sudo apt install nodejs npm
# Windows: https://nodejs.org/en/download/

# نصب Liara CLI
npm install -g @liara/cli

# بررسی
liara --version
```

### Login و Setup

```bash
# Login
liara login
# → وارد کردن email/password که در console.liara.ir ساختی

# ساخت app
cd /mnt/data
liara create --app simplicial-llm --platform python --plan=starter

# بررسی
liara app list
# باید simplicial-llm را ببینی
```

### تنظیم Environment Variables

```bash
# تنظیم API key
liara env set LIARA_AI_KEY=your_actual_key --app=simplicial-llm
liara env set EXPERIMENT_MODE=production --app=simplicial-llm
liara env set LOG_LEVEL=INFO --app=simplicial-llm

# بررسی
liara env list --app=simplicial-llm
```

### Deploy!

```bash
cd /mnt/data

# Deploy
liara deploy --app=simplicial-llm --path=. --platform=python

# منتظر بمان (~2-5 دقیقه)
# Output: "Successfully deployed!"
```

### بررسی Status

```bash
# وضعیت app
liara app status --app=simplicial-llm

# لاگ‌ها
liara logs --app=simplicial-llm

# اگر error دیدی:
liara shell --app=simplicial-llm
# بعد در shell:
# python -c "import simplicial_llm; print('OK')"
```

✅ Deploy موفق بود!

---

## 🔬 اقدام 5: اجرای اولین Experiment در Liara (20 دقیقه)

### روش A: Remote Execution (در Liara)

```bash
# اتصال به shell
liara shell --app=simplicial-llm

# در shell:
cd /app

# اجرای experiment
python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo claude-3-sonnet \
    --limit 5

# دانلود نتایج
# بعد از exit از shell:
liara file download --app=simplicial-llm \
    --path=/app/experiments/real_validation/results/ \
    --output=./local_results/
```

### روش B: Local Execution (با Liara API)

```bash
# همان دستورات قبلی:
export LIARA_AI_KEY="your_key"

python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo claude-3-sonnet gemini-pro \
    --limit 10 \
    --output-dir experiments/real_validation/results/

# تحلیل
python experiments/real_validation/analyze_results.py \
    experiments/real_validation/results/experiment_*.json \
    --output experiments/real_validation/results/analysis.txt \
    --csv experiments/real_validation/results/csv/
```

### بررسی نتایج

```bash
# خواندن analysis
cat experiments/real_validation/results/analysis.txt

# باید ببینی:
# - Overall statistics
# - Per-model statistics  
# - Inter-model agreement
# - By category analysis
# - By complexity analysis
```

**چه چیزی خوب است؟**
- Success rate > 90%
- Inter-model agreement > 60%
- Avg confidence > 0.7

✅ اولین experiments موفق بود!

---

## 📊 اقدام 6: Workshop Submission (30 دقیقه)

### انتخاب Workshop

پیشنهادها (به ترتیب اولویت):

1. **NeurIPS Workshops** (December)
   - Website: https://neurips.cc/Conferences/2026/CallForWorkshops
   - مناسب برای: Multi-agent AI, verification

2. **IJCAI Workshops** (Summer)
   - Website: https://www.ijcai.org/
   - مناسب برای: AI safety, formal methods

3. **AAMAS Workshops** (May)
   - Website: https://www.aamas2027-conference.org/
   - مناسب برای: Multi-agent systems

### آماده‌سازی Submission Package

```bash
cd /mnt/data

# ساخت submission folder
mkdir submission_package
cd submission_package

# کپی PDF
cp ../paper/main.pdf ./cycle_consistency_paper.pdf

# ساخت supplementary material
zip -r supplementary.zip \
    ../simplicial_llm/ \
    ../examples/ \
    ../experiments/real_validation/ \
    ../README.md \
    -x "*/\.*" -x "*/__pycache__/*" -x "*.pyc"

# بررسی
ls -lh
# باید ببینی:
# - cycle_consistency_paper.pdf (~300 KB)
# - supplementary.zip (~2-5 MB)
```

### Submission Form

معمولاً workshops این اطلاعات را می‌خواهند:

```
Title: 
  Cycle Consistency Verification for Multi-Agent LLM Systems

Authors:
  [Your Name]
  [Your Affiliation]
  [Your Email]

Abstract:
  [کپی از paper/main.tex section 1]

Keywords:
  multi-agent systems, consistency verification, 
  large language models, graph theory, structural balance

Track:
  [انتخاب مناسب‌ترین track]

Conflicts of Interest:
  [لیست افرادی که نباید review کنند]

PDF:
  [Upload cycle_consistency_paper.pdf]

Supplementary:
  [Upload supplementary.zip - optional]

GitHub:
  https://github.com/YOUR_USERNAME/simplicial-llm-verification
```

### ✅ Submit!

بعد از submit:
1. ایمیل confirmation می‌گیری
2. Review process: 2-4 هفته
3. در این مدت: کار روی empirical validation ادامه بده!

---

## 🎉 تمام شد! حالا چی؟

### ✅ Completed Today

- [x] Paper compiled و بررسی شد
- [x] GitHub repository راه‌اندازی شد
- [x] Liara deployment انجام شد
- [x] اولین experiments اجرا شد
- [x] Workshop submission فرستاده شد

### 📅 برنامه هفته‌های بعد

#### هفته 1-2: گسترش scenarios
```bash
# افزودن scenarios جدید
nano experiments/real_validation/scenarios.json

# هدف: 10 → 30 scenarios
# دسته‌ها: research_policy, ethics, climate, healthcare, 
#           education, privacy, economics, technology, etc.
```

#### هفته 3-4: اجرای full experiments
```bash
# 30 scenarios × 6 models
python experiments/real_validation/run_experiments.py \
    --models gpt-3.5-turbo gpt-4 claude-3-sonnet \
             gemini-pro mistral-large llama-3-70b
```

#### هفته 5-8: human annotation
- استخدام 3 annotators
- توزیع cycles شناسایی شده
- محاسبه inter-rater agreement (Fleiss' kappa)

#### هفته 9-12: paper update & journal submission
- نوشتن Experimental Validation section
- آماده‌سازی برای journal (JAIR, AAMAS, etc.)

---

## 🆘 مشکل پیش اومد؟

### Paper compile نشد
```bash
# بررسی errors
cd paper/
pdflatex main.tex | grep -i error

# معمولاً مشکلات:
# - Missing \usepackage: اضافه کن به preamble
# - Missing figure: بررسی paper/figures/
# - Missing reference: بررسی references.bib
```

### GitHub push error
```bash
# اگر "large file" error گرفتی:
git rm --cached big_file.pdf
echo "*.pdf" >> .gitignore
git add .gitignore
git commit -m "Fix: ignore large files"
git push
```

### Liara deployment failed
```bash
# بررسی logs
liara logs --app=simplicial-llm | tail -50

# معمولاً مشکلات:
# - Missing env variable: liara env set KEY=VALUE
# - Import error: بررسی requirements.txt
# - Memory limit: upgrade plan در console
```

### Experiment error
```bash
# بررسی error message
python experiments/real_validation/run_experiments.py --limit 1

# معمولاً مشکلات:
# - API key: export LIARA_AI_KEY=...
# - Rate limit: افزایش delay در liara_ai_client.py
# - Timeout: افزایش timeout در liara_ai_client.py
```

---

## 📚 منابع کمکی

| مشکل | راهنما |
|------|--------|
| Paper compilation | `paper/QUICK_START.md` |
| GitHub setup | `GITHUB_SETUP.md` |
| Liara deployment | `deployment/README_DEPLOY.md` |
| Running experiments | `experiments/real_validation/README.md` |
| Overall status | `PROJECT_STATUS_COMPLETE.md` |

---

## 🎯 موفقیت یعنی:

✅ Paper در Overleaf compile شد  
✅ GitHub repo live است  
✅ Liara deployment موفق بود  
✅ اولین experiments نتایج منطقی داد  
✅ Workshop submission فرستاده شد  

**همه ✅ هستند؟ تبریک! 🎉**

پروژه‌ات حالا در production mode است. ادامه بده با empirical validation!

---

## 📞 سؤال دارید؟

- **تکنیکی**: Issue باز کنید در GitHub
- **علمی**: `PAPER_SUMMARY.md` را بخوانید
- **Deployment**: `deployment/README_DEPLOY.md`

---

**یادت باشه**: هر commit در GitHub یک snapshot است. 
اگر چیزی خراب شد، همیشه می‌تونی برگردی! 🔄

```bash
# برای backup امنیت بیشتر:
git tag -a v1.0 -m "Workshop submission version"
git push origin v1.0
```

موفق باشی! 🚀
