"""Syntax evidence shared by navigation and optional precise lookup.

These candidates describe source syntax, not type-resolved relationships.
"""
from __future__ import annotations

import re
from pathlib import Path


def rust_imports(node, source: bytes) -> list[dict]:
    def text(n):
        return source[n.start_byte:n.end_byte].decode()

    line = node.start_point[0] + 1
    if node.type == "mod_item":
        name = node.child_by_field_name("name")
        return ([{"module": "mod:" + text(name), "start_line": line}]
                if name and not node.child_by_field_name("body") else [])
    result = []

    def visit(n, prefix=""):
        if n.type == "scoped_use_list":
            path = n.child_by_field_name("path")
            visit(n.child_by_field_name("list"), prefix + (text(path) + "::" if path else ""))
        elif n.type == "use_list":
            for child in n.named_children:
                visit(child, prefix)
        else:
            path = n.child_by_field_name("path") if n.type == "use_as_clause" else n
            alias = n.child_by_field_name("alias") if n.type == "use_as_clause" else None
            module = prefix + text(path)
            module = module.removesuffix("::self")
            name = module.rsplit("::", 1)[-1]
            result.append({"module": module, "names": [] if name == "*" else [name],
                           "alias": text(alias) if alias else "", "start_line": line})

    argument = node.child_by_field_name("argument")
    if argument:
        visit(argument)
    return result


def syntax_tree(path: str, content: str, language: str):
    from .ts_parser import _get_parser, _parser_language, bounded_parse
    parser = _get_parser(_parser_language(path, language))
    return bounded_parse(parser, content.encode()) if parser else None


def dynamic_imports(root, source: bytes) -> list[dict]:
    """Return `import("./x")` calls with the local names that they bind.

    `const X = lazy(() => import("./x"))` binds the default export, or the export that `.then` selects.
    `const { a } = await import("./x")` binds a named export.
    """
    def text(node):
        return source[node.start_byte:node.end_byte].decode()

    result = []
    stack = [root] if b"import(" in source else []
    while stack:
        node = stack.pop()
        stack.extend(reversed(node.named_children))
        function = node.child_by_field_name("function") if node.type == "call_expression" else None
        arguments = node.child_by_field_name("arguments")
        if (function is None or function.type != "import" or arguments is None
                or not arguments.named_children or arguments.named_children[0].type != "string"):
            continue
        wrappers, owner = [], node.parent
        while owner is not None and owner.type in _IMPORT_WRAPPERS:
            wrappers.append(owner.type)
            wrapper, owner = owner, owner.parent
        bound = []
        target = owner.child_by_field_name("name") if owner is not None and owner.type == "variable_declarator" else None
        if target is not None and wrappers == ["await_expression"]:
            bound = [("*", text(target))] if target.type == "identifier" else _object_pattern_names(target, text)
        elif (target is not None and target.type == "identifier"
                and "arrow_function" in wrappers and wrappers[-1] == "call_expression"):
            selected = re.search(r"\.then\(.*?=>.*?\b\w+\.(\w+)", text(wrapper), re.S)
            bound = [(selected[1] if selected else "default", text(target))]
        entry = {"module": text(arguments.named_children[0])[1:-1], "is_from": True,
                 "start_line": node.start_point[0] + 1}
        result += [{**entry, "names": [name], "alias": local if local != name else ""}
                   for name, local in bound] or [entry]
    return result


_IMPORT_WRAPPERS = frozenset({"await_expression", "arrow_function", "arguments", "call_expression",
                              "member_expression", "parenthesized_expression"})


def _object_pattern_names(pattern, text):
    names = []
    for item in pattern.named_children:
        if item.type == "shorthand_property_identifier_pattern":
            names.append((text(item), text(item)))
        elif item.type == "pair_pattern":
            local = item.child_by_field_name("value")
            if local is not None and local.type == "identifier":
                names.append((text(item.child_by_field_name("key")), text(local)))
    return names


