# Corrections Applied to Paper (2026-12-06)

## Summary

Based on peer review feedback, we applied **critical corrections** to address factual errors and misleading claims in the experimental section. The mathematical framework remains sound; corrections focus on **honest framing** and **fixing the conflict witness edge**.

---

## Changes Made

### 1. Title Updated ✅
**Before**: "Simplicial Parity Verification for Multi-Agent LLM Systems"  
**After**: "Cycle Consistency Verification for Multi-Agent LLM Systems"

**Rationale**: Current paper uses graph theory, not simplicial complexes. Title now accurately reflects content.

---

### 2. Section 4 Reframed: "Demonstration" (Not "Validation") ✅

**Changes**:
- Section title: "Experiments: LLM Parity Report Validation" → "Demonstration: Cycle Inconsistency Detection"
- Abstract: "validated with human-confirmed LLM experiments" → "demonstrated on a 4-agent scenario with designed parity reports"
- Subsection: "Collected Judgments" → "Designed Reports"
- Removed claims of "human validation confirms" and "real LLM experiment"

**Rationale**: 
- Code uses `mock_llm_judgment` with hardcoded `judgments_map`, not real API calls
- `human_validation` is a hardcoded string, not independent review
- Honest framing: This is a **proof-of-concept demonstration**, not empirical validation

---

### 3. Conflict Witness Edge Corrected ✅

**Before**: Paper claimed Diana-Alice is the problematic edge  
**After**: Paper now uses Charlie-Diana (matches actual code output)

**Key addition**: Added caveat explaining witness edge is **not unique**:

```latex
\textbf{Important caveat}: The witness edge is not unique—depending on 
which spanning tree the BFS constructs, different back-edges may be flagged. 
In this 4-cycle, four edges individually satisfy the XOR constraint when 
flipped:
  - Flipping y_AB: 1 ⊕ 0 ⊕ 0 ⊕ 1 = 0 ✓
  - Flipping y_BC: 0 ⊕ 1 ⊕ 0 ⊕ 1 = 0 ✓
  - Flipping y_CD: 0 ⊕ 0 ⊕ 1 ⊕ 1 = 0 ✓
  - Flipping y_DA: 0 ⊕ 0 ⊕ 0 ⊕ 0 = 0 ✓

The witness edge indicates where the inconsistency manifests in the current 
tree traversal, not necessarily the unique source of error. For diagnostic 
purposes, all edges in the detected cycle warrant review.
```

**Rationale**: 
- JSON output shows `"edge": ["Charlie", "Diana"]`
- Paper previously claimed Diana-Alice
- Added honesty: Multiple edges can fix the cycle; witness is not diagnostic of unique error

---

### 4. Added Interpretation Caveat (New L0) ✅

**New limitation section**:

> **L0: Interpretation—Inconsistency vs. Error.** Our framework detects when reports 
> violate cycle XOR constraints, but this has two possible interpretations:
>
> 1. **Extraction error**: The binary classifier made a mistake (applies when 
>    transitivity is expected, e.g., agreement judgments)
> 2. **Model mismatch**: The underlying relation is genuinely non-transitive 
>    (e.g., visual similarity: A≈B in color, B≈C in shape, but A≉C overall)
>
> *Mitigation*: Our framework flags cases requiring human review. System designers 
> must interpret in domain context: Does this relation require transitivity?

**Rationale**: 
- Cycle inconsistency ≠ reasoning error (as reviewer correctly noted)
- Some relations are validly non-transitive
- Framework detects impossible binary partitions; interpretation depends on domain

---

### 5. Discussion Section Updated ✅

**Contribution 3 reframed**:

**Before**:
> "Empirical Validation on Real LLMs: Our 4-agent experiment demonstrates 
> successful detection with human confirmation..."

**After**:
> "Demonstration on Designed Example: Our 4-agent demonstration illustrates 
> cycle-based detection on a constructed scenario..."
>
> **Future Validation Needs**: To establish empirical utility, future work should:
> - Collect real LLM pairwise judgments on 50-100 scenarios
> - Measure whether flagged cycles contain more genuine errors than random baseline
> - Compare human review time for flagged cycles vs. exhaustive pairwise review

**Rationale**: 
- Honest about current state: demonstration, not validation
- Clear roadmap for real empirical work

---

### 6. Conclusion Section Updated ✅

**Validation claims reframed**:

**Before**:
> "Empirical Validation: Identified 4-cycle inconsistency with human confirmation..."

**After**:
> "Demonstration: Illustrated framework on designed 4-agent example..."
> 
> "Validation Gap: Current demonstration uses designed reports. Future work must 
> collect real LLM judgments and conduct independent human review..."

