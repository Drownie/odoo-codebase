---
description: Search and cross-reference code patterns, model extensions, and views in the local workspace. Use this skill during your **PLANNING** phase before writing any code to prevent architectural hallucinations and maintain clean Odoo structures
---

# Workflow: Odoo Cross-Reference

You have a specialized local tool (`.agents/src/odoo_xref.py`) to search and cross-reference code patterns, model extensions, and views in the local workspace. Use this skill during your **PLANNING** phase before writing any code to prevent architectural hallucinations and maintain clean Odoo structures.

---

## ⚡ Triggers

You **MUST** invoke this workflow when the user request involves:
1. Inheriting or extending a model (e.g. extending `res.partner` or `sale.order`).
2. Inheriting or modifying an XML view (e.g. form view, tree view, kanban view).
3. Overriding or hooking into existing backend business logic or workflow actions (e.g. `action_confirm`, `write`, `create`).
4. Reusing or adapting existing UI widgets or OWL components.

---

## 🔍 How to Search

Always execute the search engine using Python via standard terminal commands. Customize the flags to keep responses extremely small and token-efficient.

### 1. Model Definitions & Extensions
Find where a model is declared or inherited.
```bash
python3 .agents/src/odoo_xref.py --model "model.name" --scope all --type py
```

### 2. XML View Inheritances & Forms
Search for XML records that reference or modify a target model or view ID.
```bash
python3 .agents/src/odoo_xref.py --xml-inherit "view_id_or_model" --scope all
```

### 3. Backend Python Logic & Hooks
Search for specific method definitions to see how Odoo core or active modules override them.
```bash
python3 .agents/src/odoo_xref.py --method "action_confirm" --scope all
```

### 4. General Keyword / Regex Match
For generic code search (limit by file type to save time).
```bash
python3 .agents/src/odoo_xref.py -q "pattern_to_match" --type py --scope core
```

---

## 🧭 Tuning the Scope

Choose the narrowest scope to minimize execution time and noise:
- `--scope core`: Limit searches to the official Odoo codebase (`./odoo_workspace/`).
- `--scope active`: Limit searches to the custom addons (`./extra_addons/idl_addons/`).
- `--scope projects`: Limit searches to Enterprise addons (`./extra_addons/enterprise_addons/`).
- `--scope all`: Search across everything in the workspace.

---

## 📊 Reading the Output

The tool returns compressed, token-saving grouped JSON:
```json
{
  "sale": {
    "d": ["base", "product", "account", "portal"],
    "r": [
      {"f": "models/sale_order.py", "l": 142, "c": "def action_confirm(self):"}
    ]
  }
}
```

- **`d` (Depends)**: The list of module dependencies defined in the matching module's `__manifest__.py`.
- **`r` (Results)**: The matching files and lines.
  - **`f` (File)**: File path relative to the module root.
  - **`l` (Line)**: 1-indexed line number.
  - **`c` (Content)**: The matching line of code, stripped of leading/trailing whitespace.

### ⚠️ Dependency Rule
If you decide to base your customization on patterns found in a module, **verify** if that module (or its parent dependencies) is included in the `'depends'` list of your active module's `__manifest__.py`. If it is missing, you must add it.

---

## 🚫 "Look Before You Leap" Rule

You are **strictly forbidden** from generating a coding implementation plan or writing code until you have verified:
1. If the model or view you intend to modify exists.
2. What other modules in the dependency chain override the same targets.
3. The exact signature of any method you plan to override (using `--method`).
