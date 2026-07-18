# Workflow State Machines

State changes are validated in domain code and, for principal persisted paths, SQLite triggers.

## Connection

`pending -> accepted | declined | withdrawn | expired`; `accepted -> converted-to-pursuit`. Team creation requires an accepted, opportunity-specific connection for each external member.

## Pursuit

`DISCOVERY -> ELIGIBILITY_REVIEW -> TEAMING or REQUIREMENTS_REVIEW -> GO_NO_GO -> GO or NO_GO -> PREPARATION -> READY -> SUBMITTED -> AWARDED or LOST`.

Withdrawal is available only from active preterminal stages. `GO` and `NO_GO` are explicit human transitions. The system never advances to submission automatically.

## Requirement

`unreviewed`, `understood`, `satisfied`, `partially satisfied`, `blocked`, `unknown`, and `not applicable` are validated states. Reviewer-confirmed matrix entries are not silently replaced by recalculation.

## SBA engagement

`DISCOVERED -> ELIGIBILITY_REVIEW -> DOCUMENTATION_NEEDED or READY_TO_ENGAGE or INELIGIBLE -> IN_PROGRESS -> COMPLETED`, with human decline paths. These states are decision support and do not assert official SBA eligibility.
