#!/usr/bin/env python3
"""
اجرای آزمایش‌های واقعی با مدل‌های مختلف AI در Liara
Real Validation Experiment Runner for Cycle Consistency Detection
"""

import json
import time
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from simplicial_llm.integration.liara_ai_client import LiaraAIClient


class ExperimentRunner:
    """
    مدیر اجرای آزمایش‌های واقعی
    Manages execution of real-world validation experiments
    """
    
    def __init__(self, scenarios_file: str, output_dir: Optional[str] = None):
        """
        مقداردهی اولیه
        
        Args:
            scenarios_file: مسیر فایل سناریوها
            output_dir: مسیر ذخیره نتایج (None = auto)
        """
        self.client = LiaraAIClient()
        self.scenarios = self.load_scenarios(scenarios_file)
        
        if output_dir is None:
            self.results_dir = Path(__file__).parent / "results"
        else:
            self.results_dir = Path(output_dir)
            
        self.results_dir.mkdir(exist_ok=True, parents=True)
        
        print(f"✓ Loaded {len(self.scenarios)} scenarios")
        print(f"✓ Results will be saved to: {self.results_dir}")
        
    def load_scenarios(self, file_path: str) -> List[Dict]:
        """بارگذاری سناریوها از فایل JSON"""
        with open(file_path) as f:
            data = json.load(f)
        return data['scenarios']
    
    def run_single_scenario(
        self, 
        scenario: Dict, 
        models: Optional[List[str]] = None
    ) -> Dict:
        """
        اجرای یک سناریو
        
        Args:
            scenario: دیکشنری سناریو
            models: لیست مدل‌ها (None = پیش‌فرض)
            
        Returns:
            نتایج کامل
        """
        print(f"\n{'=' * 60}")
        print(f"Scenario: {scenario['id']}")
        print(f"Category: {scenario['category']}")
        print(f"Text: {scenario['text']}")
        print(f"{'=' * 60}")
        
        start_time = time.time()
        
        try:
            result = self.client.run_full_scenario(
                agents=scenario['agents'],
                scenario=scenario['text'],
                models=models,
                verbose=True
            )
            
            elapsed = time.time() - start_time
            
            result['metadata'] = {
                'scenario_id': scenario['id'],
                'category': scenario['category'],
                'expected_complexity': scenario.get('expected_complexity', 'unknown'),
                'timestamp': datetime.now().isoformat(),
                'elapsed_seconds': round(elapsed, 2)
            }
            
            return result
            
        except Exception as e:
            print(f"\n❌ ERROR in scenario {scenario['id']}: {e}")
            return {
                'metadata': {
                    'scenario_id': scenario['id'],
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                }
            }
    
    def run_all(
        self, 
        models: Optional[List[str]] = None,
        start_from: int = 0,
        limit: Optional[int] = None
    ):
        """
        اجرای همه سناریوها
        
        Args:
            models: لیست مدل‌ها
            start_from: شروع از ایندکس (برای ادامه دادن)
            limit: محدودیت تعداد (None = همه)
        """
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"experiment_{timestamp}.json"
        
        scenarios_to_run = self.scenarios[start_from:]
        if limit:
            scenarios_to_run = scenarios_to_run[:limit]
        
        print(f"\n{'#' * 60}")
        print(f"# STARTING EXPERIMENT RUN")
        print(f"# Total scenarios: {len(scenarios_to_run)}")
        print(f"# Models: {models or ['gpt-3.5-turbo (default)']}")
        print(f"# Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'#' * 60}\n")
        
        all_results = []
        
        for i, scenario in enumerate(scenarios_to_run, 1):
            print(f"\n[{i}/{len(scenarios_to_run)}] Processing: {scenario['id']}")
            
            result = self.run_single_scenario(scenario, models)
            all_results.append(result)
            
            # ذخیره بعد از هر سناریو (safety)
            with open(results_file, 'w') as f:
                json.dump({
                    'experiment_metadata': {
                        'start_time': timestamp,
                        'total_scenarios': len(scenarios_to_run),
                        'completed': i,
                        'models': models or ['gpt-3.5-turbo']
                    },
                    'results': all_results
                }, f, indent=2)
            
            print(f"✓ Progress saved to: {results_file}")
            
            # تأخیر برای rate limiting
            if i < len(scenarios_to_run):
                print(f"\n⏳ Waiting 3 seconds before next scenario...")
                time.sleep(3)
        
        print(f"\n{'#' * 60}")
        print(f"# EXPERIMENT COMPLETED")
        print(f"# Total scenarios: {len(all_results)}")
        print(f"# Results saved to: {results_file}")
        print(f"# End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'#' * 60}\n")
        
        self._print_summary(all_results)
        
        return all_results, results_file
    
    def _print_summary(self, results: List[Dict]):
        """چاپ خلاصه نتایج"""
        
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        
        total_scenarios = len(results)
        successful = sum(1 for r in results if 'error' not in r.get('metadata', {}))
        
        print(f"Total scenarios: {total_scenarios}")
        print(f"Successful: {successful}")
        print(f"Failed: {total_scenarios - successful}")
        
        if successful > 0:
            # Aggregate by model
            models_data = {}
            for result in results:
                if 'statistics' in result:
                    for model, stats in result['statistics'].items():
                        if model not in models_data:
                            models_data[model] = {
                                'total_scenarios': 0,
                                'with_cycles': 0,
                                'total_cycles': 0
                            }
                        
                        models_data[model]['total_scenarios'] += 1
                        if stats['has_inconsistency']:
                            models_data[model]['with_cycles'] += 1
                        models_data[model]['total_cycles'] += stats['num_cycles']
            
            print("\nBy Model:")
            for model, data in models_data.items():
                rate = data['with_cycles'] / data['total_scenarios'] * 100
                print(f"  {model}:")
                print(f"    - Scenarios with cycles: {data['with_cycles']}/{data['total_scenarios']} ({rate:.1f}%)")
                print(f"    - Total cycles detected: {data['total_cycles']}")
        
        print("=" * 60 + "\n")


def main():
    """نقطه ورود اصلی"""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Run real validation experiments for cycle consistency detection'
    )
    parser.add_argument(
        '--scenarios',
        default='experiments/real_validation/scenarios.json',
        help='Path to scenarios JSON file'
    )
    parser.add_argument(
        '--models',
        nargs='+',
        default=['gpt-3.5-turbo'],
        help='List of models to use'
    )
    parser.add_argument(
        '--start-from',
        type=int,
        default=0,
        help='Start from scenario index (for resuming)'
    )
    parser.add_argument(
        '--limit',
        type=int,
        help='Limit number of scenarios to run'
    )
    parser.add_argument(
        '--output-dir',
        help='Output directory for results'
    )
    
    args = parser.parse_args()
    
    runner = ExperimentRunner(args.scenarios, args.output_dir)
    results, output_file = runner.run_all(
        models=args.models,
        start_from=args.start_from,
        limit=args.limit
    )
    
    print(f"\n✅ All done! Results in: {output_file}")


if __name__ == "__main__":
    main()
