# Hosting and Release Checklist

Status: **optional and not required for the selected public-GitHub/local-build submission route**.

The selected route is published at `https://github.com/ExoBoxServer/Swambok` with verified judge release `v0.2.0-build-week`. No hosted application was created.

Use this checklist only if Alexander later elects to add a hosted judging deployment. It is not authorization to deploy or modify the existing production scanner.

## Local Readiness Completed

- [x] Fresh image `swambok-submission-execution-validation:local` built from the execution branch.
- [x] Fresh isolated container reached schema 5, deterministic mode, application 0.2.0, and healthy database state.
- [x] Runtime user is `uid=100(swambok) gid=101(swambok)` with `no-new-privileges:true`.
- [x] Local publication is loopback-only at `127.0.0.1:8197`.
- [x] Container restart returned to healthy state.
- [x] Local CSP, frame denial, MIME protection, and browser permissions headers were observed.
- [x] Compose configuration validated without printing resolved secrets.
- [x] Actual deterministic path covered login, decisions, matching, connection acceptance, team formation, Pursuit Space, and human controls.
- [x] Sampled desktop/mobile routes had zero document overflow and no browser console warnings/errors.

Local readiness does not satisfy the unchecked external hosting, TLS, DNS, monitoring, backup, noindex, secure-cookie, and rollback gates below. The local response does not currently emit `X-Robots-Tag`; configure it at the approved edge or application before judge exposure.

## Isolation

- [ ] Select a host, container project, database, volume, logs, and secrets dedicated to Swambok.
- [ ] Confirm no path, network, database, service, or credential is shared with `P:\docker\ctg_scanner`.
- [ ] Deploy selected product commit `8095b48` plus approved documentation-only changes.
- [ ] Record image digest, migration version, deployment time, operator, and rollback target.

## Domain, Proxy, and TLS

- [ ] Approve the final subdomain; `swambok.computertg.com` remains only a candidate.
- [ ] Configure DNS only after deployment approval.
- [ ] Terminate TLS with a valid certificate and redirect HTTP to HTTPS.
- [ ] Proxy only the intended Swambok route and preserve host/protocol headers safely.
- [ ] Set secure cookies and a non-default high-entropy application secret.
- [ ] Confirm CSP, frame denial, MIME protection, and permissions policy at the public edge.

## Data and Mode

- [ ] Use an isolated judge database containing deterministic fixtures only.
- [ ] Keep `SWAMBOK_DEMO_MODE=true` unless live integration testing is separately approved.
- [ ] Do not inject production SAM, Grants, OpenAI, customer, or scanner credentials.
- [ ] Confirm every public profile contains only demo-safe information.
- [ ] Document and test a bounded reset process available only to an operator or authorized demo account.

## Access and Abuse Controls

- [ ] Choose the exact judge accounts and rotate any published passwords after judging.
- [ ] Remove or restrict unnecessary administration access.
- [ ] Add edge rate limiting appropriate to the host while retaining application limits.
- [ ] Restrict direct database, volume, and container-management access.
- [ ] Add `X-Robots-Tag: noindex, nofollow` and a matching robots policy.
- [ ] Confirm the direct judge link works without exposing a directory listing or unrelated service.

## Operations

- [x] Validate local `/healthz` reports database OK, schema 5, deterministic mode, and version 0.2.0.
- [ ] Configure uptime/error monitoring without sending sensitive payloads.
- [ ] Back up the isolated judge database and test restoration.
- [ ] Record log retention and redaction policy.
- [ ] Test container restart, host reboot recovery, migration idempotence, fixture reset, and clean shutdown.
- [ ] Define an owner and response path for source-unavailable, database, migration, and expired-session states.

## Release Verification

- [x] Test the local deterministic journey through login, decisions, matching, connection acceptance, team formation, and Pursuit Space.
- [x] Check sampled desktop/mobile overflow, browser console, semantic naming, field keyboard controls, and private-profile boundaries.
- [x] Verify anonymous public clone, Windows setup, migrations 1-5, deterministic reset, 76 tests, focused judge journey, and schema-5 health.
- [x] Verify public-clone Docker build, non-root runtime, `no-new-privileges`, loopback health, and clean shutdown.
- [x] Publish, anonymously download, and hash-verify the judge ZIP at `67a30ddb46a11602907abdcb487158f82c375f14be3f8fe1e5402a3acdcbb853`.
- [x] Verify repository/release pages, relative documentation links, and all 18 submission screenshots publicly resolve.
- [ ] Complete manual sequential Tab, screen-reader, and reduced-motion media-emulation review on the hosted candidate.
- [x] Verify source pages identify fixture-backed or deterministic state and do not claim a live model call.
- [x] Confirm legal disclaimer, testing instructions, Apache-2.0 license, third-party notices, and known limitations are accessible in the public repository/release.

## Rollback

- [ ] Preserve the previously validated image and database snapshot.
- [ ] Document one-command or one-operation rollback.
- [ ] Test rollback before sharing the URL.
- [ ] Define the date and process for taking the judging deployment offline.

Human authorization is required before DNS, public exposure, certificate, host, or external deployment actions.
