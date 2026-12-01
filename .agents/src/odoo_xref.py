#!/usr/bin/env python3
import argparse
import json
import os
import re

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

IGNORED_DIRS = {
    '.git',
    'node_modules',
    'venv',
    '__pycache__',
    'db',
    'filestore',
    'session',
    'logs',
    '.playwright-mcp',
    '.vscode'
}

def parse_manifest(manifest_path):
    try:
        with open(manifest_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        depends_match = re.search(r'[\'"]depends[\'"]\s*:\s*\[([^\]]*)\]', content, re.DOTALL)
        depends = []
        if depends_match:
            depends_str = re.sub(r'#.*', '', depends_match.group(1))
            depends = [d.strip('\'" \n\t') for d in re.findall(r'[\'"]([^\'"]+)[\'"]', depends_str)]
        return depends
    except Exception:
        return []

def find_module_manifest(file_path):
    directory = os.path.dirname(file_path)
    while directory and directory != WORKSPACE_DIR and directory != os.path.dirname(directory):
        for name in ('__manifest__.py', '__openerp__.py'):
            manifest_path = os.path.join(directory, name)
            if os.path.exists(manifest_path):
                return manifest_path, os.path.basename(directory)
        directory = os.path.dirname(directory)
    return None, None

def search_files(args):
    target_paths = []
    if args.scope in ('all', 'core'):
        core_addons = os.path.join(WORKSPACE_DIR, 'odoo_workspace', 'addons')
        core_framework = os.path.join(WORKSPACE_DIR, 'odoo_workspace', 'odoo')
        if os.path.exists(core_addons):
            target_paths.append(core_addons)
        if os.path.exists(core_framework):
            target_paths.append(core_framework)
    
    if args.scope in ('all', 'active'):
        active_addons = os.path.join(WORKSPACE_DIR, 'extra_addons', 'idl_addons')
        if os.path.exists(active_addons):
            target_paths.append(active_addons)
            
    if args.scope in ('all', 'projects'):
        projects_dir = os.path.join(WORKSPACE_DIR, 'extra_addons', 'enterprise_addons')
        if os.path.exists(projects_dir):
            target_paths.append(projects_dir)

    resolved_paths = []
    for path in target_paths:
        try:
            real = os.path.realpath(path)
            if real not in resolved_paths:
                resolved_paths.append(real)
        except Exception:
            pass

    extensions = []
    if args.type == 'py':
        extensions = ['.py']
    elif args.type == 'xml':
        extensions = ['.xml']
    elif args.type == 'js':
        extensions = ['.js', '.ts']
    else:
        extensions = ['.py', '.xml', '.js', '.ts']

    model_regex = None
    xml_model_regex = None
    if args.model:
        escaped_model = re.escape(args.model)
        model_regex = re.compile(rf'(_name|_inherit)\s*=\s*(["\']{escaped_model}["\']|\[[^\]]*["\']{escaped_model}["\'][^\]]*\])')
        xml_model_regex = re.compile(rf'(model=["\']{escaped_model}["\']|<field\s+name=["\']model["\']>\s*{escaped_model}\s*</field>)')

    xml_inherit_regex = None
    if args.xml_inherit:
        escaped_inherit = re.escape(args.xml_inherit)
        xml_inherit_regex = re.compile(rf'(ref=["\']{escaped_inherit}["\']|inherit_id=["\']{escaped_inherit}["\']|<field\s+name=["\']inherit_id["\']\s+ref=["\']{escaped_inherit}["\'])')

    method_regex = None
    if args.method:
        escaped_method = re.escape(args.method)
        method_regex = re.compile(rf'def\s+{escaped_method}\s*\(')

    query_regex = None
    if args.query:
        query_regex = re.compile(args.query, re.IGNORECASE)

    results = {}
    manifest_cache = {}
    seen_files = set()

    for root_dir in resolved_paths:
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith('.')]
            
            for file in files:
                ext = os.path.splitext(file)[1]
                if ext not in extensions:
                    continue
                    
                file_path = os.path.join(root, file)
                try:
                    real_file = os.path.realpath(file_path)
                except Exception:
                    real_file = file_path
                if real_file in seen_files:
                    continue
                seen_files.add(real_file)

                manifest_path, module_name = find_module_manifest(real_file)
                if not module_name:
                    module_name = 'unknown'

                if module_name not in manifest_cache:
                    if manifest_path:
                        manifest_cache[module_name] = parse_manifest(manifest_path)
                    else:
                        manifest_cache[module_name] = []

                if module_name not in results:
                    results[module_name] = {
                        "d": manifest_cache[module_name],
                        "r": []
                    }

                if len(results[module_name]["r"]) >= args.max:
                    continue

                try:
                    with open(real_file, 'r', encoding='utf-8', errors='ignore') as f:
                        for line_num, line in enumerate(f, 1):
                            matched = False
                            
                            if ext == '.py':
                                if model_regex and model_regex.search(line):
                                    matched = True
                                elif method_regex and method_regex.search(line):
                                    matched = True
                            elif ext == '.xml':
                                if xml_model_regex and xml_model_regex.search(line):
                                    matched = True
                                elif xml_inherit_regex and xml_inherit_regex.search(line):
                                    matched = True
                                    
                            if query_regex and query_regex.search(line):
                                matched = True

                            if matched:
                                rel_path = os.path.relpath(real_file, os.path.dirname(manifest_path) if manifest_path else WORKSPACE_DIR)
                                results[module_name]["r"].append({
                                    "f": rel_path,
                                    "l": line_num,
                                    "c": line.strip()
                                })
                                if len(results[module_name]["r"]) >= args.max:
                                    break
                except Exception:
                    pass

    # Prune empty module results
    pruned_results = {k: v for k, v in results.items() if v["r"]}
    return pruned_results

def main():
    parser = argparse.ArgumentParser(description="Odoo cross-reference and token-efficient code finder.")
    parser.add_argument('-q', '--query', help="General text search query (regex allowed)")
    parser.add_argument('--model', help="Odoo model name (searches _name, _inherit or XML fields)")
    parser.add_argument('--xml-inherit', help="XML view inheritance (matches ref or inherit_id)")
    parser.add_argument('--method', help="Python method definitions (matches def <name>)")
    parser.add_argument('--type', choices=['py', 'xml', 'js', 'any'], default='any', help="Limit files searched")
    parser.add_argument('--scope', choices=['all', 'core', 'active', 'projects'], default='all', help="Search boundary")
    parser.add_argument('--max', type=int, default=20, help="Max results per module")

    args = parser.parse_args()
    if not (args.query or args.model or args.xml_inherit or args.method):
        print(json.dumps({"error": "At least one search filter must be specified (-q, --model, --xml-inherit, --method)"}))
        sys.exit(1)

    results = search_files(args)
    print(json.dumps(results, separators=(',', ':')))

if __name__ == '__main__':
    import sys
    main()
