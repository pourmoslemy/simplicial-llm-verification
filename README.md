# Simplicial LLM Verification

**A simplicial topology framework for detecting higher-order inconsistencies in multi-agent LLM systems**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

This repository contains the implementation of **Simplicial Belief Complexes** for consistency verification in multi-agent Large Language Model (LLM) systems. Our approach detects **higher-order inconsistencies** (k-way conflicts involving 3+ beliefs) that traditional pairwise checking methods miss.

### Key Features

- 🔍 **Higher-Order Consistency Detection**: Identifies k-way inconsistencies beyond pairwise conflicts
- ⚡ **Performance Optimized**: 13,576x speedup via lazy evaluation and caching (scales to 20+ agents)
- 🤖 **Multi-Provider LLM Support**: OpenAI, Anthropic, Liara AI (Persian-friendly)
- 📊 **Comprehensive Benchmarks**: 61 synthetic tests + real LLM experiments
- 🧪 **Production-Ready**: Full test coverage, async operations, cost tracking

### Core Contribution

**Problem**: Multi-agent LLM systems can produce beliefs that are pairwise consistent but collectively inconsistent.

**Example**:
- Agent A: "The meeting is on Monday" ✓
- Agent B: "The meeting is in January" ✓  
- Agent C: "The meeting is on January 30, 2024" ✗ (Monday, but Jan 30, 2024 is Tuesday)

Pairwise checking would miss this 3-way inconsistency. Our simplicial structure detects it by verifying **compound beliefs** (A ∧ B ∧ C).

## Installation

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/simplicial-llm-verification.git
cd simplicial-llm-verification

# Install dependencies
pip install -r requirements.txt

# Install package (development mode)
pip install -e .
```

### Requirements

- Python 3.8+
- Core: `numpy`, `scipy`, `networkx`
- LLM: `openai`, `anthropic`, `httpx`
- Testing: `pytest`, `pytest-asyncio`

## Quick Start

### 1. Run Demo (No API Keys Required)

```bash
# Simple 6-part demo showing all features
python scripts/demo_week4_simple.py

# Week 4 infrastructure demo
python scripts/run_week4_experiments.py --demo
```

### 2. Run Synthetic Benchmarks

```bash
# Run all 61 benchmark tests
python scripts/run_benchmarks.py

# Visualize results
python scripts/visualize_benchmarks.py
```

### 3. Run Real LLM Experiments

```bash
# Set API key (OpenAI, Anthropic, or Liara)
export OPENAI_API_KEY="your-key-here"
# or
export ANTHROPIC_API_KEY="your-key-here"
# or
export LIARA_API_KEY="your-key-here"

# Run MultiHopQA experiments (50 runs)
python scripts/run_week4_experiments.py \
  --task multihop_qa \
  --runs 50 \
  --model gpt-4 \
  --api-key $OPENAI_API_KEY

# Run all tasks (150 runs total)
python scripts/run_week4_experiments.py \
  --task all \
  --runs 50 \
  --model gpt-4 \
  --api-key $OPENAI_API_KEY
```

## Usage Examples

### Basic Usage

```python
from simplicial_llm.core import Belief, Proposition, SimplicialBeliefComplex

# Create belief complex
complex = SimplicialBeliefComplex()

# Add beliefs from agents
belief1 = Belief(
    agent_id=0,
    proposition=Proposition("A"),
    value=True,
    confidence=0.9,
    source="agent_0"
)
result1 = complex.add_belief(belief1)

belief2 = Belief(
    agent_id=1,
    proposition=Proposition("B"),
    value=True,
    confidence=0.85,
    source="agent_1"
)
result2 = complex.add_belief(belief2)

# Check compound belief
belief3 = Belief(
    agent_id=2,
    proposition=Proposition("A AND B"),
    value=False,  # Inconsistent!
    confidence=0.8,
    source="agent_2"
)
result3 = complex.add_belief(belief3)

if not result3.accepted:
    print(f"Inconsistency detected: {result3.reason}")
    # Output: "AND violation: A AND B = False, but parts = [True, True]"
```

### LLM Integration

```python
from simplicial_llm.integration.llm_clients import OpenAIAgent, AgentConfig, APIConfig

# Configure agent
api_config = APIConfig(api_key="your-key", model="gpt-4")
agent_config = AgentConfig(agent_id=0, role="fact_checker", api_config=api_config)

# Create agent
agent = OpenAIAgent(config=agent_config)

# Query with consistency checking
prompt = "What is 2+2?"
response = await agent.query(prompt)

