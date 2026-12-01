---
name: odoo-source-search
description: Search Odoo core source code from a Docker image, or inspect custom Odoo project code first when the request may target local addons. Use when the user asks where something is implemented in Odoo, wants to grep Odoo internals, or needs to distinguish custom code from standard Odoo.
compatibility: opencode
metadata:
  project: odoo
  runtime: docker
---

# Purpose

Use this skill to inspect either:

- custom Odoo code from the current repository
- Odoo core source code from a temporary Docker container based on `registry.yotech.ovh/yodoo:XX.0EE`

Use it whenever checking Odoo internals would improve correctness while implementing, debugging, or reviewing Odoo code.

The Odoo core source code inside the image is expected under:

```bash
/usr/lib/python3/dist-packages/odoo/
```

# When to use

Use this skill when the user asks questions like:

- "Where is this method defined in Odoo?"
- "Search in Odoo source code"
- "Find where this model/method/controller is implemented"
- "Look in Odoo core"
- "Check how Odoo handles this behavior internally"
- "Grep Odoo source"
- "Is this standard Odoo or custom code?"

Also use it while writing or reviewing Odoo code when you need to verify:

- native method signatures
- inheritance points
- expected return values
- context keys
- standard extension patterns
- whether the behavior comes from core Odoo or local custom addons

# Decide: custom project code or Odoo core

Do not jump straight into Docker. First determine whether the request is more likely about local custom code or standard Odoo core.

Use these signals.

## Strong signal: local addon manifests

Inspect the repository for Odoo addon manifests such as:

```bash
rg -n "^\s*['\"]name['\"]\s*:|^\s*['\"]depends['\"]\s*:" . --glob "**/__manifest__.py"
```

If the repository contains custom addons, the request may target local code first.

## Secondary signal: repository structure

Look for common addon directories or custom project layout, for example:

- `addons/`
- `custom/`
- `odoo/addons/`
- project-specific addon directories

## Heuristic only: Git branches

You may inspect the current branch and the repository branches to understand the project context and whether the current work appears to be custom code.

Treat Git as a heuristic only. It is not reliable enough to decide on its own whether the user means custom code or Odoo core.

If Git helps clarify the context, use it. If not, do not over-trust it.

## Decision rule

- If the request clearly targets a local custom addon, search the repository first.
- If the request clearly targets standard Odoo internals, search Odoo core in Docker.
- If the request is ambiguous after inspecting manifests, repo structure, and optionally Git context, ask the user whether they want custom code or standard Odoo core.

Do not pretend you know which one the user meant when the evidence is weak.

# Determine the Odoo version

Before starting the Docker container, determine the Odoo major version used for the search image.

The image format is:

```bash
registry.yotech.ovh/yodoo:XX.0EE
```

Examples:

```bash
registry.yotech.ovh/yodoo:16.0EE
registry.yotech.ovh/yodoo:17.0EE
registry.yotech.ovh/yodoo:18.0EE
```

Use the version if the user stated it explicitly or if the repository context makes it clear enough.

If you are not sure which Odoo major version to use, ask the user before running Docker.

Do not guess the version.

# Docker lifecycle rules

When searching Odoo core, run a temporary container from the target image, keep it alive while searching, then always stop and remove it when finished.

## Container naming

Use a unique container name, for example:

```bash
opencode-odoo-src-<pid>-<timestamp>
```

## Start the container

Launch it detached with a passive long-running command so it stays available for `docker exec`:

```bash
docker run -d --name "CONTAINER_NAME" "registry.yotech.ovh/yodoo:XX.0EE" sleep infinity
```

If `sleep infinity` is unavailable in the image, use another harmless long-running command such as:

```bash
docker run -d --name "CONTAINER_NAME" "registry.yotech.ovh/yodoo:XX.0EE" tail -f /dev/null
```

## Run searches through docker exec

After the container is running, perform searches with `docker exec`.

## Cleanup is mandatory

When you no longer need the container, stop and remove it:

```bash
docker stop "CONTAINER_NAME"
docker rm "CONTAINER_NAME"
```

Attempt cleanup even if a search command failed.

Do not leave the container running after the task.

# Search commands in Odoo core

Prefer recursive grep with line numbers:

```bash
docker exec "CONTAINER_NAME" grep -RIn "SEARCH_PATTERN" /usr/lib/python3/dist-packages/odoo/
```

For Python methods, classes, fields, or exact identifiers, use:

```bash
docker exec "CONTAINER_NAME" grep -RIn "def method_name" /usr/lib/python3/dist-packages/odoo/
docker exec "CONTAINER_NAME" grep -RIn "class ClassName" /usr/lib/python3/dist-packages/odoo/
docker exec "CONTAINER_NAME" grep -RIn "field_name" /usr/lib/python3/dist-packages/odoo/
docker exec "CONTAINER_NAME" grep -RIn "_name = 'model.name'" /usr/lib/python3/dist-packages/odoo/
```

For XML templates, views, reports, or QWeb:

```bash
docker exec "CONTAINER_NAME" grep -RIn "template_id_or_xpath_or_xml_id" /usr/lib/python3/dist-packages/odoo/addons/
```

For controllers and routes:

```bash
docker exec "CONTAINER_NAME" grep -RIn "@http.route" /usr/lib/python3/dist-packages/odoo/addons/
docker exec "CONTAINER_NAME" grep -RIn "route_fragment" /usr/lib/python3/dist-packages/odoo/addons/
```

For JavaScript or OWL code:

```bash
docker exec "CONTAINER_NAME" grep -RIn "ComponentName" /usr/lib/python3/dist-packages/odoo/addons/ --include="*.js" --include="*.xml"
```

# Narrow the search

If the user gives a module name, search only that addon first:

