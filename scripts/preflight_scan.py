#!/usr/bin/env python3
"""Heuristic preflight inventory for HTML-to-ASP.NET-MVC conversion."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import zipfile
from pathlib import Path
from typing import Any, Iterable

SKIP_DIRS = {".git", ".vs", "bin", "obj", "node_modules", "packages"}
TEXT_EXTENSIONS = {
    ".html", ".htm", ".cshtml", ".cs", ".csproj", ".config", ".json",
    ".js", ".css", ".xml", ".props", ".targets", ".sln", ".csproj.user",
}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def iter_project_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def git_status(project: Path) -> dict[str, Any]:
    current = project.resolve()
    git_root: Path | None = None
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            git_root = candidate
            break
    if git_root is None:
        return {"present": False, "changes": []}

    try:
        result = subprocess.run(
            ["git", "status", "--short"],
            cwd=git_root,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
        return {
            "present": True,
            "root": str(git_root),
            "changes": [line for line in result.stdout.splitlines() if line.strip()],
            "error": result.stderr.strip() or None,
        }
    except (OSError, subprocess.SubprocessError) as exc:
        return {"present": True, "root": str(git_root), "changes": [], "error": str(exc)}


def source_documents(source: Path) -> tuple[list[str], list[str], int]:
    names: list[str] = []
    texts: list[str] = []
    total = 0

    if source.is_file() and source.suffix.lower() == ".zip":
        with zipfile.ZipFile(source) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                total += 1
                suffix = Path(info.filename).suffix.lower()
                if suffix not in {".html", ".htm"}:
                    continue
                names.append(info.filename)
                try:
                    texts.append(archive.read(info).decode("utf-8", errors="replace"))
                except (KeyError, OSError, RuntimeError):
                    texts.append("")
        return names, texts, total

    files = [source] if source.is_file() else [p for p in source.rglob("*") if p.is_file()]
    total = len(files)
    html_files = [p for p in files if p.suffix.lower() in {".html", ".htm"}]
    return [str(p) for p in html_files], [read_text(p) for p in html_files], total


def scan_source(source: Path) -> dict[str, Any]:
    names, texts, total = source_documents(source)
    combined = "\n".join(texts)

    frameworks: list[str] = []
    checks = {
        "bootstrap": r"bootstrap(?:\.min)?\.(?:css|js)|data-bs-toggle|data-toggle",
        "jquery": r"jquery(?:[-.][\w.]+)?(?:\.min)?\.js|\$\(",
        "tailwind": r"tailwindcss|\b(?:grid-cols-|sm:|md:|lg:|xl:|2xl:)",
        "react": r"react(?:\.production)?(?:\.min)?\.js|id=[\"']root[\"']",
        "vue": r"vue(?:\.global)?(?:\.prod)?\.js|id=[\"']app[\"']",
        "angular": r"angular(?:\.min)?\.js|<app-root",
        "htmx": r"htmx(?:\.min)?\.js|\bhx-(?:get|post|target|swap)=",
    }
    for name, pattern in checks.items():
        if re.search(pattern, combined, re.I):
            frameworks.append(name)

    return {
        "path": str(source),
        "archive": source.is_file() and source.suffix.lower() == ".zip",
        "htmlFiles": names,
        "fileCount": total,
        "frameworkSignals": frameworks,
        "formCount": len(re.findall(r"<form\b", combined, re.I)),
        "postFormCount": len(re.findall(r"<form\b[^>]*\bmethod=[\"']?post\b", combined, re.I)),
        "scriptCount": len(re.findall(r"<script\b", combined, re.I)),
        "stylesheetCount": len(re.findall(r"<link\b[^>]*rel=[\"']stylesheet", combined, re.I)),
        "repeatedIdCandidates": sorted(
            value for value in set(re.findall(r"\bid=[\"']([^\"']+)[\"']", combined, re.I))
            if len(re.findall(rf"\bid=[\"']{re.escape(value)}[\"']", combined, re.I)) > 1
        )[:50],
        "possiblePlaceholderContent": sorted(set(re.findall(
            r"\b(?:Lorem ipsum|John Doe|Jane Doe|example@example\.com|123 Main St)\b",
            combined,
            re.I,
        ))),
    }


def parse_project_family(csproj_text: str, all_text: str) -> str:
    core_score = 0
    mvc5_score = 0

    if re.search(r"<Project\s+Sdk=[\"'][^\"']*(?:Microsoft\.NET\.Sdk\.Web|Microsoft\.NET\.Sdk)[^\"']*[\"']", csproj_text, re.I):
        core_score += 3
    if re.search(r"<TargetFramework>\s*net(?:coreapp)?\d", csproj_text, re.I):
        core_score += 2
    if re.search(r"\bAddControllersWithViews\b|\bMapControllerRoute\b|Microsoft\.AspNetCore\.Mvc", all_text):
        core_score += 3

    if re.search(r"<TargetFrameworkVersion>\s*v\d", csproj_text, re.I):
        mvc5_score += 3
    if re.search(r"System\.Web\.Mvc|Microsoft\.AspNet\.Mvc|App_Start[\\/]RouteConfig|RouteTable\.Routes", all_text, re.I):
        mvc5_score += 3
    if re.search(r"@(?:Scripts|Styles)\.Render\(|@Html\.ActionLink\(", all_text):
        mvc5_score += 1

    if core_score > mvc5_score and core_score >= 3:
        return "aspnet-core-mvc"
    if mvc5_score > core_score and mvc5_score >= 3:
        return "aspnet-mvc-5"
    if core_score == mvc5_score and core_score >= 3:
        return "mixed-or-ambiguous"
    return "unknown"


def scan_project(project: Path) -> dict[str, Any]:
    files = list(iter_project_files(project))
    by_name = {p.name.lower(): str(p) for p in files}
    by_suffix: dict[str, list[str]] = {}
    for path in files:
        by_suffix.setdefault(path.suffix.lower(), []).append(str(path))

    csproj_files = [Path(p) for p in by_suffix.get(".csproj", [])]
    csproj_text = "\n".join(read_text(p) for p in csproj_files)
    text_files = [p for p in files if p.suffix.lower() in TEXT_EXTENSIONS]
    all_text = "\n".join(read_text(p) for p in text_files)
    razor_files = [p for p in files if p.suffix.lower() == ".cshtml"]
    razor_text = "\n".join(read_text(p) for p in razor_files)
    code_text = "\n".join(read_text(p) for p in files if p.suffix.lower() == ".cs")

    family = parse_project_family(csproj_text, all_text)

    target_frameworks = re.findall(r"<TargetFramework(?:s|Version)?>\s*([^<]+)</TargetFramework(?:s|Version)?>", csproj_text, re.I)
    target_frameworks = [value.strip() for value in target_frameworks]

    layouts = [str(p) for p in razor_files if p.name.lower().startswith("_layout")]
    partials = [str(p) for p in razor_files if p.name.startswith("_") and p not in {Path(x) for x in layouts}]
    controllers = [str(p) for p in files if p.suffix.lower() == ".cs" and p.name.endswith("Controller.cs")]
    areas = sorted({str(p.parent) for p in files if "Areas" in p.parts or "areas" in p.parts})

    frontend_text = "\n".join(read_text(p) for p in files if p.suffix.lower() in {".css", ".js", ".cshtml", ".json", ".config"})

    return {
        "path": str(project),
        "mvcFamily": family,
        "targetFrameworks": target_frameworks,
        "solutionFiles": by_suffix.get(".sln", []),
        "projectFiles": by_suffix.get(".csproj", []),
        "sdkStyle": bool(re.search(r"<Project\s+Sdk=", csproj_text, re.I)),
        "programCs": by_name.get("program.cs"),
        "startupCs": by_name.get("startup.cs"),
        "globalAsax": by_name.get("global.asax"),
        "routeConfigFiles": [str(p) for p in files if p.name.lower() == "routeconfig.cs"],
        "bundleConfigFiles": [str(p) for p in files if p.name.lower() == "bundleconfig.cs"],
        "viewStartFiles": [str(p) for p in razor_files if p.name.lower() == "_viewstart.cshtml"],
        "viewImportsFiles": [str(p) for p in razor_files if p.name.lower() == "_viewimports.cshtml"],
        "layoutFiles": layouts,
        "partialViewCount": len(partials),
        "razorViewCount": len(razor_files),
        "controllerCount": len(controllers),
        "controllers": controllers,
        "areaPaths": areas[:100],
        "routingSignals": {
            "routeConfig": bool(re.search(r"RouteTable\.Routes|MapRoute\(", code_text)),
            "attributeRouting": bool(re.search(r"\[(?:Route|RoutePrefix|Area)\b", code_text)),
            "endpointRouting": bool(re.search(r"MapControllerRoute|MapAreaControllerRoute|UseEndpoints", code_text)),
        },
        "razorSignals": {
            "tagHelpers": bool(re.search(r"@addTagHelper|\basp-(?:controller|action|route|for|validation-for)=", razor_text)),
            "mvc5Bundles": bool(re.search(r"@(?:Scripts|Styles)\.Render\(", razor_text)),
            "htmlHelpers": bool(re.search(r"@Html\.(?:BeginForm|ActionLink|TextBoxFor|EditorFor|Partial)\(", razor_text)),
            "viewComponents": bool(re.search(r"Component\.InvokeAsync|class\s+\w+ViewComponent\b", all_text)),
        },
        "frontendSignals": {
            "bootstrap": bool(re.search(r"bootstrap(?:\.min)?\.(?:css|js)|\"bootstrap\"\s*:", frontend_text, re.I)),
            "jquery": bool(re.search(r"jquery(?:[-.][\w.]+)?(?:\.min)?\.js|\"jquery\"\s*:", frontend_text, re.I)),
            "jqueryValidation": bool(re.search(r"jquery\.validate|jqueryval|_ValidationScriptsPartial", frontend_text, re.I)),
            "tailwind": bool(re.search(r"tailwindcss|\b(?:grid-cols-|sm:|md:|lg:|xl:|2xl:)", frontend_text, re.I)),
            "htmx": bool(re.search(r"htmx(?:\.min)?\.js|\bhx-(?:get|post|target|swap)=", frontend_text, re.I)),
            "npm": "package.json" in by_name,
            "libman": "libman.json" in by_name,
            "bundling": bool(re.search(r"BundleConfig|ScriptBundle|StyleBundle", all_text)),
        },
        "architectureSignals": {
            "dependencyInjection": bool(re.search(r"AddScoped<|AddTransient<|AddSingleton<|IDependencyResolver|DependencyResolver\.SetResolver", code_text)),
            "entityFrameworkCore": bool(re.search(r"Microsoft\.EntityFrameworkCore|DbContextOptions", all_text)),
            "entityFramework6": bool(re.search(r"EntityFramework, Version=6|System\.Data\.Entity|DbContext\b", all_text)),
            "authorization": bool(re.search(r"\[Authorize\b|AddAuthorization\(|RequireAuthorization\(", code_text)),
            "antiforgery": bool(re.search(r"ValidateAntiForgeryToken|AutoValidateAntiforgeryToken|AntiForgeryToken\(", all_text)),
            "viewModels": bool(re.search(r"class\s+\w+(?:ViewModel|InputModel)\b", code_text)),
        },
        "buildFiles": [
            str(p) for p in files
            if p.name.lower() in {
                "build.ps1", "build.cmd", "build.bat", "build.sh", "jenkinsfile",
                "azure-pipelines.yml", "github-actions.yml", "global.json", "dockerfile",
            }
        ],
        "git": git_status(project),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if not args.source.exists():
        parser.error(f"Source does not exist: {args.source}")
    if not args.project.is_dir():
        parser.error(f"Project folder does not exist: {args.project}")

    report = {"source": scan_source(args.source), "project": scan_project(args.project)}
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
