#!/usr/bin/env python3
"""
C₄ Counterexample Test: Why Triangles Alone Fail on General Graphs

This test validates the critical counterexample from the proof:
A 4-cycle with reports (0,0,0,1) has zero triangles, so triangle-checking
would incorrectly label it as consistent. The spanning tree algorithm
correctly identifies it as inconsistent.
"""

def spanning_tree_check(edges, reports):
    """
    Check consistency using spanning tree algorithm.
    
    Args:
        edges: list of (i,j) tuples (undirected)
        reports: dict of (i,j) -> y_ij
    
    Returns:
        (is_consistent, states or conflict_witness)
    """
    # Build adjacency list
    adj = {}
    for (i, j) in edges:
        adj.setdefault(i, []).append(j)
        adj.setdefault(j, []).append(i)
    
    # Choose root (vertex 1)
    root = 1
    states = {root: 0}
    visited = {root}
    queue = [root]
    tree_edges = set()
    
    # BFS to build spanning tree and assign states
    while queue:
        u = queue.pop(0)
        for v in adj.get(u, []):
            if v not in visited:
                visited.add(v)
                # Determine edge key (always min,max order)
                edge_key = (min(u,v), max(u,v))
                y_uv = reports[edge_key]
                # Assign state: x_v = x_u ⊕ y_uv
                states[v] = states[u] ^ y_uv
                tree_edges.add(edge_key)
                queue.append(v)
    
    # Verify all non-tree edges (back edges)
    for edge in edges:
        edge_key = (min(edge[0], edge[1]), max(edge[0], edge[1]))
        if edge_key not in tree_edges:
            # Back edge - check consistency
            i, j = edge_key
            expected = reports[edge_key]
            computed = states[i] ^ states[j]
            if expected != computed:
                # Find the cycle this back edge closes
                return (False, {
                    'conflict_type': 'back_edge_violation',
                    'edge': edge_key,
                    'expected': expected,
                    'computed': computed,
                    'states': states
                })
    
    return (True, states)

def triangle_check(edges, reports):
    """
    Check consistency using triangle criterion (only works for complete graphs).
    
    Returns:
        (is_consistent, triangles_checked)
    """
    vertices = set()
    for (i, j) in edges:
        vertices.add(i)
        vertices.add(j)
    
    triangles_checked = 0
    
    # Check all possible triangles
    vertices = sorted(vertices)
    for i in range(len(vertices)):
        for j in range(i+1, len(vertices)):
            for k in range(j+1, len(vertices)):
                v1, v2, v3 = vertices[i], vertices[j], vertices[k]
                
                # Check if all three edges exist
                e1 = (min(v1,v2), max(v1,v2))
                e2 = (min(v2,v3), max(v2,v3))
                e3 = (min(v1,v3), max(v1,v3))
                
                if e1 in reports and e2 in reports and e3 in reports:
                    # Triangle exists - check consistency
                    xor = reports[e1] ^ reports[e2] ^ reports[e3]
                    triangles_checked += 1
                    if xor != 0:
                        return (False, triangles_checked)
    
    return (True, triangles_checked)

