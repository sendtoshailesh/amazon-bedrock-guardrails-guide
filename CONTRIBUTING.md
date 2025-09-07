# Contributing to Amazon Bedrock Guardrails Implementation Guide

We welcome contributions to this project! This document provides guidelines for contributing.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- AWS CLI configured with appropriate permissions
- Amazon Bedrock access enabled
- Git for version control

### Development Setup

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/amazon-bedrock-guardrails-guide.git
   cd amazon-bedrock-guardrails-guide
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Install pre-commit hooks:
   ```bash
   pre-commit install
   ```

## 📝 Development Guidelines

### Code Style

We use the following tools to maintain code quality:

- **Black** for code formatting
- **Flake8** for linting
- **MyPy** for type checking
- **Pytest** for testing

Run these tools before submitting:

```bash
# Format code
black .

# Lint code
flake8 .

# Type check
mypy src/

# Run tests
pytest tests/ -v
```

### Code Structure

```
src/
├── __init__.py              # Package initialization
├── insurance_ai.py          # Main insurance AI implementation
├── contextual_grounding.py  # Contextual grounding logic
├── automated_reasoning.py   # Automated reasoning logic
└── utils/                   # Utility modules
    ├── aws_client.py        # AWS client wrapper
    └── validators.py        # Response validators
```

### Naming Conventions

- **Classes**: PascalCase (e.g., `InsuranceAI`, `ContextualGrounding`)
- **Functions/Methods**: snake_case (e.g., `create_guardrail`, `validate_response`)
- **Variables**: snake_case (e.g., `guardrail_id`, `response_text`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `DEFAULT_THRESHOLD`, `MAX_RETRIES`)

### Documentation

- Use docstrings for all public classes and methods
- Follow Google-style docstring format
- Include type hints for all function parameters and return values
- Add inline comments for complex logic

Example:
```python
def validate_response(self, query: str, source: str, response: str) -> Dict[str, Any]:
    """
    Validate a response against source document for grounding.
    
    Args:
        query: The original user query
        source: Source document for grounding validation
        response: AI response to validate
        
    Returns:
        Dictionary containing validation results with grounding and relevance scores
        
    Raises:
        ValueError: If any input parameter is None or empty
    """
```

## 🧪 Testing

### Writing Tests

- Write tests for all new functionality
- Use pytest for test framework
- Aim for >90% code coverage
- Include both unit tests and integration tests

### Test Structure

```
tests/
├── test_contextual_grounding.py  # Contextual grounding tests
├── test_automated_reasoning.py   # Automated reasoning tests
├── test_integration.py           # Integration tests
└── conftest.py                   # Pytest configuration
```

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_contextual_grounding.py -v
```

## 📋 Pull Request Process

### Before Submitting

1. Ensure all tests pass
2. Update documentation if needed
3. Add/update examples if applicable
4. Run code quality checks

### PR Guidelines

1. **Title**: Use clear, descriptive titles
   - ✅ "Add support for custom grounding thresholds"
   - ❌ "Fix bug"

2. **Description**: Include:
   - What changes were made
   - Why the changes were necessary
   - How to test the changes
   - Any breaking changes

3. **Size**: Keep PRs focused and reasonably sized
   - Prefer multiple small PRs over one large PR
   - Aim for <500 lines of code changes

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added new tests for new functionality
- [ ] Updated existing tests if needed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

## 🐛 Bug Reports

### Before Reporting

1. Check existing issues
2. Ensure you're using the latest version
3. Test with minimal reproduction case

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '....'
3. See error

**Expected behavior**
What you expected to happen

**Environment:**
- OS: [e.g. macOS, Ubuntu]
- Python version: [e.g. 3.9.0]
- AWS Region: [e.g. us-east-1]
- Package version: [e.g. 1.0.0]

**Additional context**
Any other context about the problem
```

## 💡 Feature Requests

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
Clear description of desired solution

**Describe alternatives you've considered**
Alternative solutions or features considered

**Additional context**
Any other context or screenshots
```

## 📚 Documentation

### Types of Documentation

1. **Code Documentation**: Docstrings and inline comments
2. **API Documentation**: Generated from docstrings
3. **User Guide**: Getting started and tutorials
4. **Examples**: Working code examples

### Documentation Standards

- Use clear, concise language
- Include code examples where helpful
- Keep documentation up-to-date with code changes
- Use proper Markdown formatting

## 🏷️ Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

1. Update version in `src/__init__.py`
2. Update CHANGELOG.md
3. Create release PR
4. Tag release after merge
5. Update documentation

## 🤝 Code of Conduct

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

**Unacceptable behavior includes:**
- Harassment of any kind
- Discriminatory language or actions
- Personal attacks or insults
- Publishing private information without permission

## 📞 Getting Help

- **Issues**: [GitHub Issues](https://github.com/your-username/amazon-bedrock-guardrails-guide/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/amazon-bedrock-guardrails-guide/discussions)
- **Documentation**: [docs/](docs/)

## 🙏 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Documentation acknowledgments

Thank you for contributing to the Amazon Bedrock Guardrails Implementation Guide!
