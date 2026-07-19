# Open Items for Alexander

Only human-controlled decisions, credentials, external accounts, recording, legal review, and contest-site actions are listed here.

## Publication Blockers

1. **Confirm GitHub identity:** confirm that connected login `ExoBoxServer` is the intended account for the public Swambok repository. The profile has no display name, so Codex did not infer ownership.
2. **Install and authenticate GitHub CLI:** install `gh`, run `gh auth login`, and verify `gh auth status` reports the intended account with repository permissions.
3. **Resume publication:** return to `build-week-public-repository` after the two checks above. Codex can then create `Swambok`, push without force, create the release, and perform anonymous remote-clone validation.

Exact failed command:

```text
gh --version
The term 'gh' is not recognized as a name of a cmdlet, function, script file, or executable program.
```

## Remaining Values

- Replace `[[REPOSITORY_URL_REQUIRED]]` after public visibility is verified.
- Replace `[[RELEASE_URL_REQUIRED]]` after the judge release and unauthenticated download are verified.
- Replace `[[PUBLICATION_COMMIT_REQUIRED]]` and `[[RELEASE_SHA256_REQUIRED]]` in the GitHub Release notes at publication time.
- Replace `[DEMO_VIDEO_URL]` after the public video is uploaded and anonymously playable.
- Supply the actual `[PRIMARY_CODEX_FEEDBACK_SESSION_ID]` from `/feedback`.
- Replace `[SUBMISSION_DEADLINE_AND_TIMEZONE]` from the official contest surface.
- Supply `[COPYRIGHT_OWNER]`, `[CONTEST_NAME]`, and `[EVALUATION_END_DATE]` only if the evaluation-only license draft is approved for use.

## Human and External Actions

1. Approve the no-reuse public visibility approach against contest rules; separately approve any future reuse license and copyright wording.
2. Rehearse, record, edit, upload, and anonymously verify the under-three-minute YouTube demonstration.
3. Run `/feedback` in the actual primary Codex session and retain the returned identifier.
4. Review Devpost text, claims, screenshots, category, team attribution, official deadline, repository link, release link, and video.
5. Submit the contest entry and retain confirmation evidence.
6. Complete manual sequential-keyboard and screen-reader review; obtain independent security/privacy review before any production claim.

Live non-production SAM.gov, Simpler.Grants.gov, and optional paid model acceptance remain optional post-judging validation. A public hosted Swambok website is not required for this submission route.

No public repository, GitHub Release, hosted application, video, paid call, license approval, or contest submission is claimed while the publication blockers remain.
