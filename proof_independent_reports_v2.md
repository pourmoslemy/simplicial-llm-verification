# Formal Proof: Independent Report Consistency Model (Revised)

**Date:** 1405/09/15 (2026-12-06)  
**Version:** 2.0 — Corrected for arbitrary graphs

---

## Theorem (Independent Report Consistency)

Let $G = (V, E)$ be an undirected graph where:
- $V = \{1, 2, \ldots, n\}$ represents agents
- Each agent has a hidden binary state $x_i \in \{0, 1\}$
- For each edge $(i,j) \in E$, we observe a **parity report** $y_{ij} \in \{0, 1\}$

The reports $\{y_{ij}\}$ are **consistent** (i.e., there exist states $\{x_i\}$ such that $y_{ij} = x_i \oplus x_j$ for all edges) **if and only if** the XOR over every cycle equals zero.

**Formally:**
$$\text{Reports consistent} \iff \bigoplus_{e \in C} y_e = 0 \quad \forall \text{ cycles } C$$

---

## Part 1: Necessity (⇒)

**Claim:** If reports are consistent, then the cycle condition holds.

**Proof:**
Suppose reports are consistent, i.e., there exist states $\{x_i\}$ such that $y_{ij} = x_i \oplus x_j$ for all edges $(i,j) \in E$.

Consider any cycle $C = (v_1, v_2, \ldots, v_k, v_1)$ in $G$. The XOR over the cycle is:
$$\bigoplus_{e \in C} y_e = y_{v_1v_2} \oplus y_{v_2v_3} \oplus \cdots \oplus y_{v_kv_1}$$

Substituting $y_{v_iv_{i+1}} = x_{v_i} \oplus x_{v_{i+1}}$:
$$= (x_{v_1} \oplus x_{v_2}) \oplus (x_{v_2} \oplus x_{v_3}) \oplus \cdots \oplus (x_{v_k} \oplus x_{v_1})$$

By associativity and commutativity of XOR, each $x_{v_i}$ appears exactly twice:
$$= x_{v_1} \oplus x_{v_1} \oplus x_{v_2} \oplus x_{v_2} \oplus \cdots \oplus x_{v_k} \oplus x_{v_k} = 0$$

Therefore, the cycle condition holds for all cycles. ∎

---

## Part 2: Sufficiency (⇐)

**Claim:** If the cycle condition holds, then the reports are consistent.

We prove this constructively by building an assignment $\{x_i\}$.

### Algorithm (Spanning Tree Method)

**Input:** Graph $G = (V, E)$ with reports $\{y_{ij}\}$ satisfying cycle condition  
**Output:** Assignment $\{x_i\}$ or detection of inconsistency

For each connected component of $G$:

1. **Build spanning tree $T$** using BFS or DFS from arbitrary root $r$
2. **Set root state:** $x_r = 0$
3. **Propagate states along tree edges:**
   - For each edge $(u, v) \in T$ traversed from $u$ to $v$:
   - Set $x_v = x_u \oplus y_{uv}$
4. **Verify all non-tree edges (back edges):**
   - For each back edge $(i, j) \in E \setminus T$:
   - Check: $y_{ij} \stackrel{?}{=} x_i \oplus x_j$
   - If any fails → INCONSISTENT

**Correctness:**

**Tree edges:** By construction, every tree edge $(u,v)$ satisfies:
$$y_{uv} = x_u \oplus x_v$$
(This is how we defined $x_v$.)

**Back edges:** Each back edge $(i,j)$ closes a cycle in $G$. Let $P$ be the unique path from $i$ to $j$ in the tree $T$. The back edge together with $P$ forms a cycle $C$.

The cycle XOR is:
$$\bigoplus_{e \in C} y_e = y_{ij} \oplus \bigoplus_{e \in P} y_e = 0 \quad \text{(by cycle condition)}$$

Therefore:
$$y_{ij} = \bigoplus_{e \in P} y_e$$

But the path XOR equals:
$$\bigoplus_{e \in P} y_e = x_i \oplus x_j$$
(This follows by telescoping: each intermediate vertex cancels out.)

Therefore: $y_{ij} = x_i \oplus x_j$ ✓

**Complexity:** $O(|V| + |E|)$ — one BFS/DFS plus one scan of all edges.

---

## Special Case: Complete Graphs

For **complete graphs** $K_n$, the cycle condition simplifies.

