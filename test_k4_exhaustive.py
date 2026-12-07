#!/usr/bin/env python3
"""
K₄ Exhaustive Validation Test

Tests ALL 64 possible edge labelings against ALL 16 possible vertex assignments
for the complete graph on 4 vertices. This provides complete empirical validation
of the independent report consistency theorem for this size.

Result metrics:
- True Positives: Consistent edge labelings correctly identified
- True Negatives: Inconsistent edge labelings correctly rejected
- False Positives: Should be 0 (inconsistent labeled as consistent)
- False Negatives: Should be 0 (consistent labeled as inconsistent)
"""

from itertools import product

def compute_reports_from_states(states):
    """
    Given vertex states, compute the edge reports.
    
    Args:
        states: tuple of 4 bits (x₁, x₂, x₃, x₄)
    
    Returns:
        tuple of 6 bits (y₁₂, y₁₃, y₁₄, y₂₃, y₂₄, y₃₄)
    """
    x1, x2, x3, x4 = states
    return (
        x1 ^ x2,  # y₁₂
        x1 ^ x3,  # y₁₃
        x1 ^ x4,  # y₁₄
        x2 ^ x3,  # y₂₃
        x2 ^ x4,  # y₂₄
        x3 ^ x4   # y₃₄
    )

def check_triangle_consistency(reports):
    """
    Check if edge reports satisfy all triangle conditions.
    
    Args:
        reports: tuple of 6 bits (y₁₂, y₁₃, y₁₄, y₂₃, y₂₄, y₃₄)
    
    Returns:
        True if all 4 triangles are consistent, False otherwise
    """
    y12, y13, y14, y23, y24, y34 = reports
    
    # Four triangles in K₄:
    t1 = (y12 ^ y23 ^ y13) == 0  # (1,2,3)
    t2 = (y12 ^ y24 ^ y14) == 0  # (1,2,4)
    t3 = (y13 ^ y34 ^ y14) == 0  # (1,3,4)
    t4 = (y23 ^ y34 ^ y24) == 0  # (2,3,4)
    
    return t1 and t2 and t3 and t4

def reference_agent_algorithm(reports):
    """
    Try to recover states using reference agent algorithm.
    
    Args:
        reports: tuple of 6 bits (y₁₂, y₁₃, y₁₄, y₂₃, y₂₄, y₃₄)
    
    Returns:
        tuple of 4 states or None if inconsistent
    """
    y12, y13, y14, y23, y24, y34 = reports
    
    # Use agent 1 as reference
    x1 = 0
    x2 = y12
    x3 = y13
    x4 = y14
    
    # Verify all edges
    if x1 ^ x2 != y12: return None
    if x1 ^ x3 != y13: return None
    if x1 ^ x4 != y14: return None
    if x2 ^ x3 != y23: return None
    if x2 ^ x4 != y24: return None
    if x3 ^ x4 != y34: return None
    
    return (x1, x2, x3, x4)

def brute_force_search(reports):
    """
    Exhaustively search all 16 possible state assignments.
    
    Args:
        reports: tuple of 6 bits
    
    Returns:
        list of consistent state assignments (may be 0, 2, or more)
    """
    solutions = []
    for states in product([0, 1], repeat=4):
        if compute_reports_from_states(states) == reports:
            solutions.append(states)
    return solutions