def _default_value(statement):
    """Return the name node of `export default X`, also inside memo(X)."""
    value = statement.child_by_field_name("declaration") or statement.child_by_field_name("value")
    while value is not None and value.type == "call_expression":
        arguments = value.child_by_field_name("arguments")
        value = arguments.named_children[0] if arguments and arguments.named_children else None
    if value is None or value.type == "identifier":
        return value
    return value.child_by_field_name("name")


def _default_alias(statement):
    """Return the name node of `export { X as default }`."""
    specifiers = (item for clause in statement.named_children if clause.type == "export_clause"
                  for item in clause.named_children)
    for item in specifiers:
        alias = item.child_by_field_name("alias")
        if alias is not None and alias.text == b"default":
            return item.child_by_field_name("name")
    return None


def default_export(path: str, content: str, language: str) -> str | None:
    """Return the name that a JavaScript or TypeScript file exports as default."""
    tree = syntax_tree(path, content, language) if language in {"javascript", "typescript"} else None
    for node in tree.root_node.named_children if tree else ():
        if node.type != "export_statement" or node.child_by_field_name("source") is not None:
            continue
        is_default = any(child.type == "default" for child in node.children)
        name = _default_value(node) if is_default else _default_alias(node)
        if name is not None:
            return name.text.decode()
    return None


# Nodes that bind a local name, and the field with the name. None means the whole node.
_BINDERS = {"parameters": None, "lambda_parameters": None, "formal_parameters": None, "arrow_function": "parameter",
            "as_pattern_target": None, "assignment": "left", "for_statement": "left", "for_in_clause": "left",
            "for_in_statement": "left", "named_expression": "name", "variable_declarator": "name"}
_NAMES = frozenset({"identifier", "shorthand_property_identifier_pattern"})


def _bound_names(node, source: bytes) -> set[str]:
    if node.type not in _BINDERS:
        return set()
    field = _BINDERS[node.type]
    value = node.child_by_field_name("value") if node.type == "variable_declarator" else None
    if value is not None and value.type in {"arrow_function", "function_expression", "class"}:
        return set()  # This declares a function, not a local value.
    stack = [node if field is None else node.child_by_field_name(field)]
    names = set()
    while stack:
        item = stack.pop()
        if item is None:
            continue
        if item.type in _NAMES:
            names.add(source[item.start_byte:item.end_byte].decode())
        stack.extend(item.named_children)
    return names


def _passed_names(node, source: bytes) -> list[tuple[str, int]]:
    """Return plain names and own methods that a call or a component gets as a value."""
    if node.type not in {"argument_list", "arguments", "keyword_argument", "jsx_expression"}:
        return []
    values = [node.child_by_field_name("value")] if node.type == "keyword_argument" else node.named_children
    result = []
    for value in values:
        if value is None or value.type not in {"identifier", "attribute", "member_expression"}:
            continue
        name = source[value.start_byte:value.end_byte].decode()
        receiver, _, member = name.rpartition(".")
        if member.isidentifier() and (value.type == "identifier" or receiver in {"self", "cls", "this"}):
            result.append((name, value.start_point[0] + 1))
    return result


def _collect_values(node, source: bytes, language: str, passed: list, bound: set) -> None:
    if language in {"python", "javascript", "typescript"}:
        bound |= _bound_names(node, source)
        passed += _passed_names(node, source)


def _unbound(passed: list[tuple[str, int]], bound: set[str]) -> list[tuple[str, str, int]]:
    # ponytail: one set of local names per file. Track scopes if this hides real references.
    return [(name, "argument", line) for name, line in passed if name not in bound]


def _component(node, source: bytes) -> list[tuple[str, str, int]]:
    """Return `<X />` as a call of X. A lowercase name is an HTML element, not a component."""
    if node.type not in {"jsx_opening_element", "jsx_self_closing_element"}:
        return []
    element = node.child_by_field_name("name")
    name = source[element.start_byte:element.end_byte].decode() if element is not None else ""
    if not (name[:1].isupper() or "." in name) or not all(part.isidentifier() for part in name.split(".")):
        return []
    return [(name, "call", element.start_point[0] + 1)]


