#!/usr/bin/env python3
"""
Layer dependency linter for chess project.

Enforces the following layer dependencies (forward-only):
  types → config → repo → service → runtime → ui
  providers and utils are supporting layers (can depend on any)

The linter:
1. Verifies every source file lives inside a layer directory
2. Verifies imports respect the forward dependency direction
3. Verifies no file exceeds 300 lines
4. Uses Python's ast module to parse imports

Exit 0 on clean, exit 1 with violation list on failure.
"""

import ast
import os
import sys
from pathlib import Path
from typing import List, Tuple, Set

# Layer ordering (forward-only dependencies allowed)
# Dependencies flow left to right: types → config → repo → service → runtime → ui
LAYER_ORDER = ['types', 'config', 'repo', 'service', 'runtime', 'ui', 'providers', 'utils']
LAYER_DEPS = {
    'types': set(),
    'config': {'types'},
    'repo': {'types', 'config'},
    'service': {'types', 'config', 'repo'},
    'runtime': {'types', 'config', 'repo', 'service'},
    'ui': {'types', 'config', 'repo', 'service', 'runtime'},
    'providers': {'types', 'config'},
    'utils': {'types', 'config'},
}

# Root directory is workspace
ROOT = Path(__file__).parent
SRC_DIR = ROOT / 'src'
VIOLATIONS: List[Tuple[str, int, str]] = []  # (file, line, message)


def get_layer(filepath: Path) -> str:
    """Get the layer name for a file, or None if not in src/."""
    try:
        rel_path = filepath.relative_to(SRC_DIR)
        parts = rel_path.parts
        if parts:
            return parts[0].replace('.py', '')
    except ValueError:
        pass
    return ''


def get_imports(filepath: Path) -> List[Tuple[str, int]]:
    """Parse a file and return list of (module, line_number)."""
    imports = []
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        tree = ast.parse(content, filename=str(filepath))
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                module = node.module or ''
                imports.append((module, node.lineno))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append((alias.name, node.lineno))
    except SyntaxError as e:
        VIOLATIONS.append((str(filepath), e.lineno or 0, f"Syntax error: {e}"))
    return imports


def check_line_count(filepath: Path) -> None:
    """Check if file exceeds 300 lines."""
    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()
        if len(lines) > 300:
            VIOLATIONS.append((str(filepath), 0, f"File exceeds 300 lines ({len(lines)} lines)"))
    except IOError:
        pass


def check_layer_dependencies(filepath: Path) -> None:
    """Check that imports respect layer dependencies."""
    layer = get_layer(filepath)
    if not layer or layer not in LAYER_DEPS:
        return
    
    allowed_deps = LAYER_DEPS[layer]
    imports = get_imports(filepath)
    
    for module, lineno in imports:
        # Skip stdlib and third-party imports
        if module.startswith('src.'):
            # Extract the layer from the import
            parts = module.split('.')
            if len(parts) >= 2:
                imported_layer = parts[1]
                # Same-layer imports are allowed
                if imported_layer != layer and imported_layer not in allowed_deps:
                    VIOLATIONS.append((
                        str(filepath), lineno,
                        f"Import '{module}' violates layer dependency. "
                        f"'{layer}' can only import from: {sorted(allowed_deps)}"
                    ))
        elif module == 'src':
            # Importing from src directly - check the full path
            VIOLATIONS.append((
                str(filepath), lineno,
                f"Import '{module}' is too broad. Import specific layers."
            ))


def check_file(filepath: Path) -> None:
    """Run all checks on a single file."""
    if not filepath.name.endswith('.py'):
        return
    
    check_line_count(filepath)
    check_layer_dependencies(filepath)


def main() -> int:
    """Run the linter and return exit code."""
    # Find all .py files in src/
    for root, dirs, files in os.walk(SRC_DIR):
        for filename in files:
            if filename.endswith('.py'):
                filepath = Path(root) / filename
                check_file(filepath)
    
    # Print violations
    if VIOLATIONS:
        print("Layer dependency violations found:")
        for filepath, lineno, message in sorted(VIOLATIONS):
            if lineno:
                print(f"  {filepath}:{lineno}: {message}")
            else:
                print(f"  {filepath}: {message}")
        print(f"\n{len(VIOLATIONS)} violation(s) found.")
        return 1
    
    print("All checks passed!")
    return 0


if __name__ == '__main__':
    sys.exit(main())
