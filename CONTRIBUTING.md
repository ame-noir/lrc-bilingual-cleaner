# Contributing

Thanks for helping improve LRC Bilingual Cleaner.

## Reporting a problem

Open an issue with:

- a minimal `.lrc` snippet that shows the problem (a few lines is enough),
- what you expected the cleaned output to be,
- what you actually got,
- which player you use (e.g. NeriPlayer) and its version, if relevant.

Please don't attach full copyrighted lyric files; a short excerpt that
reproduces the issue is plenty.

## Development

No third-party dependencies. Python 3.10+.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The cleaning rules live in `src/lrc_bilingual_cleaner/core.py`; the web
version in `index.html` implements the same rules in JavaScript. If you
change a rule, update both implementations and add a test case.

## Pull requests

- Keep changes focused; one rule change per PR.
- Add or update tests for any behaviour change.
- Make sure the test suite passes.
