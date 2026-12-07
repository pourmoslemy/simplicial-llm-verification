# Week 4 Plan: Real LLM Experiments
**Timeline**: Days 22-28  
**Status**: 🔄 READY TO START  
**Prerequisites**: ✅ All Week 3 deliverables complete

---

## 🎯 Objectives

### Primary Goal
Validate synthetic benchmark results with **real LLM API calls** to demonstrate practical applicability.

### Success Criteria
1. ✅ Execute 3+ real-world tasks with OpenAI/Anthropic agents
2. ✅ Collect 50-100 agent runs per task (statistical significance)
3. ✅ Measure detection rate, precision, recall on real outputs
4. ✅ Compare with synthetic benchmarks
5. ✅ Document token costs and latency
6. ✅ Identify failure modes and edge cases

---

## 📋 Tasks Breakdown

### Day 22-23: Experiment Infrastructure
**Deliverables**:
- [ ] `real_llm_runner.py`: Orchestration script for real API experiments
- [ ] Cost tracking: Token usage per experiment
- [ ] Latency profiling: API call timing
- [ ] Error handling: Retry logic, rate limiting
- [ ] Result logging: Structured JSON output

**Components**:
```python
class RealLLMExperiment:
    def __init__(self, task_name, provider, model, n_runs=50):
        ...
    
    async def run_experiment(self):
        """Run n_runs of the task"""
        ...
    
    def compute_metrics(self):
        """Calculate precision, recall, F1"""
        ...
    
    def export_results(self):
        """Save to JSON with metadata"""
        ...
```

---

### Day 24: Task 1 - MultiHopQA
**Description**: Multi-agent question answering where agents must reason over multiple facts.

**Setup**:
- **Dataset**: HotpotQA subset (10-20 questions)
- **Agents**: 3-5 agents per question
- **Task**: Each agent proposes intermediate beliefs; orchestrator checks consistency

**Example**:
```
Question: "Who is older, Barack Obama or Donald Trump?"

Agent 1 belief: "Barack Obama was born in 1961" = True
Agent 2 belief: "Donald Trump was born in 1946" = True
Agent 3 belief: "Barack Obama is older" = True  ← INCONSISTENT!

Expected: Simplicial detects 3-way inconsistency
```

**Metrics**:
- Detection rate (how many inconsistencies caught)
- False positive rate
- Token usage (cost estimation)
- Latency per question

---

### Day 25: Task 2 - Code Generation
**Description**: Multiple agents suggest code snippets; check for logical inconsistencies in requirements.

**Setup**:
- **Task**: "Implement a function to validate email addresses"
- **Agents**: 3-4 agents propose requirements
- **Inconsistencies**: Conflicting constraints

**Example**:
```
Agent 1: "Must allow '+' in email local part" = True
Agent 2: "Must reject special characters except '@' and '.'" = True
Agent 3: "'+' is a special character" = True  ← INCONSISTENT!
```

**Test Cases**:
1. Email validation
2. Data structure design (list vs set requirements)
3. API endpoint specification (REST conventions)

**Metrics**:
- Inconsistencies detected in requirements
- Impact on generated code quality
- Developer time saved (estimated)

---

### Day 26: Task 3 - Planning Task
**Description**: Agents propose actions for multi-step plan; verify order/precedence consistency.

**Setup**:
- **Domain**: Trip planning, project scheduling
- **Agents**: 4-6 agents (each responsible for one aspect)
- **Inconsistencies**: Circular dependencies, violated precedence

**Example**:
```
Agent 1: "Must book hotel before booking flight" = True
Agent 2: "Must book flight before booking hotel" = True
Agent 3: "Hotel booking depends on flight arrival time" = True
Agent 4: "Flight booking depends on hotel location" = True
← CIRCULAR DEPENDENCY (4-way inconsistency)
```

**Test Cases**:
1. Travel planning (5-7 steps)
2. Software project milestones (8-10 tasks)
3. Event organization (6-8 activities)

**Metrics**:
- Circular dependencies detected
- Precedence violations caught
- Plan quality improvement

---

### Day 27: Comparative Analysis
**Tasks**:
- [ ] Aggregate results from all 3 tasks
- [ ] Compare with Week 3 synthetic benchmarks
- [ ] Statistical significance tests (t-test, Mann-Whitney U)
- [ ] Identify patterns in real vs synthetic performance

**Analysis Questions**:
1. Does simplicial maintain advantage on real LLM outputs?
2. What is the precision/recall tradeoff in practice?
3. Are there task-specific patterns (QA vs Code vs Planning)?
4. What is the cost (tokens, latency) vs benefit (detection rate)?

**Deliverable**: `real_vs_synthetic_comparison.md`

---

### Day 28: Documentation & Refinement
**Tasks**:
- [ ] Document failure modes and edge cases
- [ ] Create visualization comparing real vs synthetic
- [ ] Write experiment methodology section (for paper)
- [ ] Prepare dataset for reproduction (if possible)
- [ ] Update README with real experiment results

---

## 📊 Expected Metrics

### Cost Estimation

**Assumptions**:
- 3 tasks × 50 runs = 150 total experiments
- Average 4 agents per experiment
- Average 200 tokens per agent response
- Total: 150 × 4 × 200 = 120,000 tokens

**Pricing** (as of 2024):
- GPT-4: $0.03/1K input tokens, $0.06/1K output tokens
  - Cost: ~$3-5 for 50 runs
- Claude-3.5-Sonnet: $0.003/1K input, $0.015/1K output
  - Cost: ~$1-2 for 50 runs

**Total Budget**: ~$15-25 for all experiments

### Latency Estimation
- API call: ~1-2 seconds per agent
- 4 agents: ~5-8 seconds per experiment
- 150 experiments: ~12-20 minutes total runtime

