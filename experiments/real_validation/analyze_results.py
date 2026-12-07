#!/usr/bin/env python3
"""
تحلیل آماری نتایج آزمایش‌ها
Statistical Analysis of Experimental Results
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import statistics

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class ResultsAnalyzer:
    """
    تحلیلگر نتایج آزمایش‌های واقعی
    Analyzer for real validation experiment results
    """
    
    def __init__(self, results_file: str):
        """
        مقداردهی اولیه
        
        Args:
            results_file: مسیر فایل نتایج JSON
        """
        self.results_file = Path(results_file)
        self.data = self.load_results()
        
        print(f"✓ Loaded results from: {results_file}")
        print(f"✓ Total scenarios: {len(self.data['results'])}")
        
    def load_results(self) -> Dict:
        """بارگذاری نتایج از فایل JSON"""
        with open(self.results_file) as f:
            return json.load(f)
    
    def compute_basic_statistics(self) -> Dict:
        """
        محاسبه آمار پایه
        
        Returns:
            دیکشنری آمارها
        """
        results = self.data['results']
        
        stats = {
            'total_scenarios': len(results),
            'successful': 0,
            'failed': 0,
            'by_model': defaultdict(lambda: {
                'total': 0,
                'with_cycles': 0,
                'without_cycles': 0,
                'total_cycles': 0,
                'avg_confidence': []
            }),
            'by_category': defaultdict(lambda: {
                'total': 0,
                'with_cycles': 0,
                'models_agree': 0
            })
        }
        
        for result in results:
            metadata = result.get('metadata', {})
            
            if 'error' in metadata:
                stats['failed'] += 1
                continue
            
            stats['successful'] += 1
            category = metadata.get('category', 'unknown')
            stats['by_category'][category]['total'] += 1
            
            # آمار هر مدل
            if 'statistics' in result:
                models_with_cycles = []
                
                for model, model_stats in result['statistics'].items():
                    stats['by_model'][model]['total'] += 1
                    
                    if model_stats['has_inconsistency']:
                        stats['by_model'][model]['with_cycles'] += 1
                        models_with_cycles.append(model)
                    else:
                        stats['by_model'][model]['without_cycles'] += 1
                    
                    stats['by_model'][model]['total_cycles'] += model_stats['num_cycles']
                    
                    # Confidence از judgments
                    if 'judgments' in result and model in result['judgments']:
                        confidences = [
                            j.get('confidence', 0.0) 
                            for j in result['judgments'][model].values()
                        ]
                        if confidences:
                            stats['by_model'][model]['avg_confidence'].extend(confidences)
                
                # آیا مدل‌ها agree دارند؟
                if len(models_with_cycles) == 0 or len(models_with_cycles) == len(result['statistics']):
                    stats['by_category'][category]['models_agree'] += 1
                
                if len(models_with_cycles) > 0:
                    stats['by_category'][category]['with_cycles'] += 1
        
        # محاسبه میانگین confidence
        for model in stats['by_model']:
            confidences = stats['by_model'][model]['avg_confidence']
            if confidences:
                stats['by_model'][model]['avg_confidence'] = statistics.mean(confidences)
            else:
                stats['by_model'][model]['avg_confidence'] = 0.0
        
        return stats
    
    def compute_inter_model_agreement(self) -> Dict:
        """
        محاسبه توافق بین مدل‌ها
        
        Returns:
            میزان توافق بین هر جفت مدل
        """
        results = self.data['results']
        
        # جمع‌آوری پاسخ‌های هر مدل
        model_responses = defaultdict(list)
        
        for result in results:
            if 'statistics' not in result:
                continue
            
            scenario_id = result['metadata']['scenario_id']
            
            for model, stats in result['statistics'].items():
                model_responses[model].append({
                    'scenario_id': scenario_id,
                    'has_cycles': stats['has_inconsistency']
                })
        
        # محاسبه agreement بین هر جفت
        models = list(model_responses.keys())
        agreements = {}
        
        for i, model1 in enumerate(models):
            for model2 in models[i+1:]:
                pair_key = f"{model1} vs {model2}"
                
                # پیدا کردن سناریوهای مشترک
                scenarios1 = {r['scenario_id']: r['has_cycles'] for r in model_responses[model1]}
                scenarios2 = {r['scenario_id']: r['has_cycles'] for r in model_responses[model2]}
                
                common_scenarios = set(scenarios1.keys()) & set(scenarios2.keys())
                
                if not common_scenarios:
                    continue
                
                # محاسبه agreement
                agreements_count = sum(
                    1 for s in common_scenarios 
                    if scenarios1[s] == scenarios2[s]
                )
                
                agreement_rate = agreements_count / len(common_scenarios)
                
                agreements[pair_key] = {
                    'agreement_rate': agreement_rate,
                    'common_scenarios': len(common_scenarios),
                    'agreements': agreements_count
                }
        
        return agreements
    
    def compute_complexity_analysis(self) -> Dict:
        """
        تحلیل بر اساس پیچیدگی سناریو
        
        Returns:
            آمار بر اساس complexity
        """
        results = self.data['results']
        
        complexity_stats = defaultdict(lambda: {
            'total': 0,
            'with_cycles': 0,
            'avg_cycles': []
        })
        
        for result in results:
            if 'metadata' not in result or 'statistics' not in result:
                continue
            
            complexity = result['metadata'].get('expected_complexity', 'unknown')
            complexity_stats[complexity]['total'] += 1
            
            # میانگین تعداد cycle در همه مدل‌ها
            cycle_counts = [
                stats['num_cycles'] 
                for stats in result['statistics'].values()
            ]
            
            if any(c > 0 for c in cycle_counts):
                complexity_stats[complexity]['with_cycles'] += 1
            
            complexity_stats[complexity]['avg_cycles'].extend(cycle_counts)
        
        # محاسبه میانگین
        for complexity in complexity_stats:
            cycles = complexity_stats[complexity]['avg_cycles']
            if cycles:
                complexity_stats[complexity]['avg_cycles'] = statistics.mean(cycles)
            else:
                complexity_stats[complexity]['avg_cycles'] = 0.0
        
        return dict(complexity_stats)
    
    def generate_report(self, output_file: Optional[str] = None) -> str:
        """
        تولید گزارش کامل
        
        Args:
            output_file: مسیر ذخیره (None = print only)
            
        Returns:
            متن گزارش
        """
        basic_stats = self.compute_basic_statistics()
        agreements = self.compute_inter_model_agreement()
        complexity = self.compute_complexity_analysis()
        
        report_lines = []
        
        # Header
        report_lines.append("=" * 80)
        report_lines.append("EXPERIMENTAL RESULTS ANALYSIS")
        report_lines.append("=" * 80)
        report_lines.append(f"Results file: {self.results_file}")
        report_lines.append(f"Generated: {self.data['experiment_metadata'].get('start_time', 'unknown')}")
        report_lines.append("")
        
        # Overall statistics
        report_lines.append("OVERALL STATISTICS")
        report_lines.append("-" * 80)
        report_lines.append(f"Total scenarios: {basic_stats['total_scenarios']}")
        report_lines.append(f"Successful: {basic_stats['successful']}")
        report_lines.append(f"Failed: {basic_stats['failed']}")
        report_lines.append("")
        
        # Per-model statistics
        report_lines.append("PER-MODEL STATISTICS")
        report_lines.append("-" * 80)
        
        for model, stats in basic_stats['by_model'].items():
            rate = (stats['with_cycles'] / stats['total'] * 100) if stats['total'] > 0 else 0
            report_lines.append(f"\n{model}:")
            report_lines.append(f"  Total scenarios: {stats['total']}")
            report_lines.append(f"  With cycles: {stats['with_cycles']} ({rate:.1f}%)")
            report_lines.append(f"  Without cycles: {stats['without_cycles']}")
            report_lines.append(f"  Total cycles detected: {stats['total_cycles']}")
            report_lines.append(f"  Avg confidence: {stats['avg_confidence']:.3f}")
        
        report_lines.append("")
        
        # Inter-model agreement
        if agreements:
            report_lines.append("INTER-MODEL AGREEMENT")
            report_lines.append("-" * 80)
            
            for pair, data in agreements.items():
                report_lines.append(f"\n{pair}:")
                report_lines.append(f"  Agreement rate: {data['agreement_rate']:.1%}")
                report_lines.append(f"  Common scenarios: {data['common_scenarios']}")
                report_lines.append(f"  Agreements: {data['agreements']}")
            
            report_lines.append("")
        
        # Category analysis
        report_lines.append("BY CATEGORY")
        report_lines.append("-" * 80)
        
        for category, stats in basic_stats['by_category'].items():
            rate = (stats['with_cycles'] / stats['total'] * 100) if stats['total'] > 0 else 0
            agree_rate = (stats['models_agree'] / stats['total'] * 100) if stats['total'] > 0 else 0
            report_lines.append(f"\n{category}:")
            report_lines.append(f"  Total: {stats['total']}")
            report_lines.append(f"  With cycles: {stats['with_cycles']} ({rate:.1f}%)")
            report_lines.append(f"  Models agree: {stats['models_agree']} ({agree_rate:.1f}%)")
        
        report_lines.append("")
        
        # Complexity analysis
        if complexity:
            report_lines.append("BY COMPLEXITY")
            report_lines.append("-" * 80)
            
            for comp, stats in complexity.items():
                rate = (stats['with_cycles'] / stats['total'] * 100) if stats['total'] > 0 else 0
                report_lines.append(f"\n{comp}:")
                report_lines.append(f"  Total: {stats['total']}")
                report_lines.append(f"  With cycles: {stats['with_cycles']} ({rate:.1f}%)")
                report_lines.append(f"  Avg cycles: {stats['avg_cycles']:.2f}")
        
        report_lines.append("")
        report_lines.append("=" * 80)
        
        report = "\n".join(report_lines)
        
        # Save to file
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            print(f"✓ Report saved to: {output_file}")
        
        return report
    
    def export_csv(self, output_dir: str):
        """
        صادر کردن به CSV برای تحلیل بیشتر
        
        Args:
            output_dir: مسیر دایرکتوری خروجی
        """
        import csv
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True, parents=True)
        
        # CSV 1: Per-scenario summary
        scenarios_csv = output_path / "scenarios_summary.csv"
        with open(scenarios_csv, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'scenario_id', 'category', 'complexity', 
                'num_models', 'models_with_cycles', 'agreement'
            ])
            
            for result in self.data['results']:
                if 'metadata' not in result or 'statistics' not in result:
                    continue
                
                metadata = result['metadata']
                stats = result['statistics']
                
                models_with_cycles = sum(
                    1 for s in stats.values() if s['has_inconsistency']
                )
                
                # Agreement: all agree or all disagree
                agreement = (models_with_cycles == 0 or models_with_cycles == len(stats))
                
                writer.writerow([
                    metadata['scenario_id'],
                    metadata.get('category', 'unknown'),
                    metadata.get('expected_complexity', 'unknown'),
                    len(stats),
                    models_with_cycles,
                    'yes' if agreement else 'no'
                ])
        
        print(f"✓ Exported scenarios summary to: {scenarios_csv}")
        
        # CSV 2: Per-model per-scenario
        details_csv = output_path / "model_scenario_details.csv"
        with open(details_csv, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'scenario_id', 'model', 'has_cycles', 'num_cycles', 'avg_confidence'
            ])
            
            for result in self.data['results']:
                if 'metadata' not in result or 'statistics' not in result:
                    continue
                
                scenario_id = result['metadata']['scenario_id']
                
                for model, stats in result['statistics'].items():
                    # محاسبه avg confidence
                    if 'judgments' in result and model in result['judgments']:
                        confidences = [
                            j.get('confidence', 0.0)
                            for j in result['judgments'][model].values()
                        ]
                        avg_conf = statistics.mean(confidences) if confidences else 0.0
                    else:
                        avg_conf = 0.0
                    
                    writer.writerow([
                        scenario_id,
                        model,
                        'yes' if stats['has_inconsistency'] else 'no',
                        stats['num_cycles'],
                        f"{avg_conf:.3f}"
                    ])
        
        print(f"✓ Exported model details to: {details_csv}")


def main():
    """نقطه ورود اصلی"""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Analyze experimental results'
    )
    parser.add_argument(
        'results_file',
        help='Path to results JSON file'
    )
    parser.add_argument(
        '--output',
        help='Output file for report (default: print to stdout)'
    )
    parser.add_argument(
        '--csv',
        help='Export CSV files to directory'
    )
    
    args = parser.parse_args()
    
    analyzer = ResultsAnalyzer(args.results_file)
    
    # Generate report
    report = analyzer.generate_report(args.output)
    
    if not args.output:
        print(report)
    
    # Export CSV if requested
    if args.csv:
        analyzer.export_csv(args.csv)
    
    print("\n✅ Analysis complete!")


if __name__ == "__main__":
    main()
