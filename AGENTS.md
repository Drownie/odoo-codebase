# Project Guidelines

## Before Making Changes

- Inspect relevant existing code before implementing changes.
- Follow existing project patterns unless there is a clear reason not to.
- For custom modules, read the module README when available.
- Verify Odoo native APIs or hooks when changing integration with Odoo core.

## Implementation

- Prefer simple and maintainable solutions.
- Avoid unnecessary abstractions or dependencies.
- Consider ORM and database performance for large recordsets.
- Follow standard Odoo conventions where possible.

## Validation

- Review your own changes before considering the task complete.
- Run relevant formatting or validation when appropriate.
- Run the full test suite only when requested or when necessary for a risky change.

## Git

- Do not commit or push unless explicitly requested.