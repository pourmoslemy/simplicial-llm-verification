# Critical Reframing Plan: Independent Report Model

## Problem Identified by Reviewer
With Definition 3 encoding b(σ) as the parity COUNT of agent beliefs, the coboundary ALWAYS equals zero:
```
δb(ABC) = b(AB) ⊕ b(AC) ⊕ b(BC) 
        = (xA⊕xB) ⊕ (xA⊕xC) ⊕ (xB⊕xC) 
        = 0  [algebraic identity]
```

**This makes the entire framework vacuous.** No higher-order inconsistencies can exist under this definition.

## Solution: Independent Report Model

### New Mathematical Framework

**Definition 3' (Independent Parity Reports):**
Given agents {a₁, ..., aₙ}, a parity report system consists of:
- Hidden agent states: xᵢ ∈ {0,1} (unknown/unobservable)
- Edge reports: yᵢⱼ ∈ {0,1} representing claimed parity between agents i,j

A report system is **consistent** if there exists an assignment {xᵢ} such that:
```
yᵢⱼ = xᵢ ⊕ xⱼ  for all edges (i,j)
```

**Theorem 1' (Triangle Consistency Criterion):**
> On a complete graph, reports {yᵢⱼ} are consistent iff for every triangle ijk:
> ```
> yᵢⱼ ⊕ yⱼₖ ⊕ yₖᵢ = 0
> ```

**Proof sketch:**
- (⇐) Choose reference agent r, set xᵣ=0, xᵢ=yᵣᵢ. Triangle condition rij gives yᵢⱼ=xᵢ⊕xⱼ.
- (⇒) If yᵢⱼ=xᵢ⊕xⱼ, then yᵢⱼ⊕yⱼₖ⊕yₖᵢ = (xᵢ⊕xⱼ)⊕(xⱼ⊕xₖ)⊕(xₖ⊕xᵢ) = 0.

### Key Advantages

1. **Meaningful violations**: Reports can genuinely conflict (e.g., y₁₂=1, y₂₃=1, y₁₃=1 is inconsistent)
2. **LLM application**: Extract reports from dialogue rather than direct beliefs
3. **Privacy-preserving**: Verify consistency without knowing true agent states
4. **Tractable**: Only O(n³) triangle checks on complete graph

## Required Changes to Paper

### Section 2: Framework (Major Rewrite)

**2.1 Motivation Example:**
```
Three agents discuss a proposal. Each pair reports agreement/disagreement:
- Agents 1,2: "We disagree" (y₁₂=1)
- Agents 2,3: "We disagree" (y₂₃=1)  
- Agents 1,3: "We disagree" (y₁₃=1)

Pairwise, all reports are valid. But globally inconsistent:
If agent 1 votes x₁, then agent 2 must vote x₁⊕1 (from y₁₂=1).
Then agent 3 must vote x₁⊕1⊕1 = x₁ (from y₂₃=1).
But y₁₃=1 requires agent 3 to vote x₁⊕1 (contradiction).

Triangle check: y₁₂⊕y₂₃⊕y₁₃ = 1⊕1⊕1 = 1 ≠ 0 (detected!)
```

**2.2 Definition 3' (as above)**

**2.3 Coboundary stays same but INTERPRETATION changes:**
- Now measures consistency of REPORTS on faces
- Not counting agent beliefs, but verifying report coherence

**2.4 XOR Example - Complete Rewrite:**
Show reports that violate triangle condition, demonstrate detection.

**2.5 Scope Clarification:**
- What we verify: Consistency of parity reports in multi-agent dialogues
- What we DON'T verify: Individual agent truthfulness, general logic
- Application: Detect when agents' claimed agreements form impossible pattern

### Section 3: Experiments (Medium Rewrite)

**3.1 Synthetic Benchmarks:**
- Generate random reports yᵢⱼ with planted inconsistent triangles
- Verify detection at 100% recall
- Keep existing structure, just change interpretation

**3.2 Real LLM Experiments - Critical Change:**

**Task 1: Multi-Hop QA with Pairwise Consistency Reports**
```
Protocol:
1. Each agent answers question independently
2. For each pair (i,j), prompt: "Do Agent i and Agent j agree on the answer?"
3. Extract binary agreement report yᵢⱼ from LLM output
4. Check triangle conditions
5. Ground truth: Expert labels inconsistent report patterns
```

**Example extraction:**
```
Agent 1: "Paris is the capital of France"
Agent 2: "The capital of France is Paris"
Agent 3: "Lyon is the capital of France"

Pairwise prompts:
- "Do Agent 1 and 2 agree?" → LLM says "Yes" → y₁₂=0 (same=0, diff=1)
- "Do Agent 1 and 3 agree?" → LLM says "No" → y₁₃=1
- "Do Agent 2 and 3 agree?" → LLM says "No" → y₂₃=1

Triangle check: 0⊕1⊕1=0 ✓ (consistent, as expected)
```

**Task 2 & 3:** Similar protocol with agreement extraction.

**Ground Truth Annotation:**
- Expert manually identifies report inconsistencies
- Compare with algorithm output
- Measure precision/recall on REPORT consistency, not answer correctness

### Section 4: Discussion

**L0 Limitation - Rewrite:**
"Our framework verifies that parity reports form a consistent pattern, but does NOT:
- Verify individual agent truthfulness (agents may lie about agreements)
- Solve the original problem (consistent reports ≠ correct answer)
- Handle semantic agreement (agents may agree in meaning but differ in wording)

This positions our work as a structural debugging tool for multi-agent dialogues."

### Section 5: Conclusion

Emphasize:
- First framework for detecting impossible agreement patterns in LLM dialogues
- Complements fact-checking (we verify report structure, not content truth)
- Enables privacy-preserving consistency checks

## Implementation Impact

**Code changes needed:**
1. Update belief extraction to generate pairwise reports
2. Modify examples to show report inconsistencies
3. Add new test cases for report model
4. Update documentation

**Tests still valid?**
- Yes! 61 tests can be reinterpreted as report consistency tests
- Just need to document what values represent

## Timeline

- **Day 1 (4-6 hours):** Rewrite Section 2 (definitions, theorem, proof)
- **Day 2 (4-6 hours):** Rewrite Section 3 (experiment protocols, examples)
- **Day 3 (2-3 hours):** Update Abstract, Introduction, Discussion, Conclusion
- **Total:** ~12-15 hours of focused work

## Decision Point

Should we proceed with this reframing? This is the THIRD major revision. Alternative is to:
- Acknowledge framework is fundamentally flawed
- Archive work as learning experience  
- Start fresh problem search

**My recommendation:** Proceed with report model. It's mathematically sound, practically useful, and salvages 90% of existing work. But this MUST be the final reframing.
