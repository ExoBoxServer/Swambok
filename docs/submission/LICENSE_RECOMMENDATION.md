# License Recommendation

**Status: resolved. Alexander approved Apache License 2.0 with Copyright 2026 Alexander Dahl. The controlling files are `../../LICENSE`, `../../NOTICE`, and `../../LICENSE_STATUS.md`.**

## Recommended Near-Term Approach

Swambok is published under Apache License 2.0. Preserve the complete license text, the project notice, and all third-party notices in source and release artifacts.

Third-party licenses remain independent of the Swambok project license.

## Draft Evaluation-Only Text

```text
SWAMBOK EVALUATION-ONLY LICENSE - DRAFT

Copyright (c) 2026 Alexander Dahl. All rights reserved.

Subject to the terms below, the copyright owner grants an invited evaluator a
limited, non-exclusive, non-transferable, revocable license to access, copy,
run, and internally evaluate this software solely for [CONTEST_NAME] judging.

The evaluator may not publish, distribute, sublicense, sell, commercialize,
deploy for production use, provide the software as a service, remove notices,
or use the software or its data for model training without prior written
permission from the copyright owner.

This license does not grant rights to third-party components, trademarks,
government source data, or other materials governed by separate terms.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND
NONINFRINGEMENT. TO THE MAXIMUM EXTENT PERMITTED BY LAW, THE COPYRIGHT OWNER
IS NOT LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY ARISING FROM THE
SOFTWARE OR ITS USE.

This permission expires on [EVALUATION_END_DATE] unless extended in writing.
All rights not expressly granted are reserved.
```

The historical evaluation-only draft is not the selected license. `[CONTEST_NAME]` and `[EVALUATION_END_DATE]` remain unresolved and the draft must not be used unless separately approved.

## Third-Party Attribution

`THIRD_PARTY_NOTICES.md` records installed dependency metadata for Requests, python-dotenv, FastAPI, Uvicorn, Jinja2, python-multipart, pytest, and HTTPX. Before sharing:

1. Reconfirm pinned dependency versions.
2. Retain upstream license and notice files required by each dependency.
3. Confirm whether any fixtures, screenshots, fonts, icons, or source-derived data carry separate terms.
4. Do not imply that a proprietary Swambok license changes third-party rights.

## Alternatives

### MIT

Simple and highly permissive. Appropriate if broad reuse, modification, and commercial distribution are intended. It offers little control over downstream commercial use.

### Apache License 2.0

Permissive with an express patent grant and notice requirements. Appropriate for open collaboration where patent terms matter. It is more detailed than MIT but still permits commercial use.

### Dual Licensing

An open-source license for community use plus a commercial license for other use can preserve adoption and commercial options. It adds governance and contribution-management complexity and should not be improvised during submission week.

## Recommendation Boundary

Apache License 2.0 is the approved project license. Do not publish the historical evaluation-only draft as a competing license, and do not represent third-party dependency licenses as the Swambok license.
