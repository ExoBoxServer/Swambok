# Public Repository Publication Checklist

No repository has been published. Public visibility is authorized only after the intended GitHub identity is confirmed and every exposure gate passes.

## Prepare

- [ ] Confirm that authenticated login `ExoBoxServer` is Alexander's intended owner, or authenticate the intended account.
- [x] Use repository name `Swambok` and the approved description in the publication directive.
- [x] Add `LICENSE_STATUS.md`; public viewing grants no copying, modification, redistribution, or commercial reuse rights.
- [x] Retain `THIRD_PARTY_NOTICES.md`; final legal approval of upstream obligations remains open.
- [x] Preserve commit `8095b48` as the selected product build and base execution work on documentation commit `2933326`.
- [x] Scan referenced history for secret patterns and sensitive runtime paths before any remote is created.
- [x] Preserve provenance through the judge-ready branch and existing validated tags; do not push unnecessary local branch names.

## Security Review

- [x] Scan full referenced Git history, not only the working tree, for credentials, private keys, databases, logs, customer data, and production configuration.
- [x] Verify `.env`, `.env.*`, local databases, virtual environments, caches, reports, and runtime state are ignored.
- [x] Review final screenshots for demo-only identity and absence of private contact details or external host information.
- [x] Identify fixture credentials as demo-only in repository documentation; external reuse remains prohibited.

## Repository Experience

- [x] Verify README opening, deterministic quick start, demo controls, provenance, limitations, testing link, and architecture links.
- [x] Verify Windows and Docker instructions from a clean clone.
- [x] Run migrations and fixture reset in the clean clone; setup used the clone's own database.
- [x] Run the full suite in the clean clone: 76 tests passed in 192.89 seconds.
- [x] Verify the no-reuse license-status notice and third-party notices are separate and linked.
- [ ] Create an immutable release tag only after owner approval; do not move existing validated tags.
- [x] Generate and independently validate a local candidate archive from `2ac98a9`; final archive must be regenerated after URL replacement.

## Judge Access

- [ ] Confirm contest rules permit the intended public repository and no-reuse license status.
- [ ] Verify anonymous HTTPS clone without authenticated credentials or reused local Git objects.
- [ ] Verify README and screenshot rendering on GitHub.
- [ ] Provide the public repository, GitHub Release, deterministic instructions, limitations, and exact branch/tag.
- [ ] Record public visibility, default branch, release time, and release-download result.

## Rollback and Closure

- [ ] Keep a local bundle/archive before publication.
- [ ] Document how to archive or change visibility after judging if required.
- [ ] Rotate demo credentials and deployment secrets after judging.
- [ ] Reassess license and repository visibility before any post-contest public release.
