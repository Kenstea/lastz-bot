# Security notes for this fork

This is an initial hardening pass, not a complete security audit.

## Changes
- Startup update checks and automatic installer download/execution are disabled.
- Release metadata requests use verified TLS and fail closed on certificate errors.
- OCR initialization no longer changes the process-wide HTTPS context.
- Source installation and manual review of updates are recommended.

## Before running on Windows
- Use a separate non-administrator Windows account or disposable VM and a separate emulator instance.
- Create a clean Python virtual environment. Resolve dependencies on the intended Windows/Python version, review the complete dependency graph and run a vulnerability audit (for example, pip-audit).
- Record exact direct and transitive versions and hashes from that tested environment; install from the reviewed lock with `pip install --require-hashes -r <lockfile>`. The current requirements.txt is **not** a lockfile. Do not claim that the dependency audit or lock is complete.
- Inspect the packaging workflow and bundled executables before building. The existing build requests administrator privileges; do not run that installer until its privilege requirements are reviewed.
- Review existing OCR model files before reuse. Models previously downloaded with TLS verification disabled should not be assumed trustworthy; use a clean profile and verified downloads.
- A certificate failure must be fixed through the Windows/Python trust configuration, not by disabling certificate checks.
- Review configuration, logs, recordings and local files for sensitive information before sharing them. Only grant local ADB access to the intended emulator.
- Check game terms; automation may result in account restrictions. Source availability does not establish permission to redistribute; the upstream LICENSE file was not found during this pass.

## Regression test
From the repository root:
```
python -m unittest discover -s tests -p test_security_hardening.py -v
```
These tests use mocked network calls and static syntax inspection; they do not launch the game. Windows/LDPlayer runtime testing remains required.