---

## 🧪 Experiment Design

### Variables
- **Independent**: Task type, model (GPT-4 vs Claude), n_agents
- **Dependent**: Detection rate, precision, recall, F1, tokens, latency

### Controls
- Same prompts across models (fair comparison)
- Fixed random seed (reproducibility)
- Identical inconsistency patterns (consistent evaluation)

### Validation
- Manual review of 10-20% of detections (ground truth)
- Inter-rater agreement (if multiple reviewers)
- Confusion matrix for detailed error analysis

---

## 📝 Deliverables Checklist

### Code
- [ ] `simplicial_llm/experiments/real_llm_runner.py`
- [ ] `simplicial_llm/experiments/tasks/multihop_qa.py`
- [ ] `simplicial_llm/experiments/tasks/code_generation.py`
- [ ] `simplicial_llm/experiments/tasks/planning.py`
- [ ] `run_real_experiments.py` (CLI runner)

### Data
- [ ] `results/real_experiments/multihop_qa_results.json`
- [ ] `results/real_experiments/code_gen_results.json`
- [ ] `results/real_experiments/planning_results.json`
- [ ] `results/real_experiments/summary_statistics.json`

### Documentation
- [ ] `WEEK4_PROGRESS.md` (daily updates)
- [ ] `real_vs_synthetic_comparison.md`
- [ ] Updated `README.md` with real experiment results
- [ ] Experiment methodology (for paper Section 4)

### Visualizations
- [ ] Real vs synthetic detection rate (bar chart)
- [ ] Task-specific performance (grouped bar chart)
- [ ] Cost vs benefit analysis (scatter plot)
- [ ] Latency distribution (box plot)

---

## 🚨 Risk Mitigation

### Risk 1: API Rate Limits
- **Mitigation**: Implement exponential backoff (already done in Week 2)
- **Fallback**: Reduce n_runs from 50 to 30 if necessary

### Risk 2: Unexpected API Costs
- **Mitigation**: Track token usage in real-time; set budget alerts
- **Fallback**: Use GPT-3.5-turbo instead of GPT-4 (10x cheaper)

### Risk 3: Low Detection Rate on Real Data
- **Mitigation**: Manual review to verify false negatives
- **Fallback**: Adjust semantic similarity threshold or improve belief parsing

### Risk 4: High False Positive Rate
- **Mitigation**: Implement confidence thresholding
- **Fallback**: Document as limitation; discuss in paper

---

## 📐 Success Metrics

| Metric | Target | Stretch Goal |
|--------|--------|--------------|
| Experiments completed | 150 (3 tasks × 50 runs) | 300 (60 runs per task) |
| Detection rate | >70% of synthetic performance | ≥90% |
| Precision | >0.30 (better than Week 3) | >0.50 |
| Recall | >0.90 (maintain high sensitivity) | >0.95 |
| Cost | <$30 | <$20 |
| Runtime | <30 minutes | <20 minutes |

---

## 🎯 Week 4 End State

**At completion, we will have**:
1. ✅ Validated simplicial approach on real LLM outputs
2. ✅ Quantified practical benefits (detection vs cost)
3. ✅ Identified limitations and failure modes
4. ✅ 150-300 real experiment data points
5. ✅ Comparative analysis (real vs synthetic)
6. ✅ Ready-to-write paper Section 4 (Experiments)

**Key Question Answered**: 
> "Does simplicial consistency checking provide practical value with real LLMs, or is it only a synthetic benchmark phenomenon?"

**Hypothesis**: 
Simplicial will maintain **50-80%** of its synthetic advantage on real data, with higher false positive rate but still valuable for early inconsistency detection.

---

## 📅 Daily Schedule

### Day 22 (Mon): Infrastructure
- Morning: `real_llm_runner.py` implementation
- Afternoon: Cost tracking and logging setup
- Evening: Test with 5 sample runs

### Day 23 (Tue): Task Setup
- Morning: MultiHopQA dataset preparation
- Afternoon: Code generation task design
- Evening: Planning task scaffolding

### Day 24 (Wed): MultiHopQA Experiments
- Morning: Run 50 experiments with GPT-4
- Afternoon: Analyze results, compute metrics
- Evening: Visualizations and documentation

### Day 25 (Thu): Code Generation Experiments
- Morning: Run 50 experiments with Claude
- Afternoon: Results analysis
- Evening: Cross-task comparison

### Day 26 (Fri): Planning Experiments
- Morning: Run 50 experiments (mixed models)
- Afternoon: Results aggregation
- Evening: Statistical significance testing

### Day 27 (Sat): Analysis & Comparison
- Morning: Real vs synthetic comparison
- Afternoon: Paper methodology section draft
- Evening: Figure refinement

### Day 28 (Sun): Documentation & Wrap-up
- Morning: Update all documentation
- Afternoon: Code cleanup and comments
- Evening: Week 5 planning

---

## 🔗 Dependencies

**Requires from Week 3**:
- ✅ `OptimizedSimplicialComplex` (performance)
- ✅ `OpenAIAgent`, `AnthropicAgent` (LLM integration)
- ✅ `BenchmarkResult` dataclass (metrics tracking)
- ✅ Visualization pipeline (consistency)

**New Dependencies**:
- HotpotQA dataset (or similar QA benchmark)
- Code generation prompts (create in-house)
- Planning task scenarios (create in-house)

---

**Status**: 📋 **READY TO START**  
**Estimated Completion**: Day 28 (on schedule)  
**Risk Level**: 🟡 MEDIUM (API costs, real data variability)  
**Confidence**: 🟢 HIGH (infrastructure complete, clear path forward)

---

**Next Action**: Implement `real_llm_runner.py` infrastructure (Day 22)
