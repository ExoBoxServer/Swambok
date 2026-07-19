# Public Repository Publication Checklist

Public visibility is authorized for `ExoBoxServer/Swambok`. This checklist distinguishes completed local exposure gates from final remote verification.

## Prepare

- [x] Confirm authenticated and authorized publication identity `ExoBoxServer`.
- [x] Use repository name `Swambok` and the approved description in the publication directive.
- [x] Add the approved Apache License 2.0, `NOTICE`, and consistent license-status documentation.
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
- [x] Run the full suite in the anonymous public clone: 76 tests passed in 217.48 seconds.
- [x] Verify the Apache-2.0 project license and third-party notices are separate and linked.
- [x] Receive owner approval for immutable release tag `v0.2.0-build-week`; do not move existing validated tags.
- [x] Generate and independently validate the final archive from `c03eddf`; 217 manifest entries matched and the final SHA-256 is recorded below.

## Judge Access

- [ ] Confirm contest rules permit the intended public repository and approved Apache-2.0 license.
- [x] Verify anonymous HTTPS clone without authenticated credentials or reused local Git objects.
- [x] Verify README, 86 relative links, and all 18 submission screenshots through public GitHub endpoints.
- [x] Provide the public repository, GitHub Release, deterministic instructions, limitations, and exact branch/tag.
- [x] Record public visibility, default branch, `2026-07-19T22:09:18Z` release time, and release-download result.
- [x] Verify downloaded judge ZIP SHA-256 `67a30ddb46a11602907abdcb487158f82c375f14be3f8fe1e5402a3acdcbb853`.

## Rollback and Closure

- [x] Keep the previously generated local Git bundle/archive outside release assets.
- [x] Record repository/release coordinates so the owner can archive or change visibility after judging if required.
- [ ] Rotate demo credentials and deployment secrets after judging.
- [ ] Reassess license and repository visibility before any post-contest public release.