def main():
    print("="*70)
    print("K₄ EXHAUSTIVE VALIDATION TEST")
    print("="*70)
    print("\nTesting all 64 edge labelings against all 16 vertex assignments")
    print("This validates the independent report consistency theorem for K₄\n")
    
    # Ground truth: which edge labelings are consistent?
    consistent_by_brute_force = set()
    inconsistent_by_brute_force = set()
    
    for reports in product([0, 1], repeat=6):
        solutions = brute_force_search(reports)
        if solutions:
            consistent_by_brute_force.add(reports)
        else:
            inconsistent_by_brute_force.add(reports)
    
    print(f"Ground truth (brute force search):")
    print(f"  Consistent labelings: {len(consistent_by_brute_force)}")
    print(f"  Inconsistent labelings: {len(inconsistent_by_brute_force)}")
    print(f"  Total: {len(consistent_by_brute_force) + len(inconsistent_by_brute_force)}")
    
    # Test triangle check method
    print(f"\n{'─'*70}")
    print("METHOD 1: Triangle Consistency Check")
    print('─'*70)
    
    triangle_consistent = set()
    triangle_inconsistent = set()
    
    for reports in product([0, 1], repeat=6):
        if check_triangle_consistency(reports):
            triangle_consistent.add(reports)
        else:
            triangle_inconsistent.add(reports)
    
    print(f"  Labeled consistent: {len(triangle_consistent)}")
    print(f"  Labeled inconsistent: {len(triangle_inconsistent)}")
    
    # Confusion matrix
    true_positives = len(triangle_consistent & consistent_by_brute_force)
    false_positives = len(triangle_consistent & inconsistent_by_brute_force)
    true_negatives = len(triangle_inconsistent & inconsistent_by_brute_force)
    false_negatives = len(triangle_inconsistent & consistent_by_brute_force)
    
    print(f"\n  Confusion Matrix:")
    print(f"    True Positives:  {true_positives:2d}  (consistent → consistent)")
    print(f"    False Positives: {false_positives:2d}  (inconsistent → consistent) ⚠️")
    print(f"    True Negatives:  {true_negatives:2d}  (inconsistent → inconsistent)")
    print(f"    False Negatives: {false_negatives:2d}  (consistent → inconsistent) ⚠️")
    
    triangle_correct = (false_positives == 0 and false_negatives == 0)
    if triangle_correct:
        print(f"\n  ✓ PERFECT: Triangle method matches ground truth exactly")
    else:
        print(f"\n  ✗ ERROR: Triangle method has misclassifications")
    
    # Test reference agent algorithm
    print(f"\n{'─'*70}")
    print("METHOD 2: Reference Agent Algorithm")
    print('─'*70)
    
    ref_consistent = set()
    ref_inconsistent = set()
    
    for reports in product([0, 1], repeat=6):
        if reference_agent_algorithm(reports) is not None:
            ref_consistent.add(reports)
        else:
            ref_inconsistent.add(reports)
    
    print(f"  Labeled consistent: {len(ref_consistent)}")
    print(f"  Labeled inconsistent: {len(ref_inconsistent)}")
    
    # Confusion matrix
    true_positives = len(ref_consistent & consistent_by_brute_force)
    false_positives = len(ref_consistent & inconsistent_by_brute_force)
    true_negatives = len(ref_inconsistent & inconsistent_by_brute_force)
    false_negatives = len(ref_inconsistent & consistent_by_brute_force)
    
    print(f"\n  Confusion Matrix:")
    print(f"    True Positives:  {true_positives:2d}  (consistent → consistent)")
    print(f"    False Positives: {false_positives:2d}  (inconsistent → consistent) ⚠️")
    print(f"    True Negatives:  {true_negatives:2d}  (inconsistent → inconsistent)")
    print(f"    False Negatives: {false_negatives:2d}  (consistent → inconsistent) ⚠️")
    
    ref_correct = (false_positives == 0 and false_negatives == 0)
    if ref_correct:
        print(f"\n  ✓ PERFECT: Reference agent method matches ground truth exactly")
    else:
        print(f"\n  ✗ ERROR: Reference agent method has misclassifications")
    
    # Cross-check: do both methods agree?
    print(f"\n{'─'*70}")
    print("CROSS-CHECK: Do both methods agree?")
    print('─'*70)
    
    agreement = (triangle_consistent == ref_consistent)
    print(f"  Triangle method = Reference agent method: {agreement}")
    
    if not agreement:
        disagreements = triangle_consistent.symmetric_difference(ref_consistent)
        print(f"  Disagreements: {len(disagreements)}")
        for reports in list(disagreements)[:5]:  # Show first 5
            print(f"    {reports}")
    
    # Sample cases
    print(f"\n{'─'*70}")
    print("SAMPLE CASES")
    print('─'*70)
    
    # Case 1: All zeros (all agents in same state)
    reports = (0, 0, 0, 0, 0, 0)
    print(f"\nCase 1: All reports zero")
    print(f"  Reports: {reports}")
    print(f"  Triangle check: {check_triangle_consistency(reports)}")
    print(f"  Reference agent: {reference_agent_algorithm(reports)}")
    print(f"  Brute force: {brute_force_search(reports)}")
    
    # Case 2: Inconsistent triangle (1,1,1)
    reports = (1, 1, 1, 0, 0, 0)  # y₁₂=1, y₁₃=1, y₁₄=1, rest 0
    print(f"\nCase 2: Triangle (1,2,3) has (1,1,1)")
    print(f"  Reports: {reports}")
    print(f"  Triangle check: {check_triangle_consistency(reports)}")
    print(f"  Reference agent: {reference_agent_algorithm(reports)}")
    print(f"  Brute force: {brute_force_search(reports)}")
    
    # Case 3: Two groups (1,2 vs 3,4)
    # Group same: 0, group different: 1
    reports = (0, 1, 1, 1, 1, 0)  # y₁₂=0, y₁₃=1, y₁₄=1, y₂₃=1, y₂₄=1, y₃₄=0
    print(f"\nCase 3: Two groups {{1,2}} vs {{3,4}}")
    print(f"  Reports: {reports}")
    print(f"  Triangle check: {check_triangle_consistency(reports)}")
    print(f"  Reference agent: {reference_agent_algorithm(reports)}")
    print(f"  Brute force: {brute_force_search(reports)}")
    
    # Final verdict
    print(f"\n{'='*70}")
    print("FINAL VERDICT")
    print('='*70)
    
    if triangle_correct and ref_correct and agreement:
        print("✓ ALL TESTS PASSED")
        print("\n  Both methods correctly classify all 64 edge labelings")
        print("  No false positives or false negatives")
        print("  Triangle check ≡ Reference agent ≡ Brute force search")
        print("\n  The independent report consistency theorem is VALIDATED for K₄")
        return 0
    else:
        print("✗ TESTS FAILED")
        if not triangle_correct:
            print("  - Triangle method has errors")
        if not ref_correct:
            print("  - Reference agent method has errors")
        if not agreement:
            print("  - Methods disagree with each other")
        return 1

if __name__ == "__main__":
    exit(main())
