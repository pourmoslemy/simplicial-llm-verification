# Contributing to Cycle Consistency Verification

Thank you for considering contributing! This guide outlines how to participate in the project.

## Code of Conduct

- Be respectful and inclusive
- Focus on ideas, not individuals
- Provide constructive feedback
- Help others learn and grow

## Getting Started

### 1. Set Up Development Environment

```bash
# Clone the repository
git clone https://github.com/AI-Research/simplicial-llm-verification.git
cd simplicial-llm-verification

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### 2. Understand the Architecture

- **simplicial_llm/core/**: Graph algorithms and core logic
- **simplicial_llm/agents/**: Multi-agent coordination
- **simplicial_llm/integration/**: LLM client adapters
- **simplicial_llm/experiments/**: Empirical validation
- **paper/**: LaTeX source for research paper
- **tests/**: Comprehensive test suite

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

## Contributing Workflow

### For Bug Fixes

1. **Create an issue** describing the bug
2. **Fork the repository**
3. **Create a branch**: `git checkout -b fix/issue-description`
4. **Write tests** that reproduce the bug
5. **Fix the bug** and verify tests pass
6. **Submit a PR** with description linking to the issue

### For New Features

1. **Open a discussion issue** proposing the feature
2. **Get feedback** from maintainers
3. **Fork and create branch**: `git checkout -b feature/feature-name`
4. **Write tests first** (TDD approach)
5. **Implement the feature**
6. **Submit a PR** with examples and documentation

### For Documentation

1. **Identify gaps** or improvements
2. **Create a branch**: `git checkout -b docs/improvement-description`
3. **Make changes** and verify rendering
4. **Submit a PR**

## Code Standards

### Style Guide

- **Python**: Follow PEP 8 (enforced by `black`)
- **Line length**: Max 100 characters
- **Type hints**: Required for all public functions
- **Docstrings**: Google-style for all functions and classes

### Code Quality

```bash
# Format code
black simplicial_llm/

# Check linting
flake8 simplicial_llm/ --max-line-length=100

# Type checking
mypy simplicial_llm/ --ignore-missing-imports

# Run tests
pytest tests/ -v

# Check coverage
pytest --cov=simplicial_llm --cov-report=html
```

### Example: Well-Formatted Function

```python
def verify_cycle_consistency(
    graph: Dict[int, List[int]],
    report_generator: Callable[[int], str],
    timeout_seconds: int = 30,
) -> CycleConsistencyReport:
    """Verify cycle consistency in a multi-agent reasoning graph.
    
    Args:
        graph: Adjacency list representation of the reasoning graph.
        report_generator: Function that generates reports for agents.
        timeout_seconds: Maximum time for verification (default: 30).
        
    Returns:
        CycleConsistencyReport containing verification results.
        
    Raises:
        ValueError: If graph is empty or malformed.
        TimeoutError: If verification exceeds timeout.
        
    Example:
        >>> graph = {0: [1, 2], 1: [2], 2: []}
        >>> result = verify_cycle_consistency(graph, report_gen)
        >>> print(result.is_consistent)
        True
    """
    # Implementation...
```

## Testing Requirements

### Writing Tests

1. **Location**: `simplicial_llm/tests/test_*.py`
2. **Coverage**: Aim for >95% coverage on new code
3. **Framework**: pytest with fixtures
4. **Structure**: Arrange-Act-Assert pattern

### Example Test

```python
import pytest
from simplicial_llm.core import verify_cycle_consistency

class TestCycleConsistency:
    """Tests for cycle consistency verification."""
    
    def test_simple_triangle_consistent(self):
        """Test that a consistent triangle passes verification."""
        graph = {0: [1], 1: [2], 2: [0]}
        reports = {i: f"Agent {i} report" for i in range(3)}
        
        result = verify_cycle_consistency(graph, reports)
        
        assert result.is_consistent is True
        assert len(result.violations) == 0
    
    def test_disconnected_graph(self):
        """Test that disconnected graphs are handled correctly."""
        graph = {0: [], 1: []}
        reports = {0: "Report 0", 1: "Report 1"}
        
        result = verify_cycle_consistency(graph, reports)
        
        assert result.is_consistent is True
    
    def test_timeout_handling(self):
        """Test that timeout is respected."""
        large_graph = {i: list(range(i)) for i in range(1000)}
        reports = {i: f"Report {i}" for i in range(1000)}
        
        with pytest.raises(TimeoutError):
            verify_cycle_consistency(large_graph, reports, timeout_seconds=0.1)
