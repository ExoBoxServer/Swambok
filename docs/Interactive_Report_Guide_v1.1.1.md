# Interactive Report Guide v1.1.1

## Summary

Generated HTML reports are now standalone interactive documents. They work from disk, email
attachments, the reports directory, and the dashboard report route without external JavaScript
libraries.

## Bucket Buttons

The top summary metrics are real `<button>` controls:

- Total
- New
- Changed
- Prime-ready
- Review
- Partner
- Teaming
- Watch
- Non-core
- Disqualified

Additional controls:

- Show All
- Actionable Only
- Market Intelligence
- Ignored / Disqualified

## Filter Definitions

- Actionable Only: `PURSUE`, `REVIEW`, `PARTNER`, `TEAM`
- Market Intelligence: `WATCH`
- Ignored / Disqualified: `IGNORE`, `NON-CORE`, `DISQUALIFIED`
- Show All: every result

Each opportunity card includes normalized filter metadata:

```html
data-recommendation="ignore"
data-bucket="non-core"
data-is-new="true"
data-is-changed="false"
```

## Accessibility

Filter controls use:

- native buttons
- keyboard activation
- visible focus state
- `aria-pressed`
- meaningful `aria-label` text
- active visual state

## Hash Navigation

Supported hashes:

- `#pursue`
- `#review`
- `#partner`
- `#team`
- `#watch`
- `#non-core`
- `#disqualified`
- `#new`
- `#changed`

Changing filters updates the hash without reloading the report. Opening a report with a supported hash
activates that filter automatically.

## Fallback

The full report remains readable when JavaScript is disabled. All cards render before the embedded
script runs, and the script only progressively applies filtering.
