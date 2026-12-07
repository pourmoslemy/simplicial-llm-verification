# Formal Proof: Independent Report Consistency

## Model Definition

**Setup:**
- Agents: $V = \{1, 2, \ldots, n\}$
- Hidden agent states: $x_i \in \{0, 1\}$ for each $i \in V$ (unknown/unobservable)
- Parity reports: $y_{ij} \in \{0, 1\}$ for each edge $(i,j)$
  - $y_{ij} = 0$ means "agents $i$ and $j$ are in the same state"
  - $y_{ij} = 1$ means "agents $i$ and $j$ are in different states"

**Consistency Definition:**
A set of reports $\{y_{ij}\}$ is **consistent** if there exists an assignment $\{x_i\}_{i \in V}$ such that:
$$y_{ij} = x_i \oplus x_j \quad \forall (i,j)$$

where $\oplus$ denotes XOR (addition modulo 2).

## Theorem (Triangle Consistency Criterion)

**Theorem 1:** On a complete graph $K_n$, a set of parity reports $\{y_{ij}\}$ is consistent if and only if for every triangle $(i,j,k)$:
$$y_{ij} \oplus y_{jk} \oplus y_{ki} = 0$$

## Proof

### Part 1: Necessity (⇒)

**Claim:** If reports are consistent, then every triangle satisfies the XOR condition.

**Proof:**
Suppose there exists an assignment $\{x_i\}$ such that $y_{ij} = x_i \oplus x_j$ for all edges.

For any triangle $(i,j,k)$, we compute:
$$\begin{align}
y_{ij} \oplus y_{jk} \oplus y_{ki} 
&= (x_i \oplus x_j) \oplus (x_j \oplus x_k) \oplus (x_k \oplus x_i) \\
&= x_i \oplus x_j \oplus x_j \oplus x_k \oplus x_k \oplus x_i \\
&= (x_i \oplus x_i) \oplus (x_j \oplus x_j) \oplus (x_k \oplus x_k) \\
&= 0 \oplus 0 \oplus 0 \\
&= 0
\end{align}$$

where we used:
- Associativity and commutativity of XOR
- $a \oplus a = 0$ for any bit $a$

Therefore, the triangle condition is satisfied. ∎

### Part 2: Sufficiency (⇐)

**Claim:** If every triangle satisfies the XOR condition, then the reports are consistent (on a connected graph).

**Proof (Constructive):**
Assume all triangles satisfy $y_{ij} \oplus y_{jk} \oplus y_{ki} = 0$.

**Step 1: Choose reference agent.**
Pick an arbitrary agent $r \in V$ as a reference. Set $x_r = 0$.

**Step 2: Define states for all other agents.**
For each agent $i \neq r$, define:
$$x_i = y_{ri}$$

This assignment is well-defined since the graph is complete (every agent is connected to $r$).

**Step 3: Verify consistency for edges.**
We need to show that $y_{ij} = x_i \oplus x_j$ for all edges $(i,j)$.

**Case 1:** Edge $(r, i)$ for $i \neq r$:
$$x_r \oplus x_i = 0 \oplus y_{ri} = y_{ri} \quad \checkmark$$

**Case 2:** Edge $(i, j)$ for $i, j \neq r$:
Consider triangle $(r, i, j)$. By assumption:
$$y_{ri} \oplus y_{ij} \oplus y_{jr} = 0$$

Rearranging (using $y_{jr} = y_{rj}$ by symmetry):
$$y_{ij} = y_{ri} \oplus y_{rj}$$

By our construction:
$$x_i \oplus x_j = y_{ri} \oplus y_{rj} = y_{ij} \quad \checkmark$$

Therefore, the assignment $\{x_i\}$ satisfies $y_{ij} = x_i \oplus x_j$ for all edges, proving the reports are consistent. ∎

## Key Properties

### Property 1: Minimal Verification
On a complete graph $K_n$, it suffices to check triangles containing the reference agent.

**Proof:** We only used triangles of the form $(r, i, j)$ in the sufficiency proof. These are exactly $\binom{n-1}{2}$ triangles, not all $\binom{n}{3}$ triangles.