```

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_core.py -v

# Run specific test class
pytest tests/test_core.py::TestCycleConsistency -v

# Run with coverage
pytest tests/ --cov=simplicial_llm --cov-report=html

# Watch mode (requires pytest-watch)
ptw tests/
```

## Documentation Standards

### Python Docstrings

All public functions and classes must have docstrings:

```python
def function_name(arg1: str, arg2: int) -> bool:
    """Brief one-line description.
    
    Longer description explaining the function's purpose,
    algorithm, and any important notes.
    
    Args:
        arg1: Description of arg1.
        arg2: Description of arg2.
        
    Returns:
        Description of return value.
        
    Raises:
        ValueError: When arg1 is empty.
        TypeError: When arg2 is negative.
        
    Example:
        >>> result = function_name("example", 42)
        >>> print(result)
        True
    """
```

### README Sections

- **Overview**: What the project does
- **Features**: Key capabilities
- **Installation**: How to install
- **Quick Start**: Basic usage example
- **API Reference**: Link to docs
- **Development**: Contributing guide link
- **Testing**: How to run tests
- **Citation**: BibTeX reference
- **License**: License type

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (formatting, missing semicolons)
- `refactor`: Code refactor without behavior change
- `perf`: Performance improvement
- `test`: Adding or updating tests
- `chore`: Build, dependencies, CI/CD

### Example Commits

```
feat(core): add cycle detection algorithm

Implement O(E) spanning tree verification algorithm
as described in theorem 2.1. Includes comprehensive
test coverage and performance benchmarks.

Closes #123
```

```
fix(integration): handle Liara API rate limits

Add exponential backoff retry logic for API calls
when rate limit (429) is encountered.

Fixes #456
```

## Pull Request Process

1. **Update tests** - Add or update tests for new code
2. **Update documentation** - Ensure docs reflect changes
3. **Create PR** - Use the PR template provided
4. **Respond to reviews** - Address feedback promptly
5. **Squash commits** - Combine related commits before merging

### PR Template

```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix (non-breaking)
- [ ] New feature (non-breaking)
- [ ] Breaking change
- [ ] Documentation update

## Related Issues
Closes #(issue number)

## Testing
Describe testing performed:
- [ ] Unit tests added/updated
- [ ] Integration tests performed
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guide
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests pass locally
- [ ] Coverage maintained (>95%)
```

## Review Process

### What We Look For

✅ **Good PRs have**:
- Clear description and purpose
- Tests for all new code
- Updated documentation
- Follows code style
- Reasonable scope (not too large)
- Good commit messages

❌ **We may request changes if**:
- Coverage drops below 95%
- Code doesn't follow style guide
- Tests are missing
- Documentation is incomplete
- Commits are poorly formatted
- Change is too large (split into smaller PRs)

## Areas We Need Help With

### High Priority

- [ ] Additional validation scenarios (open `experiments/real_validation/scenarios.json`)
- [ ] Performance optimizations for large graphs (>10K nodes)
- [ ] Additional LLM model support
- [ ] Visualization tools

### Medium Priority

- [ ] Web dashboard for results
- [ ] Comparative benchmarks with other frameworks
- [ ] Additional language support in comments/docs
- [ ] CI/CD pipeline improvements

### Low Priority

- [ ] Logo/branding
- [ ] Social media content
- [ ] Example use cases/tutorials

## Release Process

Maintainers follow this process for releases:

1. Update version in `setup.py` and `__init__.py`
2. Update `CHANGELOG.md`
3. Create release tag: `git tag -a vX.Y.Z`
4. Push tag: `git push origin vX.Y.Z`
5. Create GitHub release with notes
6. Upload to PyPI (if applicable)

## Questions or Need Help?

- **Issues**: Use GitHub issues for bugs and feature requests
- **Discussions**: Use GitHub discussions for general questions
- **Email**: Contact maintainers directly for private concerns
- **Discord**: Join our community server (link in README)

## Resources

- [Architecture Guide](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)
- [Testing Guide](docs/TESTING.md)
- [Research Paper](paper/main.pdf)
- [Issue Templates](.github/ISSUE_TEMPLATE/)

---

Thank you for contributing to making this project better! 🚀
