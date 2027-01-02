"""Small evidence bundles composed from one refreshed workspace."""
from __future__ import annotations

import re
from pathlib import Path

from attocode_intel.test_ranking import is_test_path


def select_definitions(service, symbol_name, file_path=None, line=None):
    root = Path(service.project_dir).resolve()
    if file_path is not None:
        path = (root / file_path).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Path must remain inside the selected repository")
        file_path = path.relative_to(root).as_posix()
    if line is not None and line < 1:
        raise ValueError("line must be a positive definition start line")
    ast = service._get_ast_service()
    if (file_path is not None and file_path not in ast._ast_cache
            and any(fi.relative_path == file_path for fi in ast._context_mgr._files)):
        ast.ensure_file_parsed(file_path)
    if file_path is not None:
        # A top-level exact name elsewhere must not hide a method in this file.
        definitions = ast.get_file_symbols(file_path)
        definitions = [d for d in definitions if d.file_path == file_path
                       and (d.qualified_name == symbol_name or d.name == symbol_name
                            or d.qualified_name.endswith(f".{symbol_name}"))]
        definitions = [d for d in definitions if line is None or d.start_line == line]
        if not definitions and ast.recover_failed_file(file_path):
            definitions = [d for d in ast.get_file_symbols(file_path)
                           if d.qualified_name == symbol_name or d.name == symbol_name
                           or d.qualified_name.endswith(f'.{symbol_name}')]
    else:
        definitions = ast.find_symbol(symbol_name, include_shadowed=line is not None)
    return [d for d in definitions if line is None or d.start_line == line]


def location(definition):
    return {key: getattr(definition, key) for key in
            ("name", "qualified_name", "kind", "file_path", "start_line", "end_line")}


def _text_matches(service, symbol_name, skip=""):
    from attocode_intel.tools.search_tools import text_matches

    return text_matches(service.project_dir, re.split(r"[^\w$-]+", symbol_name)[-1] or symbol_name, skip=skip)


def _outside_index(service, file_path):
    if file_path is None or not Path(service.project_dir, file_path).is_file():
        return False
    known = {file.relative_path for file in service._get_ast_service()._context_mgr._files}
    return Path(file_path).as_posix() not in known


def _missing_symbol(service, symbol_name, file_path):
    """Say what is known about a name without a definition at the requested place."""
    elsewhere = select_definitions(service, symbol_name) if file_path is not None else []
    if elsewhere:
        return {"defined_in": [location(d) for d in elsewhere[:5]],
                "note": "The name has no definition at this file and line. defined_in has its definitions."}
    result = {}
    if _outside_index(service, file_path):
        result["note"] = "This file is not in the index, for example because Git ignores it. Read the file. "
    if matches := _text_matches(service, symbol_name):
        result["text_matches"] = matches
        result["note"] = result.get("note", "") + "text_matches has lines with this name. They are text only, not checked."
    return result


def _no_reference(service, symbol_name, data):
    """Explain an answer with no linked reference, and add what a text search finds."""
    caveat = "No linked reference was found. This does not prove that the symbol is unused. "
    if data.get("total_reference_candidates"):
        return {"reference_caveat": caveat + "reference_candidates have the same name. Check them, or do a text search."}
    definitions = data["definitions"]
    matches = _text_matches(service, symbol_name, definitions[0]["file_path"] if definitions else "")
    if not matches:
        return {"reference_caveat": caveat + "Do a text search for the name."}
    return {"text_matches": matches, "reference_caveat": caveat + "text_matches is a text search for the name, not checked."}


def scoped_references(service, symbol_name, file_path=None, line=None):
    data = service.cross_references_data(symbol_name)
    if file_path is not None or line is not None:
        data.pop("matched_name", None)
        definitions = select_definitions(service, symbol_name, file_path, line)
        data["definitions"] = [location(d) for d in definitions]
        data["selection_unique"] = len(definitions) == 1
        if not definitions:
            data["references"] = []
            data["total_references"] = 0
            data["reference_candidates"] = []
            data["total_reference_candidates"] = 0
        elif len(definitions) == 1:
            from attocode_intel.symbol_links import classify_symbol_references
            linked, candidates = classify_symbol_references(service._get_ast_service(), definitions[0])
            data["references"] = linked
            data["total_references"] = len(linked)
            data["reference_candidates"] = candidates[:20]
            data["total_reference_candidates"] = len(candidates)
            data["reference_caveat"] = (
                "References are linked by same-file identity, explicit import bindings, or a language server. "
                "Same-name syntax matches without that evidence remain reference_candidates."
            )
    # A reader can get only the first rows, so production code comes before tests.
    data["references"] = sorted(data["references"], key=lambda r: (
        is_test_path(r["file_path"]), r["file_path"], r["line"], r["ref_kind"], r["source"], r.get("symbol", "")))
    seen = set()
    unique = []
    for ref in data["references"]:
        identity = tuple(sorted((key, str(value)) for key, value in ref.items()))
        if identity not in seen:
            seen.add(identity)
            unique.append(ref)
    data["references"] = unique
    if not unique:
        data.update(_no_reference(service, symbol_name, data))
    return data


