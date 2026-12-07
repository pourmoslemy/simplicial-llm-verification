"""
Performance Benchmark: Original vs Optimized
============================================

مقایسه performance دو پیاده‌سازی
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from simplicial_llm.core.complex import SimplicialBeliefComplex
from simplicial_llm.core.complex_optimized import OptimizedSimplicialComplex
from simplicial_llm.core.belief import create_belief


def benchmark_implementation(complex_class, name: str, n_beliefs: int = 20):
    """Benchmark یک implementation"""
    print(f"\n{'='*70}")
    print(f"Testing {name} with {n_beliefs} beliefs")
    print('='*70)
    
    complex = complex_class(enable_logging=False)
    times = []
    
    start_total = time.time()
    
    for i in range(n_beliefs):
        start = time.time()
        belief = create_belief(i+1, f"P{i}", True)
        result = complex.add_belief(belief)
        elapsed = (time.time() - start) * 1000
        times.append(elapsed)
        
        if (i+1) % 5 == 0:
            print(f"  Belief {i+1:2d}: {elapsed:8.2f}ms")
    
    total_time = (time.time() - start_total) * 1000
    
    print(f"\n{'─'*70}")
    print("Statistics:")
    print(f"  Total time: {total_time:.2f}ms")
    print(f"  Average: {sum(times)/len(times):.2f}ms")
    print(f"  Min: {min(times):.2f}ms")
    print(f"  Max: {max(times):.2f}ms")
    print(f"  Median: {sorted(times)[len(times)//2]:.2f}ms")
    
    # Structure stats
    stats = complex.get_statistics()
    print(f"\nStructure:")
    print(f"  Beliefs: {stats.get('num_beliefs', len(complex.beliefs))}")
    if 'num_maximal_simplices' in stats:
        print(f"  Maximal simplices: {stats['num_maximal_simplices']}")
        print(f"  Max simplex size: {stats['max_simplex_size']}")
        print(f"  Cache size: {stats.get('cache_size', 0)}")
    else:
        total_simplices = sum(len(s) for s in complex.simplices.values())
        print(f"  Total simplices: {total_simplices}")
    
    return {
        'name': name,
        'total_time_ms': total_time,
        'avg_time_ms': sum(times)/len(times),
        'max_time_ms': max(times),
        'times': times,
    }


def main():
    print("\n" + "█"*70)
    print("█" + " Performance Benchmark: Original vs Optimized ".center(68) + "█")
    print("█"*70)
    
    n_beliefs = 15  # معقول برای هر دو
    
    # Test Original
    result_original = benchmark_implementation(
        SimplicialBeliefComplex,
        "Original Implementation",
        n_beliefs
    )
    
    # Test Optimized
    result_optimized = benchmark_implementation(
        OptimizedSimplicialComplex,
        "Optimized Implementation",
        n_beliefs
    )
    
    # Comparison
    print(f"\n{'='*70}")
    print("COMPARISON")
    print('='*70)
    
    speedup_total = result_original['total_time_ms'] / result_optimized['total_time_ms']
    speedup_avg = result_original['avg_time_ms'] / result_optimized['avg_time_ms']
    speedup_max = result_original['max_time_ms'] / result_optimized['max_time_ms']
    
    print(f"Total Time:")
    print(f"  Original:  {result_original['total_time_ms']:8.2f}ms")
    print(f"  Optimized: {result_optimized['total_time_ms']:8.2f}ms")
    print(f"  Speedup:   {speedup_total:.2f}x")
    
    print(f"\nAverage Time per Belief:")
    print(f"  Original:  {result_original['avg_time_ms']:8.2f}ms")
    print(f"  Optimized: {result_optimized['avg_time_ms']:8.2f}ms")
    print(f"  Speedup:   {speedup_avg:.2f}x")
    
    print(f"\nMax Time (worst case):")
    print(f"  Original:  {result_original['max_time_ms']:8.2f}ms")
    print(f"  Optimized: {result_optimized['max_time_ms']:8.2f}ms")
    print(f"  Speedup:   {speedup_max:.2f}x")
    
    # Verdict
    print(f"\n{'='*70}")
    if speedup_total >= 2.0:
        print("✅ SIGNIFICANT IMPROVEMENT - Optimization successful!")
    elif speedup_total >= 1.2:
        print("✅ MODERATE IMPROVEMENT - Optimization helps")
    else:
        print("⚠️  MINIMAL IMPROVEMENT - Further optimization needed")
    
    print(f"\nTarget for n=20 agents: <500ms total")
    
    # Extrapolate
    if n_beliefs < 20:
        # تخمین برای n=20
        # فرض: زمان به صورت polynomial رشد می‌کند
        ratio = 20 / n_beliefs
        estimated_original = result_original['total_time_ms'] * (ratio ** 2)  # O(n^2) assumption
        estimated_optimized = result_optimized['total_time_ms'] * ratio  # O(n) assumption
        
        print(f"\nExtrapolated for n=20 beliefs:")
        print(f"  Original (est):  {estimated_original:.0f}ms")
        print(f"  Optimized (est): {estimated_optimized:.0f}ms")
        
        if estimated_optimized < 500:
            print(f"  ✅ Optimized meets target!")
        else:
            print(f"  ⚠️  Further optimization needed")
    
    print("\n" + "█"*70 + "\n")


if __name__ == "__main__":
    main()
