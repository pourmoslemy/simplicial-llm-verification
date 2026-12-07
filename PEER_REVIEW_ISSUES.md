# Critical Issues Identified by Peer Review

## 1. Inconsistent Claims About Validation (CRITICAL)

**Problem**: Paper simultaneously claims:
- ✅ Line 65: "Real LLM experiment with 4 agents...confirmed by human review"
- ✅ Line 81: "confirming via human review that the detected conflict is genuine"
- ✅ Line 137: "with human validation confirming that detected conflicts correspond to genuine logical errors"
- ✅ Line 498: "with human confirmation that detected conflicts are genuine"

BUT Section 4 correctly says the reports were **designed**, not collected from real LLMs, and Section 5 lists real validation as **future work**.

**Fix Required**: Remove ALL claims of "real LLM experiment" and "human confirmation" from:
- Introduction (lines 65, 81, 137)
- Demonstration section (line 498)

**Correct claim**: "We demonstrate the framework on a 4-agent scenario with designed reports that illustrate cycle-based detection."

---

## 2. BFS Traversal Description is Wrong

**Problem**: For K4 (complete graph), BFS from Alice discovers Bob, Charlie, Diana directly as neighbors. The paper describes Charlie discovered via Bob, which is incorrect.

**Current text** (lines ~307-312):
```
Build spanning tree: Assign Alice x=0, then Bob x=0 (since y_AB=0), 
Charlie x=0 (since y_BC=0), Diana x=0 (since y_CD=0)
```

**Reality**: In K4, all three nodes are distance-1 from Alice. The witness cycle is **A-C-D-A** (triangle), not the 4-cycle A-B-C-D-A.

**Fix Required**: Rewrite BFS description to match actual complete graph traversal.

---

## 3. Missing References in references.bib

**Missing citations**:
- mackay2003information
- west2001introduction
- Plus 4 others referenced in text

**Fix Required**: Add complete BibTeX entries for all cited works.

---

## 4. Wrong Proposition Reference

**Problem**: Line 646 references `prop:complete-graph` but actual label is `prop:triangle-complete`.

**Fix**: Change to `\ref{prop:triangle-complete}`.

---

## 5. LaTeX Structure Error

**Problem**: Line 487-488 may have unmatched enumerate environment.

**Status**: Need to verify around lines 480-500.

---

## 6. Abstract Overclaims

**Problem**: Abstract claims "supports multiple LLM providers" and "scales to 20+ agents" without documented evidence.

**Fix**: Either:
- Remove these claims, OR
- Reframe as "designed to support" (theoretical) rather than validated

---

## 7. Scope Interpretation Issue

**Problem**: Introduction says "inconsistent reports indicate extraction errors **regardless of downstream application**" (line ~56).

**Reality**: Some relations are genuinely non-transitive (e.g., visual similarity). Inconsistency ≠ always error.

**Fix**: Already addressed in L0, but introduction still has overclaim. Need consistency.

---

## 8. Missing Connection to Structural Balance Theory

**Recommendation**: Add citation and comparison to structural balance in signed graphs (Harary, Cartwright-Harary). With y=1 as negative edge, the cycle XOR condition is exactly balance theory's "even negative edges per cycle."

**Benefit**: Positions work honestly relative to classical graph theory, emphasizing that contribution is **application to LLM judgments**, not the mathematical theorem.

---

## Priority Ranking

**CRITICAL (Blocks submission)**:
1. Remove false validation claims from intro/conclusion
2. Fix BFS example to match K4 reality
3. Add missing references

**HIGH (Quality issues)**:
4. Fix proposition reference
5. Verify LaTeX structure
6. Tone down abstract claims

**MEDIUM (Strengthens positioning)**:
7. Add structural balance comparison
8. Make scope claims consistent across sections

---

## Recommended Actions

### Option A: Quick Workshop Version (2-3 hours)
- Fix critical issues 1-3
- Submit to workshop with honest framing as "demonstration"
- Target: NeurIPS workshop, AAMAS extended abstract

### Option B: Full Journal Version (1-2 weeks)
- Fix all 8 issues above
- Conduct real validation experiment:
  - 10 propositions × 4-6 agents = 40-60 scenarios
  - Real LLM API calls (GPT-4/Claude)
  - Independent human review (2-3 reviewers)
  - Statistical analysis of detection precision/recall
- Target: JAIR, AIJ, JAAMAS

**Current status**: Paper has solid math but dishonest experimental claims. Without real validation, it's a workshop paper with inflated framing.
