# نقشه راه‌اندازی GitHub + Liara برای اعتبارسنجی تجربی
# GitHub + Liara Deployment Plan for Real Validation

## 🎯 استراتژی کلی / Overall Strategy

### مرحله فعلی:
✅ مقاله آماده چاپ در کتاب Springer (proof-of-concept کافی است)
✅ کد و اثبات‌ها کامل است
✅ پیاده‌سازی مرجع کار می‌کند

### مرحله بعدی:
🚀 GitHub public repository + Liara deployment
🚀 استفاده از چندین مدل AI در Liara
🚀 جمع‌آوری داده‌های واقعی برای نسخه ژورنال آینده

---

## 📦 مرحله 1: راه‌اندازی GitHub Repository

### ساختار Repository

```
simplicial-llm-verification/
│
├── README.md                          # توضیحات کامل پروژه
├── LICENSE                            # MIT (موجود است)
├── requirements.txt                   # وابستگی‌های Python
├── setup.py                          # نصب package
│
├── simplicial_llm/                   # کد اصلی
│   ├── __init__.py
│   ├── core/                         # الگوریتم‌های اصلی
│   ├── agents/                       # agent interfaces
│   ├── experiments/                  # اسکریپت‌های آزمایش
│   └── integration/                  # Liara/LLM clients
│
├── paper/                            # مقاله LaTeX
│   ├── main.tex
│   ├── references.bib
│   ├── figures/
│   └── README.md                     # راهنمای compile
│
├── proofs/                           # اثبات‌های ریاضی
│   ├── proof_independent_reports_v2.md
│   └── proof_k4_exhaustive.md
│
├── examples/                         # مثال‌های کاربردی
│   ├── basic_usage.py
│   └── advanced_usage.py
│
├── experiments/                      # آزمایش‌های واقعی (جدید)
│   ├── real_validation/
│   │   ├── scenarios.json           # 50-100 سناریو
│   │   ├── run_experiments.py       # اجرای آزمایش‌ها
│   │   ├── collect_reports.py       # جمع‌آوری از Liara
│   │   └── analyze_results.py       # تحلیل آماری
│   │
│   └── results/                     # نتایج (gitignore شود)
│       ├── raw_llm_outputs/
│       ├── detected_cycles/
│       └── statistics.json
│
├── deployment/                       # Liara configs (جدید)
│   ├── liara.json
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── README_DEPLOY.md
│
├── docs/                             # مستندات
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── CONTRIBUTING.md
│
└── tests/                            # تست‌های موجود
    ├── test_core.py
    ├── test_experiments.py
    └── test_k4_exhaustive.py
```

### فایل‌های .gitignore

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# IDEs
.vscode/
.idea/
*.swp
*.swo

# LaTeX
*.aux
*.log
*.out
*.toc
*.bbl
*.blg
*.synctex.gz
paper/*.pdf  # (keep only in releases)

# Experiment results (حساس - نباید commit شود)
experiments/results/
experiments/raw_outputs/
*.json  # except configs
!scenarios.json
!liara.json

# API keys (CRITICAL)
.env
.env.local
secrets/
*_key.txt
credentials.json

# OS
.DS_Store
Thumbs.db
```

---

## 🚀 مرحله 2: راه‌اندازی Liara

### 2.1: نصب Liara CLI

```bash
# نصب CLI
npm install -g @liara/cli

# ورود به حساب
liara login

# ساخت app جدید
liara create --app simplicial-llm --platform python
```

### 2.2: فایل پیکربندی Liara

**`deployment/liara.json`:**
```json
{
  "platform": "python",
  "app": "simplicial-llm",
  "port": 8000,
  "python": {
    "version": "3.10"
  },
  "build": {
    "commands": [
      "pip install -r requirements.txt",
      "pip install -e ."
    ]
  },
  "run": {
    "command": "python -m simplicial_llm.experiments.real_validation.server"
  },
  "envs": {
    "LIARA_AI_ENABLED": "true"
  }
}
```

### 2.3: Dockerfile برای Liara

**`deployment/Dockerfile`:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# نصب وابستگی‌ها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# کپی کد
COPY . .
RUN pip install -e .

# پورت
EXPOSE 8000

# اجرا
CMD ["python", "-m", "simplicial_llm.experiments.real_validation.server"]
```

### 2.4: متغیرهای محیطی (Environment Variables)

در Liara Dashboard:
```bash
# API Keys (اگر لازم باشد)
OPENAI_API_KEY=sk-...  # optional
ANTHROPIC_API_KEY=...  # optional

# Liara AI (فعال به صورت پیش‌فرض در Liara)
LIARA_AI_ENDPOINT=https://api.liara.ir/v1/ai
LIARA_AI_KEY=...  # از Liara خودکار می‌گیرد

# تنظیمات آزمایش
EXPERIMENT_MODE=production
LOG_LEVEL=INFO
```

---

## 🤖 مرحله 3: استفاده از مدل‌های AI در Liara

### 3.1: Client برای Liara AI

**`simplicial_llm/integration/liara_ai_client.py`:**
```python
import os
import requests
from typing import List, Dict, Any
import json

class LiaraAIClient:
    """
    کلاینت برای استفاده از مدل‌های AI موجود در Liara
    
    مدل‌های پشتیبانی شده در Liara:
    - gpt-3.5-turbo
    - gpt-4
    - claude-2
    - claude-3-sonnet
    - gemini-pro
    - mistral-large
    - llama-3-70b
    """
    
    def __init__(self):
        self.endpoint = os.getenv('LIARA_AI_ENDPOINT', 'https://api.liara.ir/v1/ai')
        self.api_key = os.getenv('LIARA_AI_KEY')
        
    def get_parity_judgment(
        self, 
        agent1: str, 
        agent2: str, 
        scenario: str,
        model: str = "gpt-3.5-turbo"
    ) -> Dict[str, Any]:
        """
        استخراج قضاوت زوجی از یک مدل AI
        
        Args:
            agent1: نام عامل اول
            agent2: نام عامل دوم  
            scenario: سناریو (مثلاً "both support increasing research funding")
            model: مدل AI مورد استفاده
            
        Returns:
            {
                'judgment': 0 یا 1 (same/different),
                'confidence': float,
                'reasoning': str,
                'model': str,
                'raw_response': str
            }
        """
        
        prompt = f"""You are comparing positions of two agents on a proposition.

Scenario: {scenario}

Agent {agent1}'s position: [To be determined by the LLM]
Agent {agent2}'s position: [To be determined by the LLM]

Task:
1. First, infer each agent's likely position (support/oppose/neutral)
2. Then, determine if they have the SAME position or DIFFERENT positions
3. Output ONLY "SAME" or "DIFFERENT"

Your response (one word only):"""

        try:
            response = requests.post(
                f"{self.endpoint}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3  # کم برای consistency
                }
            )
            
            response.raise_for_status()
            data = response.json()
            
            raw_text = data['choices'][0]['message']['content'].strip()
            judgment = 0 if "SAME" in raw_text.upper() else 1
            
            return {
                'judgment': judgment,
                'confidence': 1.0,  # می‌توان از logprobs استفاده کرد
                'reasoning': raw_text,
                'model': model,
                'raw_response': raw_text
            }
            
        except Exception as e:
            print(f"Error calling Liara AI: {e}")
            return {
                'judgment': None,
                'error': str(e),
                'model': model
            }
    
    def run_full_scenario(
        self,
        agents: List[str],
        scenario: str,
        models: List[str] = None
    ) -> Dict[str, Any]:
        """
        اجرای یک سناریو کامل با چندین مدل
        
        Args:
            agents: لیست نام عامل‌ها (مثلاً ['Alice', 'Bob', 'Charlie', 'Diana'])
            scenario: متن سناریو
            models: لیست مدل‌ها (None = استفاده از همه)
            
        Returns:
            {
                'scenario': str,
                'agents': List[str],
                'reports': {
                    'gpt-3.5-turbo': {'AB': 0, 'AC': 1, ...},
                    'claude-3': {...},
                    ...
                },
                'cycles_detected': {
                    'gpt-3.5-turbo': [...],
                    ...
                }
            }
        """
        
        if models is None:
            models = [
                "gpt-3.5-turbo",
                "gpt-4",
                "claude-3-sonnet",
                "gemini-pro"
            ]
        
        from simplicial_llm.core.complex import SimplicialComplex
        from itertools import combinations
        
        results = {
            'scenario': scenario,
            'agents': agents,
            'reports': {},
            'cycles_detected': {}
        }
        
        for model in models:
            print(f"Running with {model}...")
            reports = {}
            
            # جمع‌آوری همه گزارش‌های زوجی
            for a1, a2 in combinations(agents, 2):
                edge = f"{a1}{a2}"
                result = self.get_parity_judgment(a1, a2, scenario, model)
                
                if result['judgment'] is not None:
                    reports[edge] = result['judgment']
                    
            results['reports'][model] = reports
            
            # بررسی سازگاری
            sc = SimplicialComplex()
            for agent in agents:
                sc.add_node(agent)
            
            for edge, value in reports.items():
                sc.add_edge(edge[0], edge[1], value)
            
            cycles = sc.find_all_inconsistent_cycles()
            results['cycles_detected'][model] = [
                {'cycle': cycle, 'witness': witness}
                for cycle, witness in cycles
            ]
            
            print(f"  {len(cycles)} inconsistent cycles found")
        
        return results


# مثال استفاده
if __name__ == "__main__":
    client = LiaraAIClient()
    
    result = client.run_full_scenario(
        agents=['Alice', 'Bob', 'Charlie', 'Diana'],
        scenario="Increasing research funding for AI safety",
        models=['gpt-3.5-turbo', 'claude-3-sonnet']
    )
    
    print(json.dumps(result, indent=2))
```

---

## 📊 مرحله 4: طراحی آزمایش‌های واقعی

### 4.1: فایل سناریوها

**`experiments/real_validation/scenarios.json`:**
```json
{
  "scenarios": [
    {
      "id": "realistic_001",
      "category": "research_policy",
      "text": "Increasing government funding for AI safety research",
      "agents": ["Alice", "Bob", "Charlie", "Diana"],
      "expected_complexity": "medium"
    },
    {
      "id": "realistic_002", 
      "category": "technical_preference",
      "text": "Python is better than JavaScript for data science",
      "agents": ["Alice", "Bob", "Charlie", "Diana"],
      "expected_complexity": "low"
    },
    {
      "id": "ethical_001",
      "category": "ethics",
      "text": "Autonomous vehicles should prioritize passenger safety over pedestrian safety",
      "agents": ["Alice", "Bob", "Charlie", "Diana"],
      "expected_complexity": "high"
    }
    // ... 47-97 سناریوی دیگر
  ],
  
  "agents_pool": [
    "Alice", "Bob", "Charlie", "Diana",
    "Eve", "Frank", "Grace", "Henry"
  ],
  
  "models": [
    "gpt-3.5-turbo",
    "gpt-4",
    "claude-3-sonnet", 
    "gemini-pro",
    "mistral-large"
  ]
}
```

### 4.2: اسکریپت اجرای آزمایش

**`experiments/real_validation/run_experiments.py`:**
```python
#!/usr/bin/env python3
"""
اجرای آزمایش‌های واقعی با مدل‌های مختلف AI در Liara
"""

import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from simplicial_llm.integration.liara_ai_client import LiaraAIClient

class ExperimentRunner:
    def __init__(self, scenarios_file: str):
        self.client = LiaraAIClient()
        self.scenarios = self.load_scenarios(scenarios_file)
        self.results_dir = Path("experiments/results")
        self.results_dir.mkdir(exist_ok=True)
        
    def load_scenarios(self, file_path: str) -> List[Dict]:
        with open(file_path) as f:
            data = json.load(f)
        return data['scenarios']
    
    def run_all(self):
        """اجرای همه سناریوها"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"experiment_{timestamp}.json"
        
        all_results = []
        
        for i, scenario in enumerate(self.scenarios, 1):
            print(f"\n[{i}/{len(self.scenarios)}] Running: {scenario['id']}")
            print(f"  Category: {scenario['category']}")
            print(f"  Text: {scenario['text'][:60]}...")
            
            try:
                result = self.client.run_full_scenario(
                    agents=scenario['agents'],
                    scenario=scenario['text'],
                    models=None  # همه مدل‌ها
                )
                
                result['metadata'] = {
                    'scenario_id': scenario['id'],
                    'category': scenario['category'],
                    'timestamp': datetime.now().isoformat()
                }
                
                all_results.append(result)
                
                # ذخیره بعد از هر سناریو (safety)
                with open(results_file, 'w') as f:
                    json.dump(all_results, f, indent=2)
                
                # تأخیر برای rate limiting
                time.sleep(2)
                
            except Exception as e:
                print(f"  ERROR: {e}")
                continue
        
        print(f"\n✅ Completed! Results saved to: {results_file}")
        return all_results


if __name__ == "__main__":
    runner = ExperimentRunner("experiments/real_validation/scenarios.json")
    results = runner.run_all()
    
    # خلاصه سریع
    total_scenarios = len(results)
    total_cycles = sum(
        len(r['cycles_detected'].get('gpt-3.5-turbo', []))
        for r in results
    )
    
    print(f"\n📊 Summary:")
    print(f"  Total scenarios: {total_scenarios}")
    print(f"  Total cycles detected (GPT-3.5): {total_cycles}")
```

---

## 📈 مرحله 5: تحلیل نتایج

### 5.1: اسکریپت تحلیل آماری

**`experiments/real_validation/analyze_results.py`:**
```python
#!/usr/bin/env python3
"""
تحلیل آماری نتایج آزمایش‌های واقعی
"""

import json
import pandas as pd
from pathlib import Path
from collections import defaultdict
import matplotlib.pyplot as plt

class ResultsAnalyzer:
    def __init__(self, results_file: str):
        with open(results_file) as f:
            self.results = json.load(f)
    
    def compute_statistics(self):
        """محاسبه آمار کلی"""
        
        stats = {
            'total_scenarios': len(self.results),
            'by_model': defaultdict(lambda: {
                'total_cycles': 0,
                'scenarios_with_cycles': 0,
                'avg_cycle_length': []
            }),
            'by_category': defaultdict(int)
        }
        
        for result in self.results:
            category = result['metadata']['category']
            stats['by_category'][category] += 1
            
            for model, cycles in result['cycles_detected'].items():
                if cycles:
                    stats['by_model'][model]['scenarios_with_cycles'] += 1
                    stats['by_model'][model]['total_cycles'] += len(cycles)
                    
                    for cycle_data in cycles:
                        cycle = cycle_data['cycle']
                        stats['by_model'][model]['avg_cycle_length'].append(len(cycle))
        
        # محاسبه میانگین‌ها
        for model in stats['by_model']:
            lengths = stats['by_model'][model]['avg_cycle_length']
            if lengths:
                stats['by_model'][model]['avg_cycle_length'] = sum(lengths) / len(lengths)
            else:
                stats['by_model'][model]['avg_cycle_length'] = 0
        
        return stats
    
    def compare_models(self):
        """مقایسه عملکرد مدل‌های مختلف"""
        
        comparison = []
        
        for result in self.results:
            scenario_id = result['metadata']['scenario_id']
            
            for model in result['cycles_detected']:
                comparison.append({
                    'scenario_id': scenario_id,
                    'model': model,
                    'num_cycles': len(result['cycles_detected'][model]),
                    'has_inconsistency': len(result['cycles_detected'][model]) > 0
                })
        
        df = pd.DataFrame(comparison)
        return df
    
    def generate_report(self, output_file: str):
        """تولید گزارش کامل"""
        
        stats = self.compute_statistics()
        df = self.compare_models()
        
        report = f"""# Experimental Validation Results

## Overview
- Total scenarios: {stats['total_scenarios']}
- Categories: {dict(stats['by_category'])}

## Results by Model

"""
        for model, data in stats['by_model'].items():
            report += f"""### {model}
- Scenarios with inconsistencies: {data['scenarios_with_cycles']} / {stats['total_scenarios']}
- Total cycles detected: {data['total_cycles']}
- Average cycle length: {data['avg_cycle_length']:.2f}

"""
        
        # ذخیره
        Path(output_file).write_text(report)
        
        # نمودار
        pivot = df.pivot_table(
            index='model',
            values='has_inconsistency',
            aggfunc='mean'
        )
        
        pivot.plot(kind='bar', title='Inconsistency Detection Rate by Model')
        plt.ylabel('Proportion of Scenarios with Cycles')
        plt.tight_layout()
        plt.savefig(output_file.replace('.md', '.png'))
        
        print(f"✅ Report saved to: {output_file}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python analyze_results.py <results_file.json>")
        sys.exit(1)
    
    analyzer = ResultsAnalyzer(sys.argv[1])
    analyzer.generate_report("experiments/results/validation_report.md")
```

---

## 🚢 مرحله 6: دستورالعمل Deploy

### دستورات اجرا:

```bash
# 1. راه‌اندازی GitHub
cd /mnt/data
git init
git add .
git commit -m "Initial commit: Cycle Consistency Verification Framework"
git remote add origin https://github.com/YOUR_USERNAME/simplicial-llm-verification.git
git push -u origin main

# 2. راه‌اندازی Liara
liara login
cd deployment/
liara deploy --app simplicial-llm --platform python

# 3. اجرای آزمایش‌ها (remote)
liara shell --app simplicial-llm
python experiments/real_validation/run_experiments.py

# یا local (اگر API key ها را داشته باشید)
cd /mnt/data
python experiments/real_validation/run_experiments.py
```

---

## 📋 Checklist قبل از Deploy

- [ ] فایل `.gitignore` به‌درستی تنظیم شود
- [ ] API keys در `.env` باشند (نه در کد)
- [ ] `requirements.txt` کامل باشد
- [ ] `README.md` راهنمای واضح داشته باشد
- [ ] تست‌های موجود pass شوند (`pytest`)
- [ ] سناریوهای اولیه (10-20 مورد) آماده باشند
- [ ] Liara app ساخته شده باشد
- [ ] Environment variables در Liara تنظیم شوند

---

## 🎯 مزایای این رویکرد

✅ **مقاله فعلی:** آماده چاپ در کتاب Springer (بدون نیاز به تغییر)
✅ **داده‌های واقعی:** جمع‌آوری موازی برای نسخه ژورنال آینده
✅ **چند مدل:** مقایسه گسترده (GPT, Claude, Gemini, Mistral)
✅ **هزینه کم:** Liara ارزان‌تر از OpenAI مستقیم است
✅ **Open Source:** جامعه می‌تواند کمک کند
✅ **Reproducible:** همه چیز در GitHub موجود است

---

## 🕐 تخمین زمان

| مرحله | زمان |
|-------|------|
| راه‌اندازی GitHub | 1-2 ساعت |
| راه‌اندازی Liara | 2-3 ساعت |
| نوشتن LiaraAIClient | 3-4 ساعت |
| طراحی 50 سناریو | 1-2 روز |
| اجرای آزمایش‌ها | 2-3 روز (automated) |
| تحلیل نتایج | 1-2 روز |
| **جمع** | **~1 هفته** |

---

## 📞 منابع

- **Liara AI Docs:** https://docs.liara.ir/ai/
- **Liara CLI:** https://docs.liara.ir/cli/install/
- **GitHub Actions:** برای CI/CD (اختیاری)

---

**وضعیت: آماده برای شروع! 🚀**

نظر شما چیست؟ آیا الان شروع کنیم؟
