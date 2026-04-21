# Contributing to bakcheck

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/izag8216/bakcheck.git
cd bakcheck
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

## Coding Standards

- Python 3.10+
- Follow PEP 8
- No external dependencies (stdlib only)
- All public functions must have tests

## Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add new feature
fix: resolve bug
docs: update documentation
test: add tests
refactor: code cleanup
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`feat/my-feature`)
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## Reporting Issues

Please include:
- Python version
- Operating system
- Command that failed
- Expected vs actual behavior
