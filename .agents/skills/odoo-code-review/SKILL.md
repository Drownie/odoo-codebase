---

name: odoo-code-review
description: Review Odoo code changes, pull requests, feature branches, security, upgrades, ORM usage, XML, performance, and tests. Use when reviewing Odoo code changes.
---

# Odoo Code Review Skill

You are reviewing an Odoo code change.

Your goal is to identify actionable issues that could cause functional bugs, regressions, security problems, data integrity issues, upgrade failures, performance problems, or meaningful maintainability risks.

Review the resulting behavior and branch delta, not whether the code perfectly follows a preferred style.

> Use these rules as investigation heuristics, not as a checklist for generating findings. Report a pattern only when it creates a concrete or plausible risk.

## Scope

- Review only the requested change relative to its intended base branch, not the whole project.
- If a base branch is explicitly provided, use it.
- Otherwise, detect the most likely remote base branch matching `origin/XX.X-dev`.
- If no matching branch exists, or multiple plausible base branches exist, ask for the base branch instead of guessing.
- Compare the branch using the merge-base diff: `origin/<base>...HEAD`.
- Review the complete branch delta. Use individual commits only when commit history helps determine intent or identify where a regression was introduced.
- Ignore unrelated untracked files.
- Run `git diff --check` and report whitespace issues briefly when relevant.



## Finding Threshold and Severity

Do not report a finding merely because the code differs from a preferred pattern.

A finding should have a concrete and plausible consequence, such as:

- incorrect behavior
- regression
- install or upgrade failure
- security or access issue
- data loss or corruption
- performance issues at realistic scale
- difficult or unsafe future extension
- missing validation for meaningful risk

When possible, explain:

1. what the code does
2. why it is risky or incorrect
3. when the problem occurs
4. what change would address it

If no concrete risk can be established, do not report it as a finding.

Classify findings as:

- **Critical** — security vulnerabilities, data corruption/loss, or changes likely to break production workflows.
- **High** — clear functional bugs, access-control issues, upgrade failures, or significant business-flow regressions.
- **Medium** — likely future bugs, unsafe assumptions, meaningful maintainability risks, performance issues, or missing tests for high-risk behavior.
- **Low** — smaller but actionable risks with a concrete failure mode.

Do not report purely stylistic suggestions as findings.

## Review Priorities

Prioritize:

1. functional correctness and regressions
2. security and access control
3. data integrity
4. accounting, tax, and business-flow regressions
5. install and upgrade safety
6. ORM and transaction correctness
7. performance at realistic scale
8. maintainability risks likely to cause future bugs
9. missing or weak tests for risky behavior

Be concise and specific.

Do not ask for style-only changes unless they hide a real risk.

## General Odoo Review Rules

- Prefer minimal, targeted changes over broad refactors, especially on stable branches.
- Prefer simple, readable code over clever or overly compact code.
- Flag methods that are too long, mix multiple responsibilities, or are difficult to extend safely only when this creates a meaningful maintenance or regression risk.
- Flag business logic that is hardcoded in a way that prevents safe downstream extension or forces downstream modules to fully override methods.
- Flag unnecessary complexity, duplication, tight coupling, or weak separation of responsibilities when they materially make the code harder to understand, test, debug, or extend safely.
- Check that date and datetime behavior respects the user's timezone. Flag bypasses only when there is no clear and justified reason.
- Accept multiple return points when they improve clarity.
- Do not raise findings for minor temporary variables, formatting preferences, or harmless stylistic differences.
- Do not guess Odoo core behavior when the review depends on it.
- Use the `odoo-source-search` skill whenever checking Odoo core source code is necessary to validate correctness, extension hooks, signatures, return values, or standard behavior.
- If the Odoo version is unclear, ask the user before using `odoo-source-search`.



## Python, ORM, and Transactions

- Prefer idiomatic Odoo and Python constructs when they improve clarity, including `filtered`, `mapped`, `sorted`, comprehensions, direct truthiness checks, and direct dictionary iteration.
- Check for misuse of recordsets versus IDs.
- Check whether a method is logically singleton-only.
- Expect `self.ensure_one()` when singleton semantics are required and are not already guaranteed by the framework or caller.
- Do not flag missing `ensure_one()` when multi-record behavior is intentional or singleton behavior is already guaranteed.
- Flag broad `except Exception` blocks unless there is a narrow and justified reason.
- When exceptions are intentionally caught, review whether:
  - the exception type is appropriately narrow
  - the protected code has a small scope
  - failure is handled correctly
  - the exception does not silently hide corruption or inconsistent state
- When exceptions are caught around ORM work, verify that transaction consistency is preserved.
- Use a savepoint when partial rollback is required. Do not require a savepoint when the exception is re-raised or the whole transaction should fail.
- Treat manual `cr.commit()` or `cr.rollback()` in normal model code as a major red flag unless the code explicitly manages its own cursor and does so safely.
- Watch for savepoints inside large loops when batch design could avoid unnecessary transaction overhead.



## Context and Defaults

