
import os
import sys
import re
import ast


def analyze_file(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()

    results = []

    def add_error(line, code, message):
        item = (file_path, line, code, message)
        if item not in results:
            results.append(item)

    # S001-S009: Line-based checks
    for i, line in enumerate(lines):
        code = line.split('#')[0]
        comment = line.split('#', 1)[1] if '#' in line else ''

        # S001
        if len(line.rstrip('\n')) > 79:
            add_error(i + 1, 'S001', 'Too long')

        # S002
        spaces = len(line) - len(line.lstrip(' '))
        if line.strip() and spaces % 4 != 0:
            add_error(i + 1, 'S002',
                      'Indentation is not a multiple of four')

        # S003
        if code.rstrip().endswith(';'):
            add_error(i + 1, 'S003', 'Unnecessary semicolon')

        # S004
        if '#' in line:
            before_comment = line[:line.index('#')]
            if before_comment.strip() and not before_comment.endswith('  '):
                add_error(i + 1, 'S004',
                          'At least two spaces required before inline comments')

        # S005
        if 'todo' in comment.lower():
            add_error(i + 1, 'S005', 'TODO found')

        # S006
        if line.strip():
            count = 0
            j = i - 1

            while j >= 0 and not lines[j].strip():
                count += 1
                j -= 1

            if count > 2:
                add_error(i + 1, 'S006',
                          'More than two blank lines used before this line')

        # S007
        match = re.match(r'^\s*(def|class) {2,}', code)
        if match:
            add_error(i + 1, 'S007',
                      f"Too many spaces after '{match.group(1)}'")

        # S008
        match = re.match(r'^\s*class\s+([A-Za-z_]\w*)', code)
        if match:
            name = match.group(1)
            if not re.match(r'^[A-Z][a-zA-Z0-9]*$', name):
                add_error(i + 1, 'S008',
                          f"Class name '{name}' should use CamelCase")

        # S009
        match = re.match(r'^\s*def\s+([A-Za-z_]\w*)', code)
        if match:
            name = match.group(1)
            if not re.match(r'^_*[a-z][a-z0-9_]*_*$', name):
                add_error(i + 1, 'S009',
                          f"Function name '{name}' should use snake_case")

    # S010-S012: AST checks
    try:
        tree = ast.parse(''.join(lines))
    except SyntaxError:
        return results

    def valid_snake_case(name):
        return re.match(r'^_*[a-z][a-z0-9_]*$', name) is not None

    class Analyzer(ast.NodeVisitor):

        def __init__(self):
            self.in_function = 0

        def visit_FunctionDef(self, node):
            self.check_function(node)
            self.in_function += 1

            for child in node.body:
                self.visit(child)

            self.in_function -= 1

        def visit_AsyncFunctionDef(self, node):
            self.visit_FunctionDef(node)

        def check_function(self, node):

            # S010: Argument names
            args = (
                node.args.posonlyargs +
                node.args.args +
                node.args.kwonlyargs
            )

            if node.args.vararg:
                args.append(node.args.vararg)

            if node.args.kwarg:
                args.append(node.args.kwarg)

            for arg in args:
                if not valid_snake_case(arg.arg):
                    add_error(
                        node.lineno,
                        'S010',
                        f"Argument name '{arg.arg}' should be snake_case"
                    )

            # S012: Mutable default arguments
            defaults = node.args.defaults + [
                d for d in node.args.kw_defaults if d is not None
            ]

            for default in defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    add_error(
                        node.lineno,
                        'S012',
                        'Default argument value is mutable'
                    )
                    break

                if (isinstance(default, ast.Call)
                        and isinstance(default.func, ast.Name)
                        and default.func.id == 'set'
                        and not default.args
                        and not default.keywords):
                    add_error(
                        node.lineno,
                        'S012',
                        'Default argument value is mutable'
                    )
                    break

        def check_target(self, target):
            if isinstance(target, ast.Name):
                if not valid_snake_case(target.id):
                    add_error(
                        target.lineno,
                        'S011',
                        f"Variable '{target.id}' in function should be snake_case"
                    )

            elif isinstance(target, (ast.Tuple, ast.List)):
                for element in target.elts:
                    self.check_target(element)

        def visit_Assign(self, node):
            if self.in_function:
                for target in node.targets:
                    self.check_target(target)
            self.generic_visit(node.value)

        def visit_AnnAssign(self, node):
            if self.in_function:
                self.check_target(node.target)
            if node.value:
                self.visit(node.value)

        def visit_AugAssign(self, node):
            if self.in_function:
                self.check_target(node.target)
            self.visit(node.value)

        def visit_For(self, node):
            if self.in_function:
                self.check_target(node.target)
            self.generic_visit(node)

        def visit_NamedExpr(self, node):
            if self.in_function:
                self.check_target(node.target)
            self.visit(node.value)

        def visit_ClassDef(self, node):
            # Do not check class-level variables as function variables
            if self.in_function:
                return

            for child in node.body:
                self.visit(child)

    Analyzer().visit(tree)

    return results


# Get files from command-line arguments
all_results = []
paths = sys.argv[1:]

for path in paths:
    if os.path.isfile(path):
        if path.endswith('.py'):
            all_results.extend(analyze_file(path))

    elif os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs.sort()

            for filename in sorted(files):
                if filename.endswith('.py'):
                    file_path = os.path.join(root, filename)
                    all_results.extend(analyze_file(file_path))


# Sort by file, line number and error code
all_results.sort(key=lambda x: (x[0], x[1], x[2]))

for file_path, line_number, code, message in all_results:
    print(f'{file_path}: Line {line_number}: {code} {message}')