```bash
docker exec "CONTAINER_NAME" grep -RIn "SEARCH_PATTERN" /usr/lib/python3/dist-packages/odoo/addons/MODULE_NAME/
```

Examples:

```bash
docker exec "CONTAINER_NAME" grep -RIn "account.move" /usr/lib/python3/dist-packages/odoo/addons/account/
docker exec "CONTAINER_NAME" grep -RIn "pos.order" /usr/lib/python3/dist-packages/odoo/addons/point_of_sale/
docker exec "CONTAINER_NAME" grep -RIn "product.pricelist.item" /usr/lib/python3/dist-packages/odoo/addons/product/
```

If unsure which module contains the code, search all addons:

```bash
docker exec "CONTAINER_NAME" grep -RIn "SEARCH_PATTERN" /usr/lib/python3/dist-packages/odoo/addons/
```

# Handle too many results

If grep returns too many results:

1. Narrow to a module.
2. Search a more exact string.
3. Add file filters.

Examples:

```bash
docker exec "CONTAINER_NAME" grep -RIn "def _compute_amount" /usr/lib/python3/dist-packages/odoo/addons/account/ --include="*.py"
docker exec "CONTAINER_NAME" grep -RIn "account.report" /usr/lib/python3/dist-packages/odoo/addons/account/ --include="*.xml"
```

# Inspect file context

After finding matches, inspect the relevant file around the matching lines:

```bash
docker exec "CONTAINER_NAME" sed -n 'START,ENDp' /usr/lib/python3/dist-packages/odoo/path/to/file.py
```

Example:

```bash
docker exec "CONTAINER_NAME" sed -n '120,220p' /usr/lib/python3/dist-packages/odoo/addons/account/models/account_move.py
```

# Search custom project code

If the request likely targets local custom code, search the repository before using Docker.

Good starting patterns:

```bash
rg -n "_name\s*=\s*['\"]model.name['\"]" .
rg -n "def method_name" .
rg -n "class ClassName" .
rg -n "field_name" .
rg -n "xml_id_or_xpath_or_template" .
```

If the repository contains many addons, inspect manifests first to identify likely addon candidates, then narrow the search.

If the local search shows the behavior belongs to custom code, explain that instead of switching to Odoo core.

# Recommended workflow

1. Determine whether the request likely targets custom code or Odoo core.
2. If needed, inspect local addon manifests and repository layout.
3. If still useful, inspect Git branches as an extra heuristic only.
4. If the target is ambiguous, ask the user whether they want custom code or standard Odoo core.
5. If searching Odoo core, determine the Odoo major version.
6. If the version is unclear, ask the user.
7. Start a temporary container from `registry.yotech.ovh/yodoo:XX.0EE`.
8. Run targeted `grep` commands through `docker exec`.
9. Read the matching files around relevant lines.
10. Stop and remove the container.
11. Explain the result with:
    - file path
    - line numbers if available
    - short summary of what the code does
    - whether the result comes from custom code or Odoo core
    - any uncertainty if the search was partial

# Docker error handling

If Docker fails, do not pretend the Odoo source code was searched.

Common cases:

## Unknown or unclear version

If you cannot determine the major version confidently, ask the user.

Suggested response:

```text
I need the Odoo major version before I can inspect the core source image. Which version should I use, for example 16, 17, or 18?
```

## Image pull failed or tag not found

If Docker cannot pull `registry.yotech.ovh/yodoo:XX.0EE` or the tag does not exist, say so clearly.

Suggested response:

```text
I could not start the Odoo source container because the image registry.yotech.ovh/yodoo:XX.0EE could not be pulled or does not exist. Please confirm the Odoo version and that the image tag is available.
```

## Container did not start

If `docker run` fails, report the failure and do not claim a search result.

## Search returned no matches

If grep returns no matches, say the search returned no result for that pattern and mention whether the search was narrow or broad.

# Do not do this

Do not assume every Odoo-related question is about core Odoo.

Do not assume Git branch inspection is reliable enough on its own.

Do not guess the Odoo version.

Do not leave temporary containers running.

Do not claim a result was found unless the command actually returned matching lines.

Do not ignore Docker errors.

## Example user request

User:

```text
Cherche où est défini product.pricelist.item dans Odoo 17
```

Good workflow:

```bash
docker run -d --name "opencode-odoo-src-$$-$(date +%s)" "registry.yotech.ovh/yodoo:17.0EE" sleep infinity
docker exec "CONTAINER_NAME" grep -RIn "_name = 'product.pricelist.item'" /usr/lib/python3/dist-packages/odoo/addons/
docker exec "CONTAINER_NAME" sed -n '1,220p' /usr/lib/python3/dist-packages/odoo/addons/product/models/product_pricelist.py
docker stop "CONTAINER_NAME"
docker rm "CONTAINER_NAME"
```

## Example user request

User:

```text
Cherche comment Odoo calcule le subtotal d'une ligne de sale order en 18
```

Good first commands:

```bash
docker exec "CONTAINER_NAME" grep -RIn "price_subtotal" /usr/lib/python3/dist-packages/odoo/addons/sale/ --include="*.py"
docker exec "CONTAINER_NAME" grep -RIn "_compute_amount" /usr/lib/python3/dist-packages/odoo/addons/sale/ --include="*.py"
```

Then inspect the relevant matching file with `sed`, and remove the container when done.

## Example user request

User:

```text
Est-ce que ce comportement vient du custom ou du standard Odoo ?
```

Good workflow:

1. Inspect local addon manifests.
2. Search the repository for the target model, method, field, XML ID, route, or component.
3. Use Git branches only as a contextual hint if needed.
4. If the behavior is not found locally and the user did not specify the Odoo version, ask for the version before searching core Odoo in Docker.
