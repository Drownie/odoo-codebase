---
description: Odoo Development Pipelines
---

# Workflow: Standard Feature Pipeline
- **Triggers on**: `/build`

- **Step 1: Architectural Design**
  - **Assignee**: The Architect
  - **Action**: Examine the prompt. Read existing project addons context (e.g. inside `./extra_addons/idl_addons/`) if necessary.
  - **Output**: Generate a precise implementation blueprint containing the model modifications, required views, and security rules. Pass this blueprint to The Developer.

- **Step 2: Component Implementation**
  - **Assignee**: The Developer
  - **Action**: Take the blueprint from Step 1. Generate or patch the necessary Python, XML, or TypeScript files.
  - **Output**: Write the file updates to disk under `./extra_addons/idl_addons/`. Notify The Automated QA.

- **Step 3: Syntax & Runtime Verification**
  - **Assignee**: The Automated QA
  - **Action**: Run the local validation suite via the shell tool sequentially:
```bash
    ruff check ./extra_addons/idl_addons/
    ./dock test <target_module>
    ```
  - **Branching Logic**:
    - **If tools fail/warn**: Capture the log output, send it back to **The Developer**, and restart Step 2.
    - **If clean pass**: Hand over the codebase state to The Code Reviewer.

- **Step 4: Peer Code Review**
  - **Assignee**: The Code Reviewer
  - **Action**: Compare the final code diff against standard Odoo conventions and full-stack architecture patterns.
  - **Branching Logic**:
    - **If Rejected**: Output a concise breakdown of architectural flaws. Return to Step 2.
    - **If Approved**: Finalize the task, report success to the user, and prepare a git staging message.