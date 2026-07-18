# Hosting and Release Checklist

Candidate URL: `https://swambok.computertg.com` — **unconfirmed**.

This checklist prepares a private judging deployment. It is not authorization to deploy or modify the existing production scanner.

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

- [ ] Validate `/healthz` reports database OK, schema 5, deterministic mode, and version 0.2.0.
- [ ] Configure uptime/error monitoring without sending sensitive payloads.
- [ ] Back up the isolated judge database and test restoration.
- [ ] Record log retention and redaction policy.
- [ ] Test container restart, host reboot recovery, migration idempotence, fixture reset, and clean shutdown.
- [ ] Define an owner and response path for source-unavailable, database, migration, and expired-session states.

## Release Verification

- [ ] Test login, one-click deterministic entry, all four lanes, decision actions, matching, connection acceptance, team formation, Pursuit Space, and human GO.
- [ ] Check desktop and mobile overflow, browser console, focus visibility, reduced motion, and private-data exposure.
- [ ] Verify no source page claims live data or model activity when running fixtures.
- [ ] Confirm legal disclaimer, testing instructions, license, third-party notices, and known limitations are accessible.

## Rollback

- [ ] Preserve the previously validated image and database snapshot.
- [ ] Document one-command or one-operation rollback.
- [ ] Test rollback before sharing the URL.
- [ ] Define the date and process for taking the judging deployment offline.

Human authorization is required before DNS, public exposure, certificate, host, or external deployment actions.
