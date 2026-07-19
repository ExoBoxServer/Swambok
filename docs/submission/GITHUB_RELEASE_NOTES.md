# Swambok Build Week Judge Test Build

Swambok is a structured opportunity-intelligence and pursuit-decision platform for small federal contracting teams. It explains opportunity fit and uncertainty, identifies capability gaps, evaluates collaborator contribution, and keeps team formation and go/no-go authority human-controlled.

- Source commit: the commit targeted by release tag `v0.2.0-build-week`
- Judge quick start: `https://github.com/ExoBoxServer/Swambok/blob/main/docs/submission/PUBLIC_REPOSITORY_JUDGE_QUICK_START.md`
- Asset: `swambok-build-week-judge-test-build.zip`
- SHA-256: published with the attached checksum manifest and verified in the public repository report
- Prerequisites: Git and Docker Desktop with Compose, or Python 3.12 and PowerShell
- Local URL after startup: `http://127.0.0.1:8092/presentation`

The build uses controlled demo data and requires no paid API credentials. It does not include a publicly hosted Swambok instance. Live SAM.gov and Simpler.Grants.gov acceptance was not performed, and the optional paid GPT-5.6 integration was not called during validation.

On some Windows systems, pytest emits a `pytest-current` cleanup `PermissionError` after all tests pass with exit code 0. This known temporary-directory warning does not change the result.

Swambok is licensed under Apache License 2.0. Copyright 2026 Alexander Dahl. See `LICENSE`, `NOTICE`, `LICENSE_STATUS.md`, and `THIRD_PARTY_NOTICES.md`.
