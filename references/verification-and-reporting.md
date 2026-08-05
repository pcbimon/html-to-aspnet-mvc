# Verification and Reporting

## Contents

1. Verification pipeline
2. Build toolchain
3. Runtime and visual checks
4. Static validation checklist
5. Report template
6. Batch manifest

## 1. Verification pipeline

Run the deepest supported level and report unrun levels honestly.

1. **Inspection:** MVC family, target framework, routes, layouts, dependencies, Git, and baseline.
2. **Static:** Razor structure, model declaration, forms, antiforgery, routes, helpers/Tag Helpers, IDs, assets, controller/action references, and security heuristics.
3. **Build:** existing build script; Visual Studio MSBuild for MVC 5; `dotnet build` for ASP.NET Core when appropriate.
4. **Runtime:** existing IIS Express/IIS/Kestrel setup; HTTP, browser-console, route, form, validation, and static-asset smoke checks.
5. **Visual:** compare source and target at 1440x900, 768x1024, and 390x844.

Capture a baseline build before editing when practical and distinguish pre-existing failures from conversion-introduced failures.

## 2. Build toolchain

### MVC 5

Use the existing build script when present. Otherwise locate Visual Studio or Build Tools MSBuild, commonly through `vswhere.exe`. Do not assume a classic .NET Framework web project will build correctly with `dotnet build`.

### ASP.NET Core MVC

Use the existing build script or the repository's pinned SDK/tooling. Run `dotnet --info` and inspect `global.json` when relevant before `dotnet build`.

Do not:

- Upgrade packages or SDK targets.
- Change NuGet sources or credentials.
- Modify global execution policy.
- Change authentication, certificates, ports, launch profiles, or environment configuration merely to run a test.
- Deploy or publish.

If dependencies are unavailable, report the blocker and continue static verification.

## 3. Runtime and visual checks

Runtime checks:

- Route returns successfully or produces the expected authentication redirect.
- Layout and view compose without Razor/runtime errors.
- CSS, JavaScript, fonts, and images load without new errors.
- Links and forms generate the intended area/controller/action/route.
- Invalid submissions show server validation and preserve entered data.
- Valid state-changing submissions follow intended redirect/result behavior.
- Antiforgery failure is not bypassed.
- Browser console contains no new conversion-related exceptions.
- Dynamic fragments and widgets reinitialize correctly.

Visual checks:

- Layout, spacing, typography, color, sizing, and alignment.
- Real layout constraints from header, sidebar, and content width.
- Card/grid behavior at each viewport.
- Overflow, tables, modals, dropdowns, sticky/fixed elements, and z-index.
- Validation layout, focus visibility, keyboard flow, and touch targets.

Do not call the result pixel-perfect without an actual comparison.

## 4. Static validation checklist

- MVC family and conventions are not mixed.
- Ordinary views do not duplicate `<html>`, `<head>`, or `<body>` unless intentionally layout-less.
- `@model` is singular and compatible with view usage.
- Layout and named sections exist and match project conventions.
- Partial/View Component contracts are typed and assets are not duplicated per instance.
- Repeated markup does not create duplicate static IDs.
- POST forms use antiforgery according to project convention.
- POST actions validate `ModelState` and do not expose broad domain binding.
- Invalid-form returns rebuild transient option data.
- GET actions do not obviously mutate state.
- Routes and area values are correct.
- Helpers/Tag Helpers belong to the detected MVC family.
- Asset paths work with nested routes, areas, virtual directories, or path bases.
- Existing Bootstrap/jQuery/validation libraries are not loaded twice.
- Imported global CSS is scoped or intentionally shared.
- No obvious unsafe raw output, JavaScript interpolation, string-built SQL, open redirect, secret disclosure, or disabled protection.
- No localization resources/configuration were modified unless explicitly requested.

Use `scripts/validate_aspnet_mvc_conversion.py` as a fast heuristic. It does not replace compilation, runtime testing, security review, or accessibility testing.

## 5. Report template

```markdown
# HTML to ASP.NET MVC Conversion Report

## Summary
- Source:
- Target project:
- Mode:
- MVC family:
- Target framework:
- Area/controller/action/view:
- Layout:

## Files Created

## Files Modified

## Files Skipped

## Conflicts and Unchanged High-Impact Files

## Conversion Decisions
- Razor composition:
- ViewModel and binding:
- Form/antiforgery/validation:
- Routing:
- Shared components:
- Responsive strategy:
- Accessibility changes:
- Security boundaries:

## Mapping
| Source page/ID | Target route/view/ID | Notes |
|---|---|---|

## Dependency Decisions
| Dependency | Source version | Project version | Decision |
|---|---|---|---|

## Verification
| Level | Status | Evidence or limitation |
|---|---|---|
| Inspection | | |
| Static | | |
| Build | | |
| Runtime | | |
| Visual | | |

## Existing Versus New Failures

## Placeholder or Sample Content Detected

## Remaining Work and Developer Handoff
- [ ]
```

Never include secrets, credentials, connection-string values, tokens, private feed details, cookies, claims, or personal runtime data.

## 6. Batch manifest

For batch or automation work, create JSON containing:

- Conversion mode and timestamp.
- MVC family and framework.
- Source-to-target page/route mapping.
- Created, modified, skipped, and conflicted files.
- Per-page status.
- Shared layouts, partials, components, and assets.
- Verification status per page and whole project.
- Remaining decisions and TODO counts.

Do not store secrets or full environment configuration.