def _elixir_definition_head(node, source: bytes) -> bool:
    """Elixir represents a declared function head as a call inside def arguments."""
    head = node
    parent = head.parent
    if parent is not None and parent.type == "binary_operator":
        operator = parent.child_by_field_name("operator")
        if (operator is not None and source[operator.start_byte:operator.end_byte] == b"when"
                and parent.child_by_field_name("left") == head):
            head, parent = parent, parent.parent
    if (parent is None or parent.type != "arguments" or not parent.named_children
            or parent.named_children[0] != head):
        return False
    declaration = parent.parent
    target = declaration.child_by_field_name("target") if declaration is not None else None
    return (target is not None and target.type == "identifier"
            and source[target.start_byte:target.end_byte] in {
                b"def", b"defp", b"defmacro", b"defmacrop", b"defguard", b"defguardp", b"defdelegate",
            })


def reference_candidates(path: str, content: str, language: str):
    """Return call/type candidates, or None when syntax parsing is unavailable."""
    tree = syntax_tree(path, content, language)
    if tree is None:
        return None
    source = content.encode()
    result = []
    passed, bound = [], set()
    stack = [tree.root_node]
    while stack:
        node = stack.pop()
        if node.type in {"comment", "line_comment", "block_comment", "string", "string_literal"}:
            continue
        _collect_values(node, source, language, passed, bound)
        result += _component(node, source)
        if node.type in {"call", "call_expression", "method_invocation", "object_creation_expression", "new_expression",
                         "function_call", "invocation_expression", "scoped_call_expression", "command"} or (
                language == "ocaml" and node.type == "application_expression") or (
                language == "perl" and node.type == "function_call_expression"):
            target = (node.child_by_field_name("function") or node.child_by_field_name("name")
                      or node.child_by_field_name("constructor") or node.child_by_field_name("target")
                      or node.child_by_field_name("method"))
            if target is None and language in {"kotlin", "swift", "php"} and node.named_children:
                target = node.named_children[0]
            if target and not (language == "elixir" and _elixir_definition_head(node, source)):
                # Generic Rust calls have a wrapper around their function path.
                target = target.child_by_field_name("function") or target
                name = source[target.start_byte:target.end_byte].decode().replace("::", ".")
                receiver = node.child_by_field_name("receiver") if language == "ruby" else (
                    node.child_by_field_name("object") if language == "java" else (
                        node.child_by_field_name("scope") if language == "php" else None))
                if receiver is not None:
                    name = source[receiver.start_byte:receiver.end_byte].decode() + "." + name
                # Java permits dollar signs in literal identifiers. Validate a
                # substitute while keeping the exact source spelling below.
                identifier = name.replace("$", "_") if language == "java" else name
                if all(part.isidentifier() for part in identifier.split(".")):
                    result.append((name, "call", target.start_point[0] + 1))
                    if language == "rust" and "." in name:
                        result.append((name.rsplit(".", 1)[0], "attribute", target.start_point[0] + 1))
        stack.extend(reversed(node.named_children))
    return result + _unbound(passed, bound)


def symbol_position(path: str, name: str, start_line: int, end_line: int, language: str):
    """Locate the identifier token, returning LSP's UTF-16 position."""
    content = Path(path).read_text(encoding="utf-8")
    tree = syntax_tree(path, content, language)
    if tree is None:
        return None
    source = content.encode()
    stack = [tree.root_node]
    while stack:
        node = stack.pop()
        line = node.start_point[0] + 1
        if node.end_point[0] + 1 < start_line or line > end_line:
            continue
        if (node.type in {"identifier", "type_identifier", "property_identifier", "field_identifier"}
                and source[node.start_byte:node.end_byte].decode() == name):
            prefix = source[:node.start_byte].rsplit(b"\n", 1)[-1].decode()
            return line - 1, len(prefix.encode("utf-16-le")) // 2
        stack.extend(reversed(node.named_children))
    return None
