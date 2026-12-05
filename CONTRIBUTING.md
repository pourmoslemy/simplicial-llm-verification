# Contributing to Simplicial LLM Verification

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/simplicial-llm-verification.git
   cd simplicial-llm-verification
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**
   ```bash
   pip install -e ".[dev]"
   ```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=simplicial_llm --cov-report=html

# Run specific test file
pytest simplicial_llm/tests/test_core.py -v
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and return values
- Write docstrings for all public functions and classes
- Keep functions focused and under 50 lines when possible

## Testing Guidelines

- Write tests for all new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage
- Use descriptive test names: `test_<feature>_<scenario>_<expected_result>`

## Commit Messages

Use clear, descriptive commit messages:
- `feat: Add new consistency checking algorithm`
- `fix: Resolve memory leak in belief complex`
- `docs: Update README with installation instructions`
- `test: Add tests for multi-agent scenarios`

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes with clear commits
3. Add/update tests as needed
4. Update documentation if applicable
5. Ensure all tests pass
6. Submit PR with clear description

## Areas for Contribution

- **New LLM providers**: Add support for more LLM APIs
- **Benchmarks**: Create new test scenarios
- **Performance**: Optimize algorithms further
- **Documentation**: Improve examples and guides
- **Visualization**: Better result visualization tools

## Questions?

Open an issue or discussion on GitHub.
