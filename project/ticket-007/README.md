# Ticket 007: Run the Registry and Flow tests in CI

- **ID**: ticket-007
- **Owner**: agent:claude-code
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2027-01-01

## Goal and scope

CI checked only the governance rules. This workflow also verifies the checksums of
`packages/registry-flow` and runs its 27 offline tests.

SESSION_EXECUTION_AUTHORIZATION: on 2027-01-01 the owner approved this public
repository and the import of the module. Review and merge stay independent.

## Acceptance criteria

- [x] AC-01: A changed file and a failing test both give a non-zero exit code.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
