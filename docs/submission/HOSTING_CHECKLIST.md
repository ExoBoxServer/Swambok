# Hosting Checklist

- [ ] Obtain separate approval for public hosting.
- [ ] Use the final submission commit or validated tag, never the production scanner path.
- [ ] Set a strong unique `SWAMBOK_SECRET_KEY` through a secret manager.
- [ ] Enable TLS and `SWAMBOK_COOKIE_SECURE=true`.
- [ ] Keep deterministic demo and any external-source environment clearly separated.
- [ ] Do not add real source/model credentials to images, source, logs, or client-visible configuration.
- [ ] Replace SQLite and in-process rate limiting before multi-instance production use.
- [ ] Add durable backups, monitoring, incident response, dependency scanning, and a production security review.
- [ ] Verify health, migrations, non-root runtime, tenant isolation, CSP, and rollback in the target environment.
- [ ] Confirm legal terms, privacy notice, source API terms, data retention, and accessibility review.
- [ ] Do not imply government affiliation or automatic submission in host metadata.
- [ ] No hosting action was performed during submission finalization.