**Corollary:** On $K_n$, reports are consistent iff all **triangles** satisfy the XOR condition:
$$y_{ij} \oplus y_{jk} \oplus y_{ki} = 0 \quad \forall \text{ triangles } (i,j,k)$$

**Proof:** Every cycle in $K_n$ can be decomposed into triangles using chord edges. If all triangles satisfy the condition, all cycles do. ∎

**Optimized algorithm for $K_n$:**
1. Choose reference agent $r$, set $x_r = 0$
2. For all $i \neq r$: set $x_i = y_{ri}$
3. Verify: for all edges $(i,j)$ with $i,j \neq r$:
   - Check $y_{ij} = x_i \oplus x_j$ (equivalently, check triangle $(r,i,j)$)

**Complexity:** $O(n^2)$ — only need to check $\binom{n-1}{2}$ triangles containing $r$.

---

## Critical Counterexample: Why Triangles Alone Fail on General Graphs

**Graph:** 4-cycle $C_4$ with vertices $\{1,2,3,4\}$ and edges:
$$E = \{(1,2), (2,3), (3,4), (4,1)\}$$

**Reports:**
$$y_{12} = 0, \quad y_{23} = 0, \quad y_{34} = 0, \quad y_{41} = 1$$

**Triangle check:** No triangles exist in $C_4$ → no triangle checks fail.

**Cycle check:**
$$y_{12} \oplus y_{23} \oplus y_{34} \oplus y_{41} = 0 \oplus 0 \oplus 0 \oplus 1 = 1 \neq 0 \quad \text{✗ INCONSISTENT}$$

**Verification by exhaustive search:**
Try all 16 possible state assignments:
- If $x_1 = 0$: then $y_{12}=0 \Rightarrow x_2=0$, then $y_{23}=0 \Rightarrow x_3=0$, then $y_{34}=0 \Rightarrow x_4=0$
- But then $y_{41} = x_4 \oplus x_1 = 0 \oplus 0 = 0 \neq 1$ ✗
- If $x_1 = 1$: then $y_{12}=0 \Rightarrow x_2=1$, then $y_{23}=0 \Rightarrow x_3=1$, then $y_{34}=0 \Rightarrow x_4=1$
- But then $y_{41} = x_4 \oplus x_1 = 1 \oplus 1 = 0 \neq 1$ ✗

No assignment works → reports are inconsistent.

**Conclusion:** For graphs that are not complete, checking only triangles is **insufficient**.

---

## Semantic Clarifications

### Output Interpretation

**Consistent case:** The algorithm returns **an explanatory assignment**, not necessarily the true agent states.
- Both $\{x_i\}$ and $\{\overline{x_i}\}$ (global bit-flip) produce identical reports
- Privacy implication: Cannot recover true states from reports alone
- Accurate claim: *"Does not require direct observation of agent states"*
- Avoid: *"Privacy-preserving"* (overstates the guarantee)

**Inconsistent case:** The algorithm identifies a **conflict witness** (violated cycle), not error localization.
- Example: Triangle $(1,2,3)$ with reports $(1,1,1)$ is a conflict witness
- Does NOT identify which specific edge report is incorrect
- For LLM application: Can prove "these three judgments don't add up" but not "this judgment is wrong"

### Independence of Reports

**"Independent" means:** Reports $y_{ij}$ are **not computed from states $x_i$** at verification time.

**What it does NOT mean:**
- Statistical independence (reports can be correlated)
- Measured at different times (can be measured simultaneously)

**Key point:** The verifier observes only $\{y_{ij}\}$, not $\{x_i\}$. The existence of consistent $\{x_i\}$ is what the algorithm tests.

---

## Examples

### Example 1: Consistent Reports (Complete Graph)
```
Graph: K₃ (complete, 3 agents)
Reports: y₁₂=1, y₂₃=0, y₁₃=1

Triangle check: 1 ⊕ 0 ⊕ 1 = 0 ✓

Reference algorithm (r=1):
- x₁ = 0
- x₂ = y₁₂ = 1  
- x₃ = y₁₃ = 1

Verification:
- y₁₂ = x₁⊕x₂ = 0⊕1 = 1 ✓
- y₂₃ = x₂⊕x₃ = 1⊕1 = 0 ✓
- y₁₃ = x₁⊕x₃ = 0⊕1 = 1 ✓

CONSISTENT: One explanatory assignment is (0,1,1).
```

