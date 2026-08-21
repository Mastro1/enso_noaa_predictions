# Contributing to `enso_noaa_predictions`

Thank you for your interest in contributing to `enso_noaa_predictions`! We welcome contributions, bug reports, documentation enhancements, and feature suggestions.

## Development Workflow

### 1. Clone the Repository
```bash
git clone https://github.com/Mastro1/enso_noaa_predictions.git
cd enso_noaa_predictions
```

### 2. Set Up a Virtual Environment
```bash
# On Linux / macOS:
python -m venv .venv
source .venv/bin/activate

# On Windows (PowerShell):
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Editable Package with Dev Dependencies
```bash
pip install -e ".[dev,docs]"
```

### 4. Running Tests
We provide offline unit tests using captured HTML/CSV mock fixtures so tests run fast without live internet calls:
```bash
# Run standard offline unit tests:
pytest tests/

# Run live network integration tests against NOAA/IRI endpoints:
pytest tests/ -m network
```

### 5. Code Formatting and Linting
We use [Ruff](https://github.com/astral-sh/ruff) for linting and code formatting:
```bash
ruff check src/ tests/
ruff format src/ tests/
```

### 6. Building Documentation Locally
We use [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) for documentation:
```bash
mkdocs serve
```
Navigate to `http://127.0.0.1:8000` to preview the documentation live.

## Pull Request Guidelines

1. Fork the repository and create a new feature branch (`git checkout -b feature/my-new-feature`).
2. Add unit tests for any new features or bug fixes.
3. Ensure all tests pass and formatting conforms to Ruff standards.
4. Commit with descriptive commit messages and push to your fork.
5. Open a Pull Request on GitHub describing your changes.

## Code of Conduct
Please be respectful and constructive in all community interactions and code reviews.
