# Known Limitations

- The validated demo uses deterministic fixture data. SAM.gov and Simpler.Grants.gov adapters were mocked in tests, not called live in this phase.
- Optional GPT enrichment was not called because no authorized non-production credential or paid request was used.
- Capability-statement paste extraction is supported; document upload, OCR, and website retrieval are deferred.
- Profile visibility is persisted and editable, but the marketplace still exposes a deliberately limited public summary model rather than a full relationship-aware field projection API.
- Watches and notifications are in-app and deterministic; no background scheduler, email, SMS, or webhook delivery is active.
- Team optimization evaluates bounded combinations of at most three collaborators and does not solve contracting, legal, pricing, or conflict-of-interest analysis.
- Capture briefs export as Markdown only and require human review.
- SQLite and the in-process rate limiter are appropriate for the local Build Week deployment, not a horizontally scaled production service.
- Windows pytest emits an access-denied warning while cleaning its shared temp symlink after successful runs; test process exit remains zero.
- No production deployment, external publication, contest submission, paid API use, or modification of `P:\docker\ctg_scanner` occurred.
- The 20-case integration catalog validates expected deterministic behavior but is not a statistically representative market-accuracy study.
- Organization switching is implemented for multiple memberships; deterministic demo accounts currently seed one membership each.
- SBA program results are preliminary decision support, not official eligibility or financing determinations.
- The in-app browser did not expose reduced-motion media emulation. Reduced-motion behavior is covered by CSS/JavaScript contract tests, not an emulated screenshot.
- Full-page screenshots with sticky navigation produced browser-tool stitching artifacts, so final visual evidence uses viewport captures plus measured DOM overflow checks.
- Dependency attribution is documented, but the project owner has not yet selected a repository-wide Swambok license. Public publication should remain blocked until that legal choice is made.
