# Production Promotion Checklist

Do not promote to `P:\docker\ctg_scanner` until all items pass.

- [ ] SAM API key regenerated after troubleshooting exposure.
- [ ] `python -m app diagnose-sam` exits `0`.
- [ ] `python -m app validate-api` exits `0`.
- [ ] Bounded live SAM request returns valid JSON.
- [ ] Bounded scan writes opportunities or a structured no-data result to SQLite.
- [ ] HTML, JSON, and CSV reports generate.
- [ ] Duplicate scan behavior is verified.
- [ ] Diagnostics and logs contain no API key or key prefix.
- [ ] Email app password configured if email acceptance is required.
- [ ] `python -m app test-email` succeeds when email is enabled.
- [ ] Production backup and rollback manifest exist.
- [ ] Only after all above: copy to `P:\docker\ctg_scanner`.
- [ ] Only after production scan and email validation: install scheduled task.
