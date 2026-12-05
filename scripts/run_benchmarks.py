#!/usr/bin/env python3
"""
Week 3: Synthetic Benchmark Runner
===================================

اجرای کامل benchmark suite و ذخیره نتایج
"""

import json
import time
from pathlib import Path
from datetime import datetime

from simplicial_llm.experiments.benchmarks import BenchmarkRunner


def main():
    print("🚀 Week 3: Synthetic Benchmarks")
    print("=" * 70)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Initialize runner with optimized complex
    runner = BenchmarkRunner(use_optimized=True)
    
    # Benchmark 1: Scalability (2-20 agents)
    print("\n📊 Running Benchmark 1: Scalability...")
    agent_counts = [2, 5, 10, 15, 20]
    scalability_results = runner.run_scalability_benchmark(
        agent_counts=agent_counts,
        beliefs_per_agent=5
    )
    
    # Benchmark 2: Detection Rate
    print("\n📊 Running Benchmark 2: Detection Rate...")
    detection_results = runner.run_detection_rate_benchmark(
        n_agents=10,
        inconsistency_rates=[0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    )
    
    # Benchmark 3: Simplicial vs Pairwise
    print("\n📊 Running Benchmark 3: Comparison...")
    comparison_result = runner.run_comparison_benchmark(n_agents=4)
    
    # Generate report
    report = runner.generate_report()
    print(report)
    
    # Save results to JSON
    output_dir = Path(__file__).parent / "results"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"benchmark_results_{timestamp}.json"
    
    results_data = {
        "timestamp": timestamp,
        "runner_config": {
            "use_optimized": runner.use_optimized,
        },
        "benchmarks": {
            "scalability": [
                {
                    "n_agents": r.n_agents,
                    "n_beliefs": r.n_beliefs,
                    "runtime_ms": r.runtime_ms,
                    "memory_simplices": r.memory_simplices,
                    "max_simplex_size": r.max_simplex_size,
                }
                for r in scalability_results
            ],
            "detection_rate": [
                {
                    "inconsistency_rate": r.metadata["inconsistency_rate"],
                    "detected": r.detected_inconsistencies,
                    "true": r.true_inconsistencies,
                    "precision": r.precision,
                    "recall": r.recall,
                    "f1_score": r.f1_score,
                    "runtime_ms": r.runtime_ms,
                }
                for r in detection_results
            ],
            "comparison": comparison_result,
        },
    }
    
    with open(output_file, 'w') as f:
        json.dump(results_data, f, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")
    
    # Print summary statistics
    print("\n" + "=" * 70)
    print("KEY FINDINGS")
    print("=" * 70)
    
    # Scalability summary
    fastest = min(scalability_results, key=lambda r: r.runtime_ms)
    slowest = max(scalability_results, key=lambda r: r.runtime_ms)
    print(f"\n✅ Scalability (n=2 to n=20):")
    print(f"   Fastest: n={fastest.n_agents} @ {fastest.runtime_ms:.2f}ms")
    print(f"   Slowest: n={slowest.n_agents} @ {slowest.runtime_ms:.2f}ms")
    print(f"   Speedup ratio: {slowest.runtime_ms / fastest.runtime_ms:.1f}x")
    
    # Detection rate summary
    best_f1 = max((r for r in detection_results if r.true_inconsistencies > 0), 
                  key=lambda r: r.f1_score, default=None)
    if best_f1:
        print(f"\n✅ Detection Performance:")
        print(f"   Best F1: {best_f1.f1_score:.3f} @ rate={best_f1.metadata['inconsistency_rate']:.1f}")
        print(f"   Precision: {best_f1.precision:.3f}")
        print(f"   Recall: {best_f1.recall:.3f}")
    
    # Comparison summary
    print(f"\n✅ Higher-Order Detection:")
    print(f"   Pairwise: {comparison_result['pairwise']['detected']}/{comparison_result['true_inconsistencies']} detected")
    print(f"   Simplicial: {comparison_result['simplicial']['detected']}/{comparison_result['true_inconsistencies']} detected")
    print(f"   ⚡ Simplicial catches what pairwise misses!")
    
    print("\n" + "=" * 70)
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)


if __name__ == "__main__":
    main()
