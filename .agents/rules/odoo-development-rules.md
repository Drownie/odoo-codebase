---
trigger: always_on
---

## Workspace Rules (Odoo Development Only)

These rules strictly govern the Odoo backend ecosystem.

### 1. Use Modern `Command` Method Objects

Always use the `Command` namespace methods instead of raw, legacy integer-tuple triplets (`[(...)]`) when manipulating `Many2many` or `One2many` relational fields. Ensure `Command` is imported at the top of the file.

* **Bad:** `[(4, record_id, 0)]` or `[(0, 0, {'name': 'New'})]`
* **Good:** `Command.link(record_id)` or `Command.create({'name': 'New'})`
* **Import:** `from odoo import fields, models, Command`

### 2. Strict Flake8 Compliance

All generated Python code must fully comply with the project's native configurations. The AI must check and adhere to the `.flake8` or `setup.cfg` file located at the root of the workspace before styling the code (e.g., maximum line length, ignored warnings, and whitespace rules).

### 3. Clean Odoo ORM Practices

* **Avoid Raw SQL:** Always leverage the Odoo ORM (`search()`, `filtered()`, `mapped()`) unless dealing with complex performance-critical analytical queries.
* **Batch Processing:** Write compute methods and actions to handle recordsets natively (using `for record in self:`) to prevent errors when multiple records are processed at once.
* **F-Strings for Queries/Logging:** Utilize modern f-strings for clear, readable string formatting instead of `%` or `.format()` formatting.

### 4. Development Pipeline Workflow

When developing or modifying Odoo modules, follow this sequence:

1. **Architectural Design:** Research dependencies, existing addons, and model/view structures. Plan changes before editing files.
2. **Component Implementation:** Create or edit Python models, XML views, security rules, and JS/TS files. Place all imports at the top of the files.
3. **Documentation Update:** Create or update the `README.md` at the root of the module to capture all new and changed features, architecture, schemas, and configurations.
4. **Syntax & Runtime Verification:** Verify code using shell tools:
   - Run `ruff check <path_to_module>` to verify syntax and formatting.
   - Run `./dock test <module_name>` or `./dock coverage <module_name>` to run the tests.
5. **Self Code Review:** Inspect changes against Odoo MVC patterns, SOLID principles, clean ORM standards, and documentation completeness.

### 5. Module Documentation (README.md)

When creating, updating, or adding features to an Odoo module, you must add or update the `README.md` in the root of the module. The `README.md` must be comprehensive and thorough to make it easy for future developers and AI systems to understand the module. It must include:
* **Key Features**: Direct, clear lists of available capabilities.
* **Architecture & Schema**: Highlight new models, fields, computes, constraints, and relationships (with Mermaid diagrams where helpful).
* **Data & Configuration**: Seed data, system configuration parameters, and setups.
* **Security & Testing**: Model access groups and CLI commands for testing.

### 6. Native Dock CLI Execution

Always run the `./dock` script at the root directory directly using the `run_command` shell tool. Do not look for custom MCP servers for this.

* **List Environments:** `./dock env list`
* **Switch Environment:** `./dock env switch <project_name>`
* **Add Environment:** `./dock env add <project_name> [options]`
* **Restart Services:** `./dock restart`
* **Install Module:** `./dock install <module_name>`
* **Update Module:** `./dock update <module_name>`
* **Uninstall Module:** `./dock uninstall <module_name>`
* **Run Tests:** `./dock test <module_name>`
* **Run Coverage:** `./dock coverage <module_name>`
* **Start Shell:** `./dock shell`
* **Pip Install package:** `./dock pip <package_name>`

### 7. Code Complexity and Structure

* **Avoid Deep Nesting:** Do not use nested blocks more than 3 levels deep. Refactor code to return early or extract logic into helper methods to reduce nesting.
* **Function Size and Modularity:** Keep functions small and focused on a single responsibility. If a function grows too large, strictly split the code into smaller, clearly named helper functions.