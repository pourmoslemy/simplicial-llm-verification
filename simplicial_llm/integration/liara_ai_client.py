"""
کلاینت برای استفاده از مدل‌های AI موجود در Liara
Liara AI Client for Multi-Agent Parity Report Collection
"""

import os
import requests
from typing import List, Dict, Any, Optional
import json
import time
from itertools import combinations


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
    
    def __init__(self, api_key: Optional[str] = None, endpoint: Optional[str] = None):
        """
        مقداردهی اولیه کلاینت
        
        Args:
            api_key: کلید API لیارا (اگر None باشد از محیط خوانده می‌شود)
            endpoint: آدرس API (پیش‌فرض: Liara AI endpoint)
        """
        self.endpoint = endpoint or os.getenv('LIARA_AI_ENDPOINT', 'https://api.liara.ir/v1/ai')
        self.api_key = api_key or os.getenv('LIARA_AI_KEY')
        
        if not self.api_key:
            print("Warning: LIARA_AI_KEY not set. Using fallback mode.")
        
        self.default_timeout = 30
        self.retry_attempts = 3
        self.retry_delay = 2
        
    def get_parity_judgment(
        self, 
        agent1: str, 
        agent2: str, 
        scenario: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        استخراج قضاوت زوجی از یک مدل AI
        
        Args:
            agent1: نام عامل اول
            agent2: نام عامل دوم  
            scenario: سناریو (مثلاً "both support increasing research funding")
            model: مدل AI مورد استفاده
            temperature: میزان خلاقیت مدل (0-1)
            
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

Question: Do {agent1} and {agent2} likely have the SAME position or DIFFERENT positions on this scenario?

Think step by step:
1. Consider what position {agent1} might take
2. Consider what position {agent2} might take  
3. Determine if they align (SAME) or differ (DIFFERENT)

Your response must be EXACTLY one word: "SAME" or "DIFFERENT"

Answer:"""

        for attempt in range(self.retry_attempts):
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
                            {"role": "system", "content": "You are a precise analyst. Answer only with 'SAME' or 'DIFFERENT'."},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": temperature,
                        "max_tokens": 50
                    },
                    timeout=self.default_timeout
                )
                
                response.raise_for_status()
                data = response.json()
                
                raw_text = data['choices'][0]['message']['content'].strip()
                
                # Parse judgment
                if "SAME" in raw_text.upper():
                    judgment = 0
                elif "DIFFERENT" in raw_text.upper():
                    judgment = 1
                else:
                    # Fallback: try to infer
                    print(f"Warning: Ambiguous response: {raw_text}")
                    judgment = 1  # Default to different if unclear
                
                return {
                    'judgment': judgment,
                    'confidence': 1.0,  # Can be enhanced with logprobs
                    'reasoning': raw_text,
                    'model': model,
                    'raw_response': raw_text,
                    'agent1': agent1,
                    'agent2': agent2,
                    'scenario': scenario
                }
                
            except requests.exceptions.RequestException as e:
                if attempt < self.retry_attempts - 1:
                    print(f"Attempt {attempt + 1} failed: {e}. Retrying in {self.retry_delay}s...")
                    time.sleep(self.retry_delay)
                    continue
                else:
                    print(f"Error calling Liara AI after {self.retry_attempts} attempts: {e}")
                    return {
                        'judgment': None,
                        'error': str(e),
                        'model': model,
                        'agent1': agent1,
                        'agent2': agent2
                    }
        
        return {
            'judgment': None,
            'error': 'Max retries exceeded',
            'model': model
        }
    
    def run_full_scenario(
        self,
        agents: List[str],
        scenario: str,
        models: Optional[List[str]] = None,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        اجرای یک سناریو کامل با چندین مدل
        
        Args:
            agents: لیست نام عامل‌ها (مثلاً ['Alice', 'Bob', 'Charlie', 'Diana'])
            scenario: متن سناریو
            models: لیست مدل‌ها (None = استفاده از مدل‌های پیش‌فرض)
            verbose: نمایش پیشرفت
            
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
                },
                'statistics': {...}
            }
        """
        
        if models is None:
            models = [
                "gpt-3.5-turbo",
                # Add more as available in Liara
            ]
        
        from simplicial_llm.core.complex import SimplicialComplex
        
        results = {
            'scenario': scenario,
            'agents': agents,
            'reports': {},
            'cycles_detected': {},
            'raw_judgments': {},
            'statistics': {}
        }
        
        for model in models:
            if verbose:
                print(f"\n🤖 Running with {model}...")
            
            reports = {}
            raw_judgments = []
            
            # جمع‌آوری همه گزارش‌های زوجی
            pairs = list(combinations(agents, 2))
            for i, (a1, a2) in enumerate(pairs, 1):
                if verbose:
                    print(f"  [{i}/{len(pairs)}] Querying {a1}-{a2}...", end=" ")
                
                result = self.get_parity_judgment(a1, a2, scenario, model)
                raw_judgments.append(result)
                
                if result['judgment'] is not None:
                    edge = f"{a1}{a2}"
                    reports[edge] = result['judgment']
                    if verbose:
                        print(f"{'SAME' if result['judgment'] == 0 else 'DIFFERENT'}")
                else:
                    if verbose:
                        print(f"ERROR: {result.get('error', 'Unknown')}")
                
                # Rate limiting
                time.sleep(0.5)
            
            results['reports'][model] = reports
            results['raw_judgments'][model] = raw_judgments
            
            # بررسی سازگاری
            if reports:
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
                
                results['statistics'][model] = {
                    'total_reports': len(reports),
                    'same_reports': sum(1 for v in reports.values() if v == 0),
                    'different_reports': sum(1 for v in reports.values() if v == 1),
                    'num_cycles': len(cycles),
                    'has_inconsistency': len(cycles) > 0
                }
                
                if verbose:
                    print(f"  ✓ {len(cycles)} inconsistent cycles found")
            else:
                if verbose:
                    print(f"  ✗ No valid reports collected")
        
        return results


# مثال استفاده / Example usage
if __name__ == "__main__":
    client = LiaraAIClient()
    
    print("=" * 60)
    print("Liara AI Client - Cycle Consistency Test")
    print("=" * 60)
    
    result = client.run_full_scenario(
        agents=['Alice', 'Bob', 'Charlie', 'Diana'],
        scenario="Increasing government funding for AI safety research",
        models=['gpt-3.5-turbo'],
        verbose=True
    )
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(json.dumps(result['statistics'], indent=2))
    
    if result['cycles_detected'].get('gpt-3.5-turbo'):
        print("\n⚠️  Inconsistencies detected:")
        for cycle_data in result['cycles_detected']['gpt-3.5-turbo']:
            print(f"  Cycle: {' → '.join(cycle_data['cycle'])}")
            print(f"  Witness edge: {cycle_data['witness']}")
