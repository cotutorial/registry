# Ticket 006: Add Registry and Flow code and tests

- **ID**: ticket-006
- **Owner**: agent:claude-code
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2027-01-01

## Goal and scope

Add the selector code, tests and checksums of the CoTutorial Registry & Flow 0.4 module to
`packages/registry-flow`. This is slice 5 of 5; the new-project standard allows at
most 15 files in one change.

The source is the Scope Ecosystem Atlas r6.108 package (`20270101-165310Z`). The
digest of its `SHA256SUMS` is
`c1c2c71c4817dd05d92ff3cab24fa95f3764f9b95fd93a12ad1172e2c9ee1ddd`.
The imported files are unchanged.

A selected flow is a reference: the module runs no ticket and no remote change.
Docker, a live registry and URI Bus are not tested.

SESSION_EXECUTION_AUTHORIZATION: on 2027-01-01 the owner approved this public
repository and the import of this module. Review and merge stay independent.

## Acceptance criteria

- [x] AC-01: All 73 files match SHA256SUMS and the 27 offline tests pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 86 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
