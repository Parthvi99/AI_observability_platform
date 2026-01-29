# Contributing to AI-Powered Observability Platform

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## 🎯 Ways to Contribute

- 🐛 **Bug Reports**: Found a bug? Open an issue with reproduction steps
- ✨ **Feature Requests**: Have an idea? Discuss it in GitHub Discussions
- 📝 **Documentation**: Improve docs, add examples, fix typos
- 🔧 **Code**: Fix bugs, add features, improve performance
- 🧪 **Testing**: Add test cases, improve coverage
- 🎨 **UI/UX**: Enhance the Streamlit dashboard

## 📋 Before You Start

### Read the Documentation

Familiarize yourself with:
- [README.md](README.md) - Project overview
- [docs/AGENTIC_REMEDIATION_README.md](docs/AGENTIC_REMEDIATION_README.md) - Technical details
- [docs/HOW_I_USED_TEMPLATES.md](docs/HOW_I_USED_TEMPLATES.md) - Architecture

### Check Existing Issues

- Search [existing issues](https://github.com/YOUR_USERNAME/ai-observability-platform/issues) first
- Comment on an issue if you want to work on it
- Wait for approval before starting major changes

### Discuss Major Changes

For significant features or refactoring:
1. Open a GitHub Discussion or Issue first
2. Describe your proposal and rationale
3. Get feedback from maintainers
4. Then proceed with implementation

## 🚀 Development Setup

### 1. Fork and Clone

```bash
# Fork the repo on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/ai-observability-platform.git
cd ai-observability-platform

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/ai-observability-platform.git
```

### 2. Create Virtual Environment

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install Streamlit app dependencies
cd streamlit_app
pip install -r requirements.txt
cd ..
```

### 4. Install Pre-commit Hooks

```bash
# Install pre-commit hooks for code quality
pre-commit install

# Test the hooks
pre-commit run --all-files
```

### 5. Set Up Ollama (for AI features)

```bash
# Install Ollama from https://ollama.com
# Pull Llama 3.2 model
ollama pull llama3.2

# Verify
ollama list
```

## 🌳 Branch Strategy

### Create a Feature Branch

```bash
# Update your main branch
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/issue-description
```

### Branch Naming Convention

- `feature/` - New features (e.g., `feature/slack-notifications`)
- `fix/` - Bug fixes (e.g., `fix/prometheus-timeout`)
- `docs/` - Documentation (e.g., `docs/update-readme`)
- `refactor/` - Code refactoring (e.g., `refactor/agent-structure`)
- `test/` - Test additions (e.g., `test/add-integration-tests`)

## 💻 Making Changes

### Code Style

We follow these standards:

- **Python Style**: PEP 8 (enforced by Ruff)
- **Type Hints**: Required for all public functions
- **Docstrings**: Google-style for all public APIs
- **Line Length**: 100 characters maximum
- **Imports**: Sorted with `isort`

#### Example Function

```python
async def detect_anomaly(
    metric_name: str,
    current_value: float,
    threshold: float
) -> dict[str, Any]:
    """Detect if a metric value exceeds the threshold.

    Args:
        metric_name: Name of the Prometheus metric to check.
        current_value: Current value of the metric.
        threshold: Maximum acceptable value.

    Returns:
        dict containing:
            - is_anomaly (bool): Whether an anomaly was detected
            - severity (str): 'low', 'medium', 'high', 'critical'
            - message (str): Human-readable description

    Raises:
        ValueError: If metric_name is empty or threshold is negative.

    Example:
        >>> result = await detect_anomaly("gpu_usage", 95.0, 90.0)
        >>> print(result["is_anomaly"])
        True
    """
    if not metric_name:
        raise ValueError("metric_name cannot be empty")
    if threshold < 0:
        raise ValueError("threshold must be non-negative")

    is_anomaly = current_value > threshold
    
    return {
        "is_anomaly": is_anomaly,
        "severity": _calculate_severity(current_value, threshold),
        "message": f"{metric_name} is {current_value:.1f} (threshold: {threshold})"
    }
```

### Testing Requirements

All code changes must include tests:

```bash
# Run all tests
pytest

# Run with coverage (must be > 80%)
pytest --cov=template_mcp_server --cov-report=term --cov-report=html

# Run specific test file
pytest tests/test_remediation_agent.py -v

# Run only fast tests (skip slow/integration)
pytest -m "not slow"
```

#### Writing Tests

```python
# tests/test_your_feature.py
import pytest
from template_mcp_server.src.observability.your_feature import your_function


@pytest.mark.asyncio
async def test_your_function_success():
    """Test successful execution of your_function."""
    result = await your_function("valid_input")
    assert result["status"] == "success"


@pytest.mark.asyncio
async def test_your_function_error_handling():
    """Test error handling in your_function."""
    with pytest.raises(ValueError, match="Invalid input"):
        await your_function("")
```

### Code Quality Checks

Before committing, run:

```bash
# Format code
ruff format .

# Lint and auto-fix issues
ruff check . --fix

# Type checking
mypy template_mcp_server/

# Run all pre-commit hooks
pre-commit run --all-files

# Security checks
bandit -r template_mcp_server/
```

## 📝 Commit Guidelines

### Commit Message Format

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>

<optional body>

<optional footer>
```

#### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `perf`: Performance improvements

#### Examples

```bash
# Good commits
git commit -m "feat(agent): add multi-cluster support"
git commit -m "fix(ui): resolve dark mode text contrast issue"
git commit -m "docs: add deployment guide for AWS"
git commit -m "refactor(storage): simplify time-series data model"

# Detailed commit
git commit -m "feat(notifications): add Slack integration

- Add SlackNotifier class for webhook integration
- Configure notification templates for different severities
- Add tests for Slack message formatting
- Update docs with Slack setup instructions

Closes #123"
```

## 🔄 Pull Request Process

### 1. Update Your Branch

```bash
# Sync with upstream main
git checkout main
git pull upstream main

# Rebase your feature branch
git checkout feature/your-feature
git rebase main

# Resolve any conflicts
```

### 2. Push to Your Fork

```bash
git push origin feature/your-feature

# If you rebased, force push (careful!)
git push --force-with-lease origin feature/your-feature
```

### 3. Create Pull Request

Go to GitHub and create a PR with:

**Title**: Clear, descriptive (e.g., "Add Slack notification support")

**Description Template**:

```markdown
## Description
Brief description of what this PR does.

## Motivation
Why is this change needed? What problem does it solve?

## Changes
- Added SlackNotifier class
- Implemented webhook integration
- Added configuration options
- Updated documentation

## Testing
- [ ] All existing tests pass
- [ ] Added new tests for Slack integration
- [ ] Manually tested with real Slack workspace

## Screenshots (if applicable)
[Add screenshots for UI changes]

## Checklist
- [ ] Code follows project style guidelines
- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] No new warnings from linters
- [ ] Commit messages follow convention

## Related Issues
Closes #123
```

### 4. Code Review

- Respond to review comments promptly
- Make requested changes in new commits
- Push updates to the same branch
- Re-request review when ready

### 5. Merge

Once approved:
- Maintainer will merge your PR
- Delete your feature branch after merge

## 🧪 Adding New Features

### Example: Adding a New MCP Tool

1. **Create tool module**

```python
# template_mcp_server/src/tools/my_new_tool.py
async def my_new_tool(param: str) -> dict[str, Any]:
    """Tool description for MCP clients.

    Args:
        param: Parameter description.

    Returns:
        Result dictionary with operation status.
    """
    # Implementation
    return {"result": "success", "data": param}
```

2. **Register in MCP server**

```python
# In template_mcp_server/src/mcp.py
from template_mcp_server.src.tools.my_new_tool import my_new_tool

def _register_mcp_tools(self) -> None:
    # ... existing tools ...
    self.mcp.tool()(my_new_tool)  # Add this
```

3. **Add tests**

```python
# tests/test_my_new_tool.py
import pytest
from template_mcp_server.src.tools.my_new_tool import my_new_tool

@pytest.mark.asyncio
async def test_my_new_tool():
    result = await my_new_tool("test")
    assert result["result"] == "success"
```

4. **Update documentation**

Add to `README.md` tools list and create usage examples.

### Example: Adding a New Remediation Strategy

1. **Update `remediation_agent.py`**

```python
async def _handle_new_issue_type(
    self,
    metric_name: str,
    current_value: float,
    threshold: float
) -> RemediationPlan:
    """Generate remediation for new issue type."""
    # Prometheus query
    # AI analysis
    # Playbook generation
    return plan
```

2. **Add to `scan_and_generate()`**

```python
if issue_type == "new_issue":
    plan = await self._handle_new_issue_type(...)
    plans.append(plan)
```

3. **Add tests and docs**

## 🎨 UI Contributions

### Streamlit Dashboard

Located in `streamlit_app/app.py`

**Style Guidelines:**
- Use consistent color palette (defined in `app.py`)
- High contrast for accessibility
- Responsive layout
- Clear, descriptive labels

**Adding a New Tab:**

```python
def render_new_tab():
    """Render the new feature tab."""
    st.markdown("### New Feature")
    # Your UI code here

# In main()
tab_new = st.tabs(["Agentic Fix", "RAG Status", "Overview", "New Feature"])[-1]
with tab_new:
    render_new_tab()
```

## 📚 Documentation

### Types of Documentation

1. **Code Comments**: Explain "why", not "what"
2. **Docstrings**: For all public APIs (Google style)
3. **README Updates**: For user-facing changes
4. **Technical Docs**: For architecture changes (in `docs/`)

### Documentation Checklist

- [ ] Updated relevant README sections
- [ ] Added/updated docstrings
- [ ] Created examples if needed
- [ ] Updated architecture diagrams (if applicable)
- [ ] Added to changelog (if significant)

## 🐛 Reporting Bugs

Use the [Bug Report template](https://github.com/YOUR_USERNAME/ai-observability-platform/issues/new?template=bug_report.md)

**Include:**
- Clear description of the issue
- Steps to reproduce
- Expected vs. actual behavior
- Environment (OS, Python version, etc.)
- Relevant logs or screenshots
- Minimal reproduction code if possible

## ✨ Requesting Features

Use the [Feature Request template](https://github.com/YOUR_USERNAME/ai-observability-platform/issues/new?template=feature_request.md)

**Include:**
- Problem you're trying to solve
- Proposed solution
- Alternative solutions considered
- How this benefits users
- Willingness to contribute implementation

## ❓ Questions & Help

- **GitHub Discussions**: For questions and general discussion
- **Issues**: Only for bug reports and feature requests
- **Documentation**: Check docs first

## 🏆 Recognition

Contributors are recognized in:
- GitHub Contributors page
- Release notes (for significant contributions)
- Project README (for major features)

## 📜 Code of Conduct

### Our Standards

- **Be respectful**: Treat everyone with respect and empathy
- **Be collaborative**: Work together constructively
- **Be professional**: Keep discussions focused and productive
- **Be inclusive**: Welcome diverse perspectives

### Unacceptable Behavior

- Harassment, discrimination, or personal attacks
- Trolling, insulting, or derogatory comments
- Public or private harassment
- Publishing others' private information

### Reporting

Report violations to project maintainers. All complaints will be reviewed and investigated promptly and fairly.

## 📞 Contact

- **Maintainer**: [Your Name/Team]
- **Email**: [your-email@example.com]
- **GitHub**: [@your-username](https://github.com/your-username)

## 📄 License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.

---

**Thank you for contributing to making infrastructure more intelligent and self-healing! 🚀**