def main():
    print("="*70)
    print("C₄ COUNTEREXAMPLE: Why Triangle Checking Fails on General Graphs")
    print("="*70)
    print()
    
    # Define the 4-cycle
    edges = [(1,2), (2,3), (3,4), (4,1)]
    reports = {
        (1,2): 0,
        (2,3): 0,
        (3,4): 0,
        (1,4): 1  # This edge creates inconsistency
    }
    
    print("Graph: 4-cycle C₄")
    print("Vertices: {1, 2, 3, 4}")
    print("Edges: (1,2), (2,3), (3,4), (4,1)")
    print()
    print("Reports:")
    for edge in edges:
        key = (min(edge[0], edge[1]), max(edge[0], edge[1]))
        print(f"  y_{edge[0]}{edge[1]} = {reports[key]}")
    print()
    
    # Method 1: Triangle check
    print("─"*70)
    print("METHOD 1: Triangle Consistency Check")
    print("─"*70)
    
    triangle_result, triangles_checked = triangle_check(edges, reports)
    
    print(f"Triangles found: {triangles_checked}")
    print(f"Result: {'CONSISTENT' if triangle_result else 'INCONSISTENT'}")
    
    if triangles_checked == 0:
        print()
        print("⚠️  WARNING: No triangles exist in C₄!")
        print("   Triangle checking cannot detect inconsistency.")
        print("   This method is INCOMPLETE for non-complete graphs.")
    
    print()
    
    # Method 2: Spanning tree
    print("─"*70)
    print("METHOD 2: Spanning Tree Algorithm (Correct Method)")
    print("─"*70)
    
    spanning_result, details = spanning_tree_check(edges, reports)
    
    if spanning_result:
        print(f"Result: CONSISTENT")
        print(f"Recovered states: {details}")
    else:
        print(f"Result: INCONSISTENT")
        print(f"Conflict type: {details['conflict_type']}")
        print(f"Violated back edge: {details['edge']}")
        print(f"  Expected report: {details['expected']}")
        print(f"  Computed from states: {details['computed']}")
        print(f"  States assigned: {details['states']}")
    
    print()
    
    # Verify by checking cycle manually
    print("─"*70)
    print("MANUAL VERIFICATION: Cycle XOR")
    print("─"*70)
    
    cycle_xor = reports[(1,2)] ^ reports[(2,3)] ^ reports[(3,4)] ^ reports[(1,4)]
    print(f"Cycle (1→2→3→4→1):")
    print(f"  y₁₂ ⊕ y₂₃ ⊕ y₃₄ ⊕ y₄₁")
    print(f"  = {reports[(1,2)]} ⊕ {reports[(2,3)]} ⊕ {reports[(3,4)]} ⊕ {reports[(1,4)]}")
    print(f"  = {cycle_xor}")
    print()
    
    if cycle_xor != 0:
        print("✗ Cycle XOR ≠ 0 → INCONSISTENT")
        print()
        print("No assignment {x₁, x₂, x₃, x₄} can satisfy all four reports.")
    else:
        print("✓ Cycle XOR = 0 → CONSISTENT")
    
    print()
    
    # Try all 16 possible state assignments (brute force)
    print("─"*70)
    print("BRUTE FORCE VERIFICATION: Try All 16 Assignments")
    print("─"*70)
    
    found_solution = False
    for x1 in [0, 1]:
        for x2 in [0, 1]:
            for x3 in [0, 1]:
                for x4 in [0, 1]:
                    # Check if this assignment satisfies all reports
                    if (x1 ^ x2) == reports[(1,2)] and \
                       (x2 ^ x3) == reports[(2,3)] and \
                       (x3 ^ x4) == reports[(3,4)] and \
                       (x1 ^ x4) == reports[(1,4)]:
                        print(f"✓ Found solution: (x₁={x1}, x₂={x2}, x₃={x3}, x₄={x4})")
                        found_solution = True
    
    if not found_solution:
        print("✗ No solution found among all 16 possible assignments")
        print()
        print("Example: Starting from x₁=0:")
        print("  y₁₂=0 → x₂ = x₁⊕0 = 0")
        print("  y₂₃=0 → x₃ = x₂⊕0 = 0")
        print("  y₃₄=0 → x₄ = x₃⊕0 = 0")
        print("  But y₄₁ should be x₄⊕x₁ = 0⊕0 = 0")
        print("  Given y₄₁=1 → CONTRADICTION!")
    
    print()
    
    # Final verdict
    print("="*70)
    print("CONCLUSION")
    print("="*70)
    
    print()
    print("Triangle checking:  ", end="")
    if triangle_result and not spanning_result:
        print("✗ FALSE NEGATIVE (missed inconsistency)")
    elif not triangle_result and spanning_result:
        print("✗ FALSE POSITIVE (rejected valid reports)")
    elif triangle_result == spanning_result:
        print("✓ Correct (but only by accident - no triangles checked!)")
    
    print("Spanning tree:      ", end="")
    if spanning_result == (cycle_xor == 0):
        print("✓ Correct (matches cycle criterion)")
    else:
        print("✗ Incorrect")
    
    print("Cycle XOR:          ", end="")
    if cycle_xor == 0:
        print("✓ Consistent")
    else:
        print("✗ Inconsistent")
    
    print("Brute force:        ", end="")
    if found_solution:
        print("✓ Solution exists")
    else:
        print("✗ No solution exists")
    
    print()
    print("─"*70)
    print()
    
    if not triangle_result and not spanning_result and cycle_xor != 0 and not found_solution:
        print("✓ ALL METHODS AGREE: Reports are INCONSISTENT")
        print()
        print("Key insight: Triangle checking gave wrong answer because")
        print("C₄ contains NO triangles. This demonstrates why the")
        print("triangle criterion only works for COMPLETE graphs.")
        return 0
    elif triangle_result and not spanning_result and cycle_xor != 0 and not found_solution:
        print("⚠️  CRITICAL FINDING:")
        print()
        print("Triangle checking: CONSISTENT (WRONG - found no triangles)")
        print("All other methods: INCONSISTENT (CORRECT)")
        print()
        print("This proves triangle checking is INSUFFICIENT for general graphs.")
        print("The cycle criterion (via spanning tree) is REQUIRED.")
        return 0
    else:
        print("✗ Methods disagree - implementation error")
        return 1

if __name__ == "__main__":
    exit(main())
