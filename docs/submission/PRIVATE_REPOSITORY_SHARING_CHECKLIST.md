# Private Repository Sharing Checklist

No repository has been published by Codex. Complete these steps only after owner and license approval.

## Prepare

- [ ] Choose the repository host, organization/account, and final private repository name.
- [ ] Approve the repository-wide license and add the final `LICENSE` file.
- [x] Retain `THIRD_PARTY_NOTICES.md`; final legal approval of upstream obligations remains open.
- [x] Preserve commit `8095b48` as the selected product build and base execution work on documentation commit `2933326`.
- [x] Scan referenced history for secret patterns and sensitive runtime paths before any remote is created.
- [ ] Decide whether judges need all provenance branches or only a curated history plus baseline evidence.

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
- [ ] Verify the final license and third-party notices render correctly.
- [ ] Create an immutable release tag only after owner approval; do not move existing validated tags.
- [ ] Generate a release archive from the approved commit and verify its hash.

## Judge Access

- [ ] Confirm contest rules permit private repository judging and identify the required judge accounts or team.
- [ ] Invite only approved judge identities with read-only access where supported.
- [ ] Test access from an account that is not the owner.
- [ ] Provide `[FINAL_DEMO_URL]`, deterministic entry instructions, known limitations, and the exact branch/tag to review.
- [ ] Record invitation time and acceptance state.

## Rollback and Closure

- [ ] Keep a local bundle/archive before publication.
- [ ] Document how to revoke judge access and remove the remote if required.
- [ ] Rotate demo credentials and deployment secrets after judging.
- [ ] Reassess license and repository visibility before any post-contest public release.