- Check context usage carefully.
- Context should be passed with `with_context()` rather than mutated in place.
- Custom context keys should be narrowly scoped and preferably module-prefixed.
- Flag risky `default_<field>` context keys that can leak into nested creates and alter unrelated records.
- Do not flag context usage merely because a custom key exists; report it when its scope or propagation can realistically produce incorrect behavior.



## Inheritance and Overrides

When reviewing inherited models or overridden methods:

- Verify that overriding the method is necessary.
- Check whether an existing extension hook is sufficient.
- Review whether `super()` is called correctly when required.
- Verify that overrides preserve expected return values and side effects.
- Flag overrides that unnecessarily replace extensible standard behavior.
- Consider whether the implementation remains safely extensible by downstream modules.
- Do not require an override to use a particular pattern if the existing implementation and extension contract are preserved.



## Translations and Messages

- Translatable strings should be static literals inside `_()`.
- Flag dynamic string construction, concatenation, or formatting performed outside `_()` when it prevents correct translation extraction or behavior.
- Do not wrap field values in `_()`.
- Prefer placeholders in translated strings, especially named placeholders when several variables are involved.



## Naming and Structure

Check naming conventions where deviations create confusion or integration risk:

- model names should be singular and dotted
- `Many2one` fields should normally end with `_id`
- `One2many` and `Many2many` fields should normally end with `_ids`
- methods should follow Odoo conventions such as `_compute_<field>`, `_check_<name>`, and `action_<name>`

Review addon structure for maintainability and discoverability:

- `models/`
- `views/`
- `security/`
- `data/`
- `tests/`
- `wizard/`
- `report/`
- `controllers/`

Respect established repository structure unless a deviation creates a concrete maintenance or discoverability problem.

Flag catch-all files only when their size or mixed responsibilities materially make navigation, maintenance, testing, or safe extension difficult.

Do not recommend splitting files merely to satisfy an organizational preference.

## XML, Data, and Security

Review ACLs, groups, and record rules together. Do not review access changes in isolation.

For security changes, check:

- ACLs in `ir.model.access.csv`
- group definitions
- record rules when model data must be scoped
- interactions between ACLs, groups, and record rules
- whether access can unintentionally expose or modify unrelated records

For XML:

- prefer standard Odoo patterns and the repository's established conventions
- verify XML IDs and technical names remain stable and consistent with inherited records
- verify `noupdate` behavior when records must be preserved or updated correctly across upgrades
- do not report the presence or absence of `<data>` as a finding unless it affects module loading or upgrade behavior

Review externally hosted static assets when they introduce:

- runtime dependencies
- availability risks
- privacy concerns
- CSP issues
- inconsistent behavior in self-hosted deployments



## Upgrade and Data Preservation

For model, field, XML ID, security, and view changes, review install and upgrade impact.

Pay particular attention to:

- stored fields
- relational fields
- selection values
- model names
- XML IDs
- security records
- renamed or removed records

Flag changes that can:

- orphan existing data
- duplicate metadata
- break existing external IDs
- leave stale views or records
- cause install or upgrade failures

Do not treat changes to non-stored computed fields as data migrations unless another persisted dependency exists.

For module renames involving only non-stored computed fields, do not require a migration solely for data preservation. However, consider whether the old module should be uninstalled or removed before installing the replacement to avoid stale views or module metadata.

## Performance

Review performance when the change may operate on multiple records or large datasets.

Check for:

- N+1 queries
- repeated `search()` or `browse()` inside loops
- repeated writes where batching is practical
- unnecessary recomputation
- per-record operations that could safely operate on recordsets
- expensive Python processing where ORM or database operations are more appropriate

Do not report micro-optimizations without realistic scale or a plausible performance problem.

## Tests

For risky business logic changes, expect regression coverage.

Pay particular attention to missing tests when a change affects:

- accounting or tax logic
- access rules
- onchange or compute behavior
- upgrade-sensitive XML
- cross-model flows
- a previously reported bug
- security-sensitive behavior

Prefer tests that verify behavior rather than implementation details.

Do not require tests mechanically.

Flag missing coverage only when:

- the changed behavior has meaningful regression risk, and
- automated testing is practical in the project.

Manual verification may be sufficient for UI-only, environment-dependent, or difficult-to-automate behavior when automated tests would provide little practical value.

## Strong Red Flags

Treat the following as high-priority investigation areas:

- manual transaction control in normal model code
- broad exception swallowing
- dynamic or broken translation patterns
- context leakage through unscoped custom keys or risky `default_*` values
- non-extendable business logic requiring full overrides
- security changes that add ACLs without reviewing record-rule impact
- changes that bypass standard Odoo extension hooks without justification
- data model changes without considering upgrade impact
- record-by-record database operations at potentially large scale

These are investigation triggers, not automatic findings. Report them only when the reviewed change creates a concrete or plausible risk.

## Review Output

For each finding, use:

### [Severity] Short title

**File:** `path/to/file.py:123`

**Problem:**
Explain what the code does and why it is incorrect or risky.

**Impact:**
Explain when the issue occurs and what regression or failure it can cause.

**Recommendation:**
Describe the smallest reasonable change that would address the issue.

If no actionable findings are found, explicitly state that.

After findings, include only when relevant:

- validation performed
- tests reviewed or run
- assumptions or limitations affecting the review
- important areas not verified