# Agent automatically updates its belief complex
print(f"Response: {response}")
print(f"Beliefs: {agent.belief_complex.get_all_beliefs()}")
```

## Project Structure

```
simplicial-llm-verification/
├── simplicial_llm/           # Main package
│   ├── core/                 # Core belief & complex classes
│   ├── agents/               # Agent implementations
│   ├── integration/          # LLM client wrappers
│   ├── experiments/          # Benchmark & experiment framework
│   └── tests/                # Test suite (61 tests)
├── scripts/                  # Executable scripts
│   ├── run_benchmarks.py     # Synthetic benchmarks
│   ├── run_week4_experiments.py  # Real LLM experiments
│   ├── demo_week4_simple.py  # Quick demo
│   └── visualize_benchmarks.py   # Result visualization
├── docs/                     # Documentation
├── examples/                 # Usage examples
└── results/                  # Experiment results
```

## Benchmarks

### Synthetic Tests (Week 3)

**61 tests, 100% pass rate**

| Metric | Value |
|--------|-------|
| Recall | 1.0 (perfect detection) |
| Precision | 0.25 (conservative) |
| Scalability | n=20+ agents |
| Performance | 13,576x speedup vs naive |

### Real LLM Experiments (Week 4)

**3 task domains, 50 runs each:**

1. **MultiHopQA**: Multi-step reasoning with compound facts
2. **Code Generation**: Requirement consistency verification
3. **Planning**: Temporal dependency validation

Results: See `results/week4/` after running experiments.

## Performance

**Optimization Results (Week 2):**

- **Before**: 162.57ms for n=10 agents
- **After**: 0.012ms for n=10 agents
- **Speedup**: 13,576x
- **Technique**: Lazy evaluation + caching

**Scalability:**

| Agents | Time (ms) | Memory (MB) |
|--------|-----------|-------------|
| 5      | 0.006     | ~1          |
| 10     | 0.012     | ~2          |
| 20     | 0.045     | ~8          |
| 50     | 0.280     | ~50         |

## Testing

```bash
# Run all tests
pytest simplicial_llm/tests/ -v

# Run specific test suite
pytest simplicial_llm/tests/test_core.py -v

# Run with coverage
pytest --cov=simplicial_llm --cov-report=html
```

**Test Coverage**: 61 tests across 5 modules

## Documentation

- [Week 1 Progress](docs/WEEK1_PROGRESS.md) - Core architecture
- [Week 2 Progress](docs/WEEK2_PROGRESS.md) - Performance optimization
- [Week 3 Summary](docs/WEEK3_SUMMARY.md) - Synthetic benchmarks
- [Week 4 Status](docs/WEEK4_DAY23_FINAL.md) - Real LLM experiments
- [Project Status](docs/PROJECT_STATUS.md) - Overall timeline

## Research Paper

This implementation supports our paper:

**"Simplicial Consistency Verification for Multi-Agent LLM Systems"**

*Target venues: AAAI 2025, IJCAI 2025, AAMAS 2025*

### Citation

```bibtex
@software{simplicial_llm_2024,
  title={Simplicial LLM Verification: Higher-Order Consistency Detection in Multi-Agent Systems},
  author={[Your Name]},
  year={2024},
  url={https://github.com/yourusername/simplicial-llm-verification},
  note={Implementation for AAAI 2025 submission}
}
```

## API Keys & Configuration

The system supports multiple LLM providers:

### OpenAI
```bash
export OPENAI_API_KEY="sk-..."
```

### Anthropic
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Liara AI (Persian-friendly, rial-based pricing)
```bash
export LIARA_API_KEY="..."
```

Configuration is automatic via environment variables.

## Cost Tracking

Built-in cost tracking for all LLM calls:

```python
from simplicial_llm.integration.llm_clients import CostTracker

tracker = CostTracker()
# ... run experiments ...
print(tracker.get_summary())
# Output: {'total_calls': 150, 'total_tokens': 45000, 'total_cost': 2.35}
```

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Add tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Simplicial topology foundations: Topological Data Analysis (TDA) literature
- Multi-agent consistency: Epistemic logic and distributed systems theory
- LLM providers: OpenAI, Anthropic, Liara AI

## Contact

- **Author**: [Your Name]
- **Email**: [your.email@domain.com]
- **Paper**: [arXiv link when available]
- **Issues**: [GitHub Issues](https://github.com/yourusername/simplicial-llm-verification/issues)

---

**Status**: Week 4 complete (Day 23/28) | Infrastructure ready for paper submission

**Last Updated**: December 2024
