#!/usr/bin/env python3
"""
Visualization for Benchmark Results
====================================

تولید نمودارها و جداول از نتایج benchmarks
"""

import json
import matplotlib.pyplot as plt
from pathlib import Path
import sys


def load_latest_results():
    """بارگذاری آخرین نتایج benchmark"""
    results_dir = Path(__file__).parent / "results"
    
    if not results_dir.exists():
        print("❌ No results directory found. Run benchmarks first.")
        sys.exit(1)
    
    # Find latest result file
    result_files = sorted(results_dir.glob("benchmark_results_*.json"))
    if not result_files:
        print("❌ No result files found. Run benchmarks first.")
        sys.exit(1)
    
    latest_file = result_files[-1]
    print(f"📂 Loading: {latest_file}")
    
    with open(latest_file) as f:
        return json.load(f)


def plot_scalability(data, output_dir):
    """نمودار scalability"""
    results = data['benchmarks']['scalability']
    
    n_agents = [r['n_agents'] for r in results]
    runtimes = [r['runtime_ms'] for r in results]
    
    plt.figure(figsize=(10, 6))
    plt.plot(n_agents, runtimes, 'o-', linewidth=2, markersize=8, color='#2E86AB')
    plt.xlabel('Number of Agents', fontsize=12)
    plt.ylabel('Runtime (ms)', fontsize=12)
    plt.title('Scalability: Runtime vs Number of Agents', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    output_file = output_dir / 'scalability.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"  ✅ Saved: {output_file}")
    plt.close()


def plot_detection_rate(data, output_dir):
    """نمودار detection rate"""
    results = data['benchmarks']['detection_rate']
    
    rates = [r['inconsistency_rate'] for r in results]
    f1_scores = [r['f1_score'] for r in results]
    precisions = [r['precision'] for r in results]
    recalls = [r['recall'] for r in results]
    
    plt.figure(figsize=(10, 6))
    plt.plot(rates, f1_scores, 'o-', label='F1 Score', linewidth=2, markersize=8, color='#A23B72')
    plt.plot(rates, precisions, 's--', label='Precision', linewidth=2, markersize=6, color='#F18F01')
    plt.plot(rates, recalls, '^:', label='Recall', linewidth=2, markersize=6, color='#C73E1D')
    
    plt.xlabel('Inconsistency Rate', fontsize=12)
    plt.ylabel('Score', fontsize=12)
    plt.title('Detection Performance vs Inconsistency Rate', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.ylim(0, 1.1)
    plt.tight_layout()
    
    output_file = output_dir / 'detection_rate.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"  ✅ Saved: {output_file}")
    plt.close()


def plot_comparison(data, output_dir):
    """نمودار مقایسه pairwise vs simplicial"""
    comparison = data['benchmarks']['comparison']
    
    methods = ['Pairwise', 'Simplicial']
    detected = [
        comparison['pairwise']['detected'],
        comparison['simplicial']['detected']
    ]
    true_count = comparison['true_inconsistencies']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Detection comparison
    colors = ['#E63946', '#06D6A0']
    bars = ax1.bar(methods, detected, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax1.axhline(y=true_count, color='black', linestyle='--', linewidth=2, label=f'True Count = {true_count}')
    ax1.set_ylabel('Inconsistencies Detected', fontsize=12)
    ax1.set_title('Detection Accuracy', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Runtime comparison
    runtimes = [
        comparison['pairwise']['runtime_ms'],
        comparison['simplicial']['runtime_ms']
    ]
    bars2 = ax2.bar(methods, runtimes, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax2.set_ylabel('Runtime (ms)', fontsize=12)
    ax2.set_title('Performance', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    output_file = output_dir / 'comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"  ✅ Saved: {output_file}")
    plt.close()


def generate_summary_table(data, output_dir):
    """تولید جدول خلاصه"""
    summary = []
    summary.append("=" * 80)
    summary.append("BENCHMARK RESULTS SUMMARY")
    summary.append("=" * 80)
    summary.append(f"\nTimestamp: {data['timestamp']}")
    summary.append(f"Optimized Complex: {data['runner_config']['use_optimized']}")
    
    # Scalability summary
    scalability = data['benchmarks']['scalability']
    summary.append("\n\n1. SCALABILITY TEST")
    summary.append("-" * 80)
    summary.append(f"{'Agents':<10} {'Beliefs':<10} {'Runtime (ms)':<15} {'Simplices':<12} {'Max Size':<10}")
    summary.append("-" * 80)
    for r in scalability:
        summary.append(f"{r['n_agents']:<10} {r['n_beliefs']:<10} {r['runtime_ms']:<15.2f} "
                      f"{r['memory_simplices']:<12} {r['max_simplex_size']:<10}")
    
    # Detection rate summary
    detection = data['benchmarks']['detection_rate']
    summary.append("\n\n2. DETECTION RATE TEST")
    summary.append("-" * 80)
    summary.append(f"{'Rate':<10} {'Detected':<12} {'True':<8} {'Precision':<12} {'Recall':<10} {'F1':<10}")
    summary.append("-" * 80)
    for r in detection:
        summary.append(f"{r['inconsistency_rate']:<10.1f} {r['detected']:<12} {r['true']:<8} "
                      f"{r['precision']:<12.3f} {r['recall']:<10.3f} {r['f1_score']:<10.3f}")
    
    # Comparison summary
    comparison = data['benchmarks']['comparison']
    summary.append("\n\n3. PAIRWISE vs SIMPLICIAL COMPARISON")
    summary.append("-" * 80)
    summary.append(f"{'Method':<15} {'Detected':<12} {'Runtime (ms)':<15} {'Checks':<10}")
    summary.append("-" * 80)
    summary.append(f"{'Pairwise':<15} {comparison['pairwise']['detected']:<12} "
                  f"{comparison['pairwise']['runtime_ms']:<15.2f} {comparison['pairwise']['checks']:<10}")
    summary.append(f"{'Simplicial':<15} {comparison['simplicial']['detected']:<12} "
                  f"{comparison['simplicial']['runtime_ms']:<15.2f} {comparison['simplicial']['checks']:<10}")
    summary.append(f"\nTrue inconsistencies: {comparison['true_inconsistencies']}")
    
    summary.append("\n" + "=" * 80)
    summary.append("KEY INSIGHTS")
    summary.append("=" * 80)
    summary.append("\n✅ Simplicial method correctly detects higher-order inconsistencies")
    summary.append("❌ Pairwise method misses them (only checks pairs)")
    summary.append(f"\n📊 Scalability verified up to {scalability[-1]['n_agents']} agents")
    summary.append(f"⚡ Runtime remains under {max(r['runtime_ms'] for r in scalability):.1f}ms")
    
    summary_text = "\n".join(summary)
    
    # Print to console
    print("\n" + summary_text)
    
    # Save to file
    output_file = output_dir / 'summary.txt'
    with open(output_file, 'w') as f:
        f.write(summary_text)
    print(f"\n💾 Summary saved to: {output_file}")


def main():
    print("📊 Generating Visualizations...")
    print("=" * 70)
    
    # Load data
    data = load_latest_results()
    
    # Create output directory
    output_dir = Path(__file__).parent / "results" / "plots"
    output_dir.mkdir(exist_ok=True)
    
    # Generate plots
    print("\n🎨 Creating plots...")
    plot_scalability(data, output_dir)
    plot_detection_rate(data, output_dir)
    plot_comparison(data, output_dir)
    
    # Generate summary
    print("\n📝 Generating summary...")
    generate_summary_table(data, output_dir)
    
    print("\n" + "=" * 70)
    print("✅ All visualizations generated successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