**Complexity:** $O(n^2)$ triangle checks instead of $O(n^3)$.

### Property 2: Local-to-Global
The triangle condition is a **local** property (checks triples) that guarantees **global** consistency (existence of assignment for all $n$ agents).

### Property 3: Dimension Detection
On incomplete graphs or simplicial complexes with higher-dimensional simplices, the triangle check is not sufficient. Cycles of length $> 3$ require additional checks.

## Examples

### Example 1: Consistent Reports
```
Agents: {1, 2, 3}
Reports: y₁₂=1, y₂₃=0, y₁₃=1

Triangle check: 1 ⊕ 0 ⊕ 1 = 0 ✓

Recovered states (with x₁=0 as reference):
- x₁ = 0
- x₂ = y₁₂ = 1  
- x₃ = y₁₃ = 1

Verification:
- y₁₂ = x₁⊕x₂ = 0⊕1 = 1 ✓
- y₂₃ = x₂⊕x₃ = 1⊕1 = 0 ✓
- y₁₃ = x₁⊕x₃ = 0⊕1 = 1 ✓
```

### Example 2: Inconsistent Reports (Reviewer's Example)
```
Agents: {1, 2, 3}
Reports: y₁₂=1, y₂₃=1, y₁₃=1

Triangle check: 1 ⊕ 1 ⊕ 1 = 1 ≠ 0 ✗

This is INCONSISTENT. No assignment {xᵢ} can satisfy all three reports.

Attempted recovery (fails):
- x₁ = 0 (reference)
- x₂ = y₁₂ = 1
- x₃ = y₁₃ = 1

Check y₂₃: x₂⊕x₃ = 1⊕1 = 0 ≠ 1 = y₂₃ ✗
```

### Example 3: Four Agents with Planted Inconsistency
```
Agents: {1, 2, 3, 4}
Reports: 
- y₁₂=1, y₁₃=0, y₁₄=1
- y₂₃=1, y₂₄=0
- y₃₄=0

Triangle checks:
- (1,2,3): 1⊕1⊕0 = 0 ✓
- (1,2,4): 1⊕0⊕1 = 0 ✓
- (1,3,4): 0⊕0⊕1 = 1 ✗  [INCONSISTENT]
- (2,3,4): 1⊕0⊕0 = 1 ✗  [INCONSISTENT]

The system is globally inconsistent despite some triangles being valid.
```

## Comparison with Previous Definition

### Old Definition (FLAWED)
```
b(σ) = |{i ∈ σ : xᵢ = 1}| (mod 2)
δb(ABC) = b(AB) ⊕ b(AC) ⊕ b(BC)
        = (x_A⊕x_B) ⊕ (x_A⊕x_C) ⊕ (x_B⊕x_C)
        = 0  [always!]
```
**Problem:** Coboundary is identically zero. No inconsistencies can exist.

### New Definition (SOUND)
```
yᵢⱼ are independent reports (not derived from xᵢ)
Triangle check: yᵢⱼ ⊕ yⱼₖ ⊕ yₖᵢ
Can be nonzero when reports conflict
```
**Advantage:** Meaningful violations exist and are detectable.

## Complexity Analysis

**On complete graph $K_n$:**
- Edges: $\binom{n}{2} = O(n^2)$
- Triangles to check: $\binom{n-1}{2} = O(n^2)$ (using reference vertex optimization)
- Total time: $O(n^2)$

**On arbitrary graph $G$:**
- Need to check all triangles (not just reference-based)
- Triangles: $O(n^3)$ worst case
- For sparse graphs with $m$ edges: $O(m^{3/2})$ using edge-based enumeration

**On general simplicial complex:**
- Higher-order simplices require checking higher-dimensional boundaries
- For $k$-simplices: $O(n^k)$ worst case

## Conclusion

The independent report model provides:
1. **Sound mathematics:** Proof is rigorous and complete
2. **Meaningful problem:** Inconsistencies genuinely exist and are detectable  
3. **Practical verification:** $O(n^2)$ complexity on complete graphs
4. **Privacy preservation:** Don't need to know true agent states
5. **LLM applicability:** Reports extractable from agent dialogues

This is the correct foundation for the paper.
