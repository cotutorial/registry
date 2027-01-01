# Ticket 010: Bind Registry and Flow test receipts to the source and observed run

- **ID**: ticket-010
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2027-01-01

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION under the owner's request to complete
pending project dependencies. PLF-44688 (#10) covers the local test receipt,
the existing qualification entry point, its tests and the generated 0.4 file
pins. Record results for this run only. Preserve the independent acceptance,
diagnostic and production boundaries.

## Acceptance criteria

- [x] AC-01: Document which required fields the current evidence output already has. Add only the missing ones among commit, source state, interpreter version, input digests, times, exit code and test counts.
- [x] AC-02: A failed or interrupted run or a modified source cannot produce a clean pass.
- [x] AC-03: SHA256SUMS matches the delivered files, the existing tests pass, and the output contains no private paths or host names.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 64/100 |
| Complexity | L |
| Estimated effort | 81 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
