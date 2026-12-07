# راهنمای Deploy در Liara
# Liara Deployment Guide

## پیش‌نیازها / Prerequisites

```bash
# نصب Node.js و npm (اگر ندارید)
# Install Node.js and npm if needed

# نصب Liara CLI
npm install -g @liara/cli

# بررسی نصب
liara version
```

---

## مرحله 1: راه‌اندازی اولیه / Initial Setup

### 1.1: ورود به Liara

```bash
# ورود با email و password
liara login

# یا ورود با token
liara login --token YOUR_TOKEN
```

### 1.2: ساخت App جدید

```bash
cd /mnt/data

# ساخت app
liara create --app simplicial-llm --platform python --region germany

# یا region ایران
liara create --app simplicial-llm --platform python --region iran
```

---

## مرحله 2: تنظیم Environment Variables

### از Dashboard:

1. بروید به https://console.liara.ir
2. انتخاب app: `simplicial-llm`
3. تب "تنظیمات" → "متغیرهای محیطی"
4. اضافه کردن:

```
LIARA_AI_ENABLED=true
EXPERIMENT_MODE=production
LOG_LEVEL=INFO
```

### یا از CLI:

```bash
liara env:set LIARA_AI_ENABLED=true --app simplicial-llm
liara env:set EXPERIMENT_MODE=production --app simplicial-llm
liara env:set LOG_LEVEL=INFO --app simplicial-llm
```

---

## مرحله 3: Deploy

### روش 1: Deploy مستقیم از کد

```bash
cd /mnt/data/deployment

# Deploy با استفاده از liara.json
liara deploy --app simplicial-llm --path ..

# یا با Docker
liara deploy --app simplicial-llm --path .. --platform docker
```

### روش 2: Deploy از GitHub (پیشنهادی)

```bash
# 1. Push به GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/simplicial-llm.git
git push -u origin main

# 2. اتصال Liara به GitHub
liara app:create simplicial-llm --platform python
liara git:integration --app simplicial-llm --provider github

# 3. هر push خودکار deploy می‌شود
```

---

## مرحله 4: بررسی وضعیت / Check Status

```bash
# بررسی logs
liara logs --app simplicial-llm --since 10m

# بررسی وضعیت app
liara app:info simplicial-llm

# لیست appها
liara app:list
```

---

## مرحله 5: اجرای آزمایش‌ها / Run Experiments

### روش 1: SSH به Container

```bash
# اتصال SSH
liara shell --app simplicial-llm

# داخل container
cd /app
python experiments/real_validation/run_experiments.py --limit 3
```

### روش 2: اجرای Local (با API Liara)

```bash
# تنظیم API key
export LIARA_AI_KEY="your_key_here"

# اجرا
cd /mnt/data
python experiments/real_validation/run_experiments.py \
    --scenarios experiments/real_validation/scenarios.json \
    --models gpt-3.5-turbo claude-3-sonnet \
    --limit 5
```

---

## مرحله 6: دریافت نتایج / Download Results

```bash
# Download از container
liara file:download simplicial-llm:/app/experiments/results/ ./local_results/

# یا manual
liara shell --app simplicial-llm
# داخل shell:
cat experiments/results/experiment_*.json > /tmp/results.json
exit

# Download
liara file:download simplicial-llm:/tmp/results.json ./
```

---

## مرحله 7: مانیتورینگ / Monitoring

### بررسی منابع:

```bash
# CPU و Memory usage
liara metrics --app simplicial-llm

# Logs در real-time
liara logs --app simplicial-llm --follow
```

### Dashboard:
- https://console.liara.ir/apps/simplicial-llm/metrics

---

## Troubleshooting

### مشکل 1: API Key کار نمی‌کند

```bash
# بررسی environment variables
liara env:list --app simplicial-llm

# تنظیم دوباره
liara env:set LIARA_AI_KEY=your_key --app simplicial-llm

# Restart app
liara restart --app simplicial-llm
```

### مشکل 2: Import Error

```bash
# بررسی نصب packages
liara shell --app simplicial-llm
pip list | grep simplicial

# نصب دوباره
pip install -e .
```

### مشکل 3: Out of Memory

```bash
# افزایش منابع در Dashboard:
# Settings → Resources → Memory: 1GB → 2GB

# یا از CLI
liara scale --app simplicial-llm --memory 2048
```

---

## هزینه‌ها / Costs (تخمینی)

| منبع | مقدار | هزینه/ماه (تومان) |
|------|-------|-------------------|
| App Hosting | 512MB RAM | ~50,000 |
| API Calls (Liara AI) | ~1000 calls | ~20,000 |
| Storage | 1GB | رایگان |
| **جمع** | | **~70,000** |

*نکته: قیمت‌ها تقریبی هستند و ممکن است تغییر کنند.*

---

## دستورات مفید / Useful Commands

```bash
# لیست appها
liara app:list

# حذف app
liara app:delete simplicial-llm

# Restart
liara restart --app simplicial-llm

# Scale up/down
liara scale --app simplicial-llm --memory 1024

# Backup
liara backup:create --app simplicial-llm

# گرفتن URL app
liara app:info simplicial-llm | grep URL
```

---

## لینک‌های مفید / Useful Links

- **Liara Docs**: https://docs.liara.ir
- **Liara AI Docs**: https://docs.liara.ir/ai/
- **Dashboard**: https://console.liara.ir
- **Support**: https://liara.ir/contact

---

## Checklist قبل از Deploy

- [ ] `requirements.txt` کامل است
- [ ] `liara.json` درست تنظیم شده
- [ ] `.gitignore` API keys را مخفی می‌کند
- [ ] Environment variables تنظیم شده‌اند
- [ ] تست‌های local pass شدند
- [ ] Scenarios آماده است (حداقل 10 مورد)
- [ ] نام app در Liara رزرو شده (`simplicial-llm`)

---

**آماده برای Deploy! 🚀**

اگر مشکلی پیش آمد، با `liara logs` مشکل را ببینید.