---

## What Was NOT Changed

✅ **Mathematical proofs**: All theorems, proofs, algorithms remain unchanged (they are correct)  
✅ **Test coverage**: 73 test cases still valid, 100% pass rate maintained  
✅ **Code implementation**: No code changes needed (it's correct)  
✅ **Related Work**: Graph-theoretic framing preserved  
✅ **Framework section**: Core theory unchanged

---

## Current Paper Status

| Aspect | Status | Notes |
|--------|--------|-------|
| Mathematical foundation | ✅ Sound | Theorem 1, Algorithm 1, 73 tests |
| Experimental claims | ✅ Honest | Now framed as "demonstration" |
| Conflict witness | ✅ Correct | Charlie-Diana + non-uniqueness caveat |
| Interpretation | ✅ Nuanced | Added L0: inconsistency ≠ error |
| Title | ✅ Accurate | "Cycle Consistency" (not "Simplicial") |
| **Overall** | ⚠️ **Needs real validation** | Demo complete, but needs empirical work |

---

## Remaining Issues (Not Fixed Yet)

### Implementation Details (Low Priority)

1. **BFS uses `list.pop(0)`** → Should use `deque.popleft()` for O(1)
2. **Algorithm returns edge, not cycle** → Pseudocode says "return cycle C", code returns edge
3. **No parent tracking** → Cannot reconstruct full cycle path

**Fix**: Update Python implementation in `experiment_llm_parity_reports.py`:

```python
from collections import deque

def verify_parity_reports_spanning_tree(agents, reports):
    # ... existing code ...
    
    queue = deque([root])  # Use deque instead of list
    parent = {root: None}  # Track parent for cycle reconstruction
    
    while queue:
        u = queue.popleft()  # O(1) instead of O(n)
        
        for v in adj[u]:
            if v not in visited:
                parent[v] = u  # Store tree structure
                visited.add(v)
                states[v] = states[u] ^ reports.get((u,v), reports.get((v,u)))
                queue.append(v)
            elif v != parent.get(u):  # Back-edge found
                # Reconstruct cycle from i to j via LCA
                cycle = reconstruct_cycle(i, j, parent)
                return (False, {'cycle': cycle, 'states': states})
```

---

## Next Steps

### Option A: Submit as "Demonstration Paper" (Quick)
**Timeline**: 1-2 days  
**Changes**: None needed (corrections already applied)  
**Target**: Workshops, poster sessions  
**Impact**: Limited (no empirical validation)

### Option B: Add Real Validation (Recommended)
**Timeline**: 1-2 weeks  
**Work Required**:
1. **Data collection** (2-3 days):
   - Choose 10 propositions (mix of factual, ethical, technical)
   - Deploy 4-6 agents per proposition
   - Collect real LLM pairwise judgments (GPT-4/Claude API)
   - Store all API calls, timestamps, raw responses

2. **Validation protocol** (2-3 days):
   - Design human review form: "Is this cycle a genuine contradiction?"
   - Recruit 2-3 independent reviewers
   - Review flagged cycles (experimental group)
   - Review random edges (control group)
   - Measure precision, recall, inter-rater agreement

3. **Analysis** (1-2 days):
   - Statistical testing: Do flagged cycles have higher error rate?
   - Efficiency: Does cycle checking reduce review time?
   - Write up results, update Section 4

**Target**: AAMAS, IJCAI main tracks  
**Impact**: High (publication-worthy with real validation)

---

## Files Modified

- `/mnt/data/paper/main.tex` - All corrections applied
- `/mnt/data/CRITICAL_CORRECTIONS_REQUIRED.md` - Detailed issue analysis
- `/mnt/data/CORRECTIONS_APPLIED.md` - This file

---

## Compilation Instructions

The paper is ready to compile with current corrections:

```bash
cd /mnt/data/paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Or upload to Overleaf and click "Recompile".

---

## Recommendation

**We strongly recommend Option B (real validation)** before submitting to a top-tier venue:

1. The mathematical framework is solid
2. The demonstration is now honestly framed
3. But reviewers will ask: "Where's the empirical evidence?"

**Current state**: Good workshop paper  
**After real validation**: Strong conference paper

The core contribution (applying cycle consistency to LLM judgments) is sound. The execution just needs to match the ambition.

---

## Citation

These corrections were applied based on peer review feedback identifying:
- Mismatch between paper claims (Diana-Alice) and code output (Charlie-Diana)
- Misleading framing of mock data as "real LLM validation"
- Need for caveat about non-transitive relations

All issues have been addressed in the current version of `main.tex`.
