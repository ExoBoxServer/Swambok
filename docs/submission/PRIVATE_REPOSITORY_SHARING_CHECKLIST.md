# Private Repository Sharing Checklist

No repository has been published by Codex. Complete these steps only after owner and license approval.

## Prepare

- [ ] Choose the repository host, organization/account, and final private repository name.
- [ ] Approve the repository-wide license and add the final `LICENSE` file.
- [ ] Retain `THIRD_PARTY_NOTICES.md` and required upstream notices.
- [ ] Select commit `8095b48` as the product build and include only approved documentation commits after it.
- [ ] Confirm prior branches and tags do not contain secrets or production data before pushing them.
- [ ] Decide whether judges need all provenance branches or only a curated history plus baseline evidence.

## Security Review

- [ ] Scan the full Git history, not only the working tree, for credentials, private keys, databases, logs, customer data, and production configuration.
- [ ] Verify `.env`, `.env.*`, local databases, virtual environments, caches, reports, and runtime state are ignored.
- [ ] Confirm screenshots contain no private contact or host information.
- [ ] Ensure fixture credentials are identified as demo-only and are not reused elsewhere.

## Repository Experience

- [ ] Verify README opening, deterministic quick start, demo controls, provenance, limitations, testing link, and architecture links.
- [ ] Verify Windows and Docker instructions from a clean clone.
- [ ] Run migrations and fixture reset in the clean clone.
- [ ] Run the 75-test suite and record the new observed result without assuming it will match.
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