def inspect_symbol_data(service, symbol_name, file_path=None, line=None, source_start_line=None, task_hint=None):
    definitions = select_definitions(service, symbol_name, file_path, line)
    parse_state = {}
    if file_path is not None:
        from dataclasses import asdict

        ast = service._get_ast_service()
        rel = Path(service.project_dir, file_path).resolve().relative_to(Path(service.project_dir).resolve()).as_posix()
        cached = ast._ast_cache.get(rel)
        attempt = ast._parse_recovery_attempts.get(rel)
        attempted = bool(cached and attempt and attempt[0] == cached.content_sha256)
        if cached is not None and (cached.parse_failures or attempted):
            parse_state = {'parse_state': {
                'tier': cached.parsing_tier,
                'failures': [asdict(f) for f in cached.parse_failures],
                'recovery_attempted': attempted,
                'absence_proven': False,
                'refresh': {
                    'command': 'attocode-code-intel notify',
                    'arguments': ['--project', str(Path(service.project_dir).resolve()), '--file', rel],
                    'note': 'Queues a file refresh for a running server; retry inspection after it is processed.',
                } if cached.parse_failures else None,
            }}
    if len(definitions) != 1:
        return {"status": "ambiguous" if definitions else "not_found", "symbol": symbol_name,
                **parse_state,
                "definitions": [location(d) for d in definitions[:10]],
                "total_definitions": len(definitions), "ambiguous": len(definitions) > 1,
                **({} if definitions else _missing_symbol(service, symbol_name, file_path)),
                "follow_up": {"tool": "inspect_symbol", "select": "file_path and start_line as line"}}
    definition = definitions[0]
    path = definition.file_path
    root = Path(service.project_dir).resolve()
    source_path = (root / path).resolve()
    if not source_path.is_relative_to(root):
        raise ValueError("Path must remain inside the selected repository")
    # Check file identity across reading so an outside editor cannot pair stale lines with new text.
    before = source_path.stat()
    from attocode_intel.request_context import current_request
    request = current_request.get()
    tracker = request.stores.get("freshness") if request else None
    expected = (tracker.manifest or {}).get(path) if tracker else None
    if expected is not None and expected != (before.st_mtime_ns, before.st_ctime_ns, before.st_size):
        raise ValueError("Source changed after indexing; retry inspection")
    source = source_path.read_text(encoding="utf-8", errors="replace").splitlines()
    after = source_path.stat()
    if (before.st_mtime_ns, before.st_ctime_ns, before.st_size) != (
            after.st_mtime_ns, after.st_ctime_ns, after.st_size):
        raise ValueError("Source changed during inspection; retry")
    from attocode_intel.tools.composite_tools import suggest_tests_data

    references = scoped_references(service, symbol_name, path, definition.start_line)
    imports = service.dependencies_data(path)
    linked_test_files = {ref["file_path"] for ref in references["references"]}
    tests = suggest_tests_data([path], symbol_name=definition.qualified_name, task_hint=task_hint,
                               linked_reference_files=linked_test_files)["candidates"]
    if source_start_line is not None and (isinstance(source_start_line, bool) or int(source_start_line) != source_start_line):
        raise ValueError("source_start_line must be an integer inside the selected definition")
    start = max(1, definition.start_line) if source_start_line is None else int(source_start_line)
    if not definition.start_line <= start <= min(len(source), definition.end_line):
        raise ValueError("source_start_line must be inside the selected definition")
    focused_preview = task_hint and source_start_line is None and definition.end_line - definition.start_line >= 60
    end = min(len(source), definition.end_line, start + (11 if focused_preview else 59))
    selection = {"symbol_name": definition.qualified_name, "file_path": path,
                 "line": definition.start_line}
    relationships = ([{"file_path": p, "kind": "imports"} for p in imports["imports"]]
                     + [{"file_path": p, "kind": "imported_by"} for p in imports["imported_by"]])
    result = {
        **parse_state,
        "status": "found", "definition": location(definition),
        "source": {"start_line": start, "end_line": end,
                   "text": "\n".join(source[start - 1:end]),
                   "truncated": start > definition.start_line or end < definition.end_line},
        "references": references["references"][:8], "total_references": references["total_references"],
        "reference_candidates": references.get("reference_candidates", [])[:5],
        "total_reference_candidates": references.get("total_reference_candidates", 0),
        **({"text_matches": references["text_matches"]} if "text_matches" in references else {}),
        "ambiguous": references["ambiguous"],
        "reference_caveat": references.get("reference_caveat", "Syntax references are candidates; verify source."),
        "imports": relationships[:5], "total_imports": len(relationships),
        "tests": tests[:5], "total_tests": len(tests), "absence_proven": False,
        "follow_up": {
            "references": {"tool": "cross_references", **selection},
            "imports": {"tool": "dependencies", "path": path},
            "tests": {"tool": "suggest_tests", "files": [path], "symbol_name": definition.qualified_name,
                      **({"task_hint": task_hint} if task_hint else {})},
            "source": {"file_path": path, "start_line": definition.start_line, "end_line": definition.end_line},
            "next_source": {"tool": "inspect_symbol", **selection, "source_start_line": end + 1}
                if end < definition.end_line else None,
        },
    }
    if task_hint:
        from attocode_intel.focused_evidence import source_excerpts
        result["source_excerpts"] = source_excerpts(source, definition, task_hint, preview_end=end)
        result["excerpt_selection"] = "Identifiers and executable literals ranked with enclosing syntax context; not exhaustive behavior coverage or data flow. Context ranges belong to their excerpt; cite each range separately."
    return result