### Example 2: Inconsistent Reports (Complete Graph)
```
Graph: K₃
Reports: y₁₂=1, y₂₃=1, y₁₃=1

Triangle check: 1 ⊕ 1 ⊕ 1 = 1 ≠ 0 ✗

INCONSISTENT: No assignment satisfies all three reports.
Conflict witness: Triangle (1,2,3)
```

### Example 3: Four-Cycle (Non-Complete Graph)
```
Graph: C₄ with edges (1,2), (2,3), (3,4), (4,1)
Reports: y₁₂=0, y₂₃=0, y₃₄=0, y₄₁=1

Triangles: None exist → no triangle check fails
Cycle check: 0 ⊕ 0 ⊕ 0 ⊕ 1 = 1 ≠ 0 ✗

INCONSISTENT: Cycle condition violated.
Conflict witness: 4-cycle (1,2,3,4)
```

### Example 4: Four Agents, Complete Graph
```
Graph: K₄
Reports: 
  y₁₂=1, y₁₃=0, y₁₄=1
  y₂₃=1, y₂₄=0, y₃₄=0

Reference algorithm (r=1):
- x₁ = 0
- x₂ = y₁₂ = 1
- x₃ = y₁₃ = 0  
- x₄ = y₁₄ = 1

Verify non-reference triangles:
- (1,2,3): 1⊕1⊕0 = 0 ✓
- (1,2,4): 1⊕0⊕1 = 0 ✓
- (1,3,4): 0⊕0⊕1 = 1 ≠ 0 ✗
- (2,3,4): 1⊕0⊕0 = 1 ≠ 0 ✗

INCONSISTENT: Triangles (1,3,4) and (2,3,4) violate condition.
Conflict witnesses: Two triangles identified.
```

---

## Complexity Summary

| Graph Type | Criterion | Algorithm | Complexity |
|------------|-----------|-----------|------------|
| Complete $K_n$ | All triangles | Reference agent | $O(n^2)$ |
| Arbitrary $G$ | All cycles | Spanning tree + verify | $O(\|V\| + \|E\|)$ |
| Sparse $G$ ($\|E\| = O(\|V\|)$) | All cycles | Spanning tree + verify | $O(\|V\|)$ |

**Note:** For complete graphs, $|E| = \binom{n}{2} = O(n^2)$, so the spanning tree algorithm would be $O(n^2)$ anyway. The reference agent method is simpler and equally efficient.

---

## Application to LLM Multi-Agent Systems

### Scenario
Three LLMs judge whether agents A and B "agree" or "disagree" on a topic:
- LLM₁ observes (A, B) → reports y₁₂ = 1 ("disagree")
- LLM₂ observes (B, C) → reports y₂₃ = 1 ("disagree")  
- LLM₃ observes (A, C) → reports y₁₃ = 1 ("disagree")

### Analysis
Triangle check: $1 \oplus 1 \oplus 1 = 1 \neq 0$ → **INCONSISTENT**

**Interpretation:**
- These three parity judgments cannot all be correct simultaneously
- Conflict witness: The triangle (A, B, C) with reports (1,1,1)
- **What we cannot conclude:** Which specific LLM judgment is incorrect

### Value for Verification
- Detects logical impossibilities in multi-agent reports
- Does not require ground truth or direct state observation
- Provides concrete conflict witnesses for human review
- Scales efficiently: $O(n^2)$ for $n$ agents on complete graphs

---

## Conclusion

The **independent report consistency model** provides:

1. **Sound mathematical foundation:** Cycle criterion for arbitrary graphs, triangle criterion for complete graphs
2. **Efficient verification:** $O(|V| + |E|)$ general, $O(n^2)$ for complete graphs
3. **Clear semantics:** Explanatory assignments (not true states), conflict witnesses (not error localization)
4. **Practical applicability:** Detects logical impossibilities in multi-agent parity reports without ground truth

**Key limitation:** This is a known result in signed graphs / coding theory. The novelty for multi-agent LLM systems lies in:
- Extracting binary parity reports from natural language judgments
- Demonstrating empirical value for detecting LLM inconsistencies
- Providing interpretable conflict witnesses for human review

**Next step for publication:** Validate with real LLM dialogues showing:
1. Text of agent judgments
2. Extracted parity reports $y_{ij}$
3. Detected conflict witnesses
4. Human confirmation that conflicts are genuine
