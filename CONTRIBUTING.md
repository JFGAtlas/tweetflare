# Contributing

Thanks for helping improve TweetFlare.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Pull Requests

- Add tests for parser or analyzer behavior changes.
- Keep data-source integrations isolated from analysis logic.
- Update the README when environment variables or UI workflows change.

## Good First Issues

- Add CSV comment import.
- Add more Chinese creator keyword rules.
- Add a browser extension for copying visible replies.

