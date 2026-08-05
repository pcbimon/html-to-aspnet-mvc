#!/usr/bin/env python3
"""Static heuristic validator for converted ASP.NET MVC Razor views and controllers."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Iterable

SKIP_DIRS = {".git", ".vs", "bin", "obj", "node_modules", "packages"}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def relative(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def iter_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def detect_family(root: Path, files: list[Path]) -> str:
    csproj_text = "\n".join(read_text(p) for p in files if p.suffix.lower() == ".csproj")
    all_text = "\n".join(read_text(p) for p in files if p.suffix.lower() in {".cs", ".cshtml", ".config", ".json", ".csproj"})

    core = 0
    mvc5 = 0
    if re.search(r"<Project\s+Sdk=[\"'][^\"']*(?:Microsoft\.NET\.Sdk\.Web|Microsoft\.NET\.Sdk)[^\"']*[\"']", csproj_text, re.I):
        core += 3
    if re.search(r"<TargetFramework>\s*net(?:coreapp)?\d", csproj_text, re.I):
        core += 2
    if re.search(r"AddControllersWithViews|MapControllerRoute|Microsoft\.AspNetCore\.Mvc", all_text):
        core += 3

    if re.search(r"<TargetFrameworkVersion>\s*v\d", csproj_text, re.I):
        mvc5 += 3
    if re.search(r"System\.Web\.Mvc|Microsoft\.AspNet\.Mvc|RouteTable\.Routes|App_Start[\\/]RouteConfig", all_text, re.I):
        mvc5 += 3
    if re.search(r"@(?:Scripts|Styles)\.Render\(", all_text):
        mvc5 += 1

    if core > mvc5 and core >= 3:
        return "core"
    if mvc5 > core and mvc5 >= 3:
        return "mvc5"
    return "unknown"


def issue(issues: list[dict[str, str]], severity: str, file_name: str, message: str) -> None:
    issues.append({"severity": severity, "file": file_name, "message": message})


def strip_razor_comments(text: str) -> str:
    return re.sub(r"@\*.*?\*@", "", text, flags=re.S)


def validate_view(path: Path, root: Path, family: str, issues: list[dict[str, str]]) -> None:
    text = strip_razor_comments(read_text(path))
    file_name = relative(path, root)
    lower_name = path.name.lower()

    model_declarations = re.findall(r"(?m)^\s*@model\s+[^\r\n]+", text)
    if len(model_declarations) > 1:
        issue(issues, "error", file_name, "Multiple @model declarations detected in one Razor view.")

    is_layout = lower_name.startswith("_layout")
    is_view_start = lower_name == "_viewstart.cshtml"
    if not is_layout and not is_view_start and re.search(r"<(?:html|head|body)\b", text, re.I):
        issue(issues, "warning", file_name, "Document-level html/head/body markup appears in a non-layout view.")

    ids = re.findall(r"\bid\s*=\s*[\"']([^\"'@]+)[\"']", text, re.I)
    duplicates = sorted({value for value in ids if ids.count(value) > 1})
    for value in duplicates:
        issue(issues, "warning", file_name, f"Duplicate literal HTML id in this view: {value}")

    if re.search(r"@Html\.Raw\s*\(", text):
        issue(issues, "warning", file_name, "Html.Raw detected; confirm content is serializer-produced or sanitized by an established policy.")

    if re.search(r"(?:var|let|const)\s+\w+\s*=\s*[\"'][^\"']*@(?:Model|ViewBag|ViewData)", text):
        issue(issues, "warning", file_name, "Razor value interpolated directly into JavaScript string; use safe JSON serialization.")

    if re.search(r"target\s*=\s*[\"']_blank[\"']", text, re.I) and not re.search(r"rel\s*=\s*[\"'][^\"']*(?:noopener|noreferrer)", text, re.I):
        issue(issues, "info", file_name, "A target=_blank link may need rel=noopener or noreferrer.")

    if family == "mvc5":
        if re.search(r"\basp-(?:controller|action|area|route|for|validation-for|validation-summary|append-version)\s*=", text):
            issue(issues, "error", file_name, "ASP.NET Core Tag Helper attributes detected in an MVC 5 project.")
        if re.search(r"<partial\s+name=|<environment\b", text, re.I):
            issue(issues, "error", file_name, "ASP.NET Core-only Razor elements detected in an MVC 5 project.")
    elif family == "core":
        if re.search(r"@(?:Scripts|Styles)\.Render\s*\(", text):
            issue(issues, "error", file_name, "MVC 5 System.Web.Optimization bundle helper detected in ASP.NET Core MVC.")

    post_form_patterns = [
        r"<form\b[^>]*\bmethod\s*=\s*[\"']?post\b[^>]*>",
        r"@using\s*\(\s*Html\.BeginForm\([^)]*FormMethod\.Post",
        r"@using\s*\(\s*Html\.BeginForm\(",
    ]
    has_post_form = any(re.search(pattern, text, re.I | re.S) for pattern in post_form_patterns)
    if has_post_form:
        has_explicit_token = bool(re.search(r"@Html\.AntiForgeryToken\s*\(", text))
        core_form_helper = bool(re.search(r"<form\b[^>]*\basp-(?:action|controller|route)\s*=", text, re.I | re.S))
        antiforgery_disabled = bool(re.search(r"\basp-antiforgery\s*=\s*[\"']false[\"']", text, re.I))

        if antiforgery_disabled:
            issue(issues, "error", file_name, "POST form explicitly disables antiforgery generation.")
        elif family == "mvc5" and not has_explicit_token:
            issue(issues, "warning", file_name, "POST form has no visible @Html.AntiForgeryToken().")
        elif family == "core" and not (has_explicit_token or core_form_helper):
            issue(issues, "warning", file_name, "POST form has no visible antiforgery token or Form Tag Helper route attribute.")
        elif family == "unknown" and not (has_explicit_token or core_form_helper):
            issue(issues, "warning", file_name, "POST form has no visible antiforgery mechanism.")

    if re.search(r"<(?:script|link)\b[^>]*(?:src|href)\s*=\s*[\"'](?:Scripts|Content|css|js)/", text, re.I):
        issue(issues, "info", file_name, "Relative asset path may fail under nested routes, areas, a virtual directory, or a path base.")

    if path.name.startswith("_") and re.search(r"<(?:script|link)\b", text, re.I):
        issue(issues, "info", file_name, "Partial-like view includes script/link assets; confirm they are not duplicated per render.")


def validate_controller(path: Path, root: Path, issues: list[dict[str, str]]) -> None:
    text = read_text(path)
    file_name = relative(path, root)

    post_actions = re.finditer(
        r"(?P<attrs>(?:\s*\[[^\]]+\]\s*)+)"
        r"(?:public|protected|internal)\s+(?:async\s+)?(?:Task<[^>]+>|ActionResult|IActionResult|JsonResult|Task\s*)\s+"
        r"(?P<name>\w+)\s*\(",
        text,
        re.S,
    )
    for match in post_actions:
        attrs = match.group("attrs")
        action_name = match.group("name")
        if re.search(r"\[HttpPost\b", attrs) and not re.search(r"\[(?:ValidateAntiForgeryToken|AutoValidateAntiforgeryToken)\b", attrs):
            issue(issues, "info", file_name, f"POST action {action_name} has no method-level antiforgery attribute; confirm global enforcement exists.")

    if re.search(r"return\s+(?:Redirect|RedirectPermanent)\s*\(\s*returnUrl\s*\)", text):
        issue(issues, "warning", file_name, "Direct redirect to returnUrl detected; confirm it is validated as a local URL.")

    if re.search(r"(?:SqlCommand|ExecuteSqlCommand|FromSqlRaw|ExecuteSqlRaw)\s*\([^\n;]*\+", text):
        issue(issues, "error", file_name, "Possible string-concatenated SQL command detected.")

    if re.search(r"\[HttpGet\b[^\]]*\][\s\S]{0,300}\b(?:Delete|Approve|Publish|Update|Create)\w*\s*\(", text, re.I):
        issue(issues, "info", file_name, "A GET action name suggests a possible state-changing operation; verify it is read-only.")


def validate(root: Path, forced_family: str) -> dict[str, Any]:
    files = list(iter_files(root))
    family = forced_family if forced_family != "auto" else detect_family(root, files)
    issues: list[dict[str, str]] = []

    view_files = [p for p in files if p.suffix.lower() == ".cshtml"]
    controller_files = [p for p in files if p.suffix.lower() == ".cs" and p.name.endswith("Controller.cs")]

    if family == "unknown":
        issue(issues, "info", "*", "MVC family could not be classified confidently; family-specific checks are limited.")

    for path in view_files:
        validate_view(path, root, family, issues)
    for path in controller_files:
        validate_controller(path, root, issues)

    return {
        "root": str(root),
        "mvcFamily": family,
        "razorViews": len(view_files),
        "controllers": len(controller_files),
        "issues": issues,
        "summary": {
            "errors": sum(1 for item in issues if item["severity"] == "error"),
            "warnings": sum(1 for item in issues if item["severity"] == "warning"),
            "info": sum(1 for item in issues if item["severity"] == "info"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--family", choices=("auto", "mvc5", "core"), default="auto")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if not args.project.is_dir():
        parser.error(f"Project folder does not exist: {args.project}")

    report = validate(args.project, args.family)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 1 if report["summary"]["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
