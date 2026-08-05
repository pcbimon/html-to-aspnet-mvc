# ASP.NET MVC Conversion Rules

## Contents

1. Preflight decision matrix
2. MVC family detection
3. Conversion modes
4. Razor composition choices
5. ViewModel and controller rules
6. Layout, partial, and component rules
7. Dependency and path rules
8. Frontend classification
9. High-impact decisions

## 1. Preflight decision matrix

Collect source, target, dependency, route, risk, and toolchain inventories before editing. Findings visible in files are facts; do not ask the user to supply them.

| Concern | Default |
|---|---|
| Rendering | Semantic HTML plus minimal Razor |
| Page shell | Existing layout |
| Repeated shared UI | Partial view |
| Component with its own server data/logic | ASP.NET Core View Component; existing MVC 5 pattern otherwise |
| Input binding | Dedicated input/ViewModel |
| POST handling | Antiforgery, ModelState, PRG after success |
| JavaScript selectors | Classes and `data-*` first |
| CSS/JS | Reuse compatible dependencies; page-specific files |
| Data access | Existing architecture; TODO at unknown boundary |
| Routing | Existing route style and areas |
| Responsive | Preserve source and adapt to target layout |
| Accessibility | Hybrid remediation; WCAG AA target |
| Security | Security-aware; never invent policy |
| Reporting | Markdown every time; JSON for batch/automation |
| Localization | Do not touch |

## 2. MVC family detection

### ASP.NET MVC 5 on .NET Framework

Common indicators:

- Non-SDK `.csproj` with `<TargetFrameworkVersion>`.
- References/packages for `System.Web.Mvc`, `Microsoft.AspNet.Mvc`, `Microsoft.AspNet.Razor`, or `Microsoft.AspNet.WebPages`.
- `Global.asax`, `App_Start/RouteConfig.cs`, `App_Start/BundleConfig.cs`, `packages.config`.
- `Views/web.config` containing Razor host namespaces.
- `@Html.ActionLink`, `@Html.BeginForm`, `@Scripts.Render`, or `@Styles.Render`.

Build with the existing script or Visual Studio/Build Tools MSBuild. Do not assume `dotnet build` can build it correctly.

### ASP.NET Core MVC

Common indicators:

- SDK-style project such as `Microsoft.NET.Sdk.Web`.
- `<TargetFramework>netX.Y</TargetFramework>`.
- `Program.cs`, optional `Startup.cs`, `appsettings.json`, `Properties/launchSettings.json`.
- `Microsoft.AspNetCore.Mvc` namespaces, `AddControllersWithViews`, `MapControllerRoute`, Tag Helpers, `_ViewImports.cshtml`.

Build with the existing script or `dotnet build` when safe.

### Ambiguous or mixed projects

Use project references, startup code, Razor imports, and routing together. Do not classify from one filename alone. If both families exist in a solution, identify the exact target project and do not mix conventions.

## 3. Conversion modes

- **Create view:** Add a new view and only the minimum controller/ViewModel integration required.
- **Replace view UI:** Preserve `@model`, route expectations, field names, validation, scripts, and server behavior unless intentionally remapped.
- **Merge section:** Patch the requested region without replacing unrelated markup.
- **Create partial/component:** Extract meaningful reuse with a clear model contract.
- **Batch:** Inventory pages, routes, shared layout/components, and dependencies; convert in phases.

## 4. Razor composition choices

| Source or need | Preferred result |
|---|---|
| Static layout and content | Semantic HTML |
| Application route | URL helper or Tag Helper matching project family |
| Repeated list/cards | Typed `foreach` or existing template convention |
| Conditional display | Minimal Razor conditional; authorization still enforced server-side |
| Shared presentational fragment | Partial view |
| Shared fragment with independent server data/logic | View Component in Core; existing project pattern in MVC 5 |
| Page-specific form | Strongly typed ViewModel |
| Repeated form rows | Editor template or partial when it improves binding clarity |
| Page scripts/styles | Existing named sections or asset convention |

Avoid service calls from views. Avoid dynamic/ViewBag data when the project consistently uses strong typing. Do not convert every static element into a helper or Tag Helper.

## 5. ViewModel and controller rules

- Treat mockup content as design evidence, not a database contract.
- Keep domain entities out of input binding when overposting is possible.
- Prefer one page-focused ViewModel containing display and input needs.
- Repopulate options and other transient data when returning an invalid form.
- Keep GET actions side-effect free.
- Use Post/Redirect/Get after successful mutations.
- Reuse service, mapper, DI, logging, exception, and async conventions.
- In ASP.NET Core, preserve cancellation-token usage when present.
- In MVC 5, preserve action filters and dependency resolver patterns.
- Never invent repositories, SQL, roles, claims, or policies.

## 6. Layout, partial, and component rules

- Detect `_ViewStart.cshtml`, layouts, nested layouts, areas, and sections.
- Do not copy document-level tags into an ordinary view.
- Reuse existing header/navigation/footer when they satisfy the source role.
- Propose, but do not silently apply, layout-wide changes.
- Create a partial only for meaningful reuse or complexity reduction, not every visual wrapper.
- Keep partial contracts typed where practical.
- Use View Components for independent Core MVC components that need server logic/data.
- Do not introduce MVC 5 child actions into a project that does not already use them.
- Load shared assets once, not from each partial instance.

## 7. Dependency and path rules

- Compare versions before importing Bootstrap, jQuery, validation, icon sets, or plugins.
- Preserve load order.
- MVC 5: follow `BundleConfig`, `Scripts.Render`, `Styles.Render`, and existing virtual paths.
- ASP.NET Core: follow `wwwroot`, static web assets, environment Tag Helpers, LibMan/npm/build pipeline, and `asp-append-version` conventions.
- Resolve paths safely for areas, nested routes, virtual directories, and path bases.
- CSS URLs remain relative to the CSS file.
- Scope imported global selectors to a page wrapper.
- Rename conflicting source files meaningfully and update every reference.
- Preserve CDN/local policy and report external dependencies.

## 8. Frontend classification

- **HTML/CSS/vanilla JavaScript:** Convert directly.
- **Bootstrap:** Detect version; preserve or adapt to the compatible version already present.
- **jQuery plugins:** Verify load order, markup API, validation integration, and idempotent initialization.
- **Compiled Tailwind:** Preserve generated CSS; verify required utilities exist.
- **Tailwind source pipeline:** Use only when already present; update content globs for `.cshtml` if needed and authorized.
- **Design-tool export:** Remove redundant wrappers or inline duplication only when visual fidelity remains testable.
- **React/Vue/Angular:** Require source to rewrite. Consider embedding/hosting the existing client app when appropriate. Do not reverse-engineer minified bundles.

## 9. High-impact decisions

Require explicit direction before:

- Changing shared layout, startup, routing, global configuration, or global assets.
- Adding/upgrading packages or frontend build pipelines.
- Replacing authentication or authorization mechanisms.
- Implementing upload/storage policy.
- Implementing delete, approve, sensitive export, financial, or personal-data workflows.
- Replacing existing service contracts or business logic.
- Migrating between MVC 5 and ASP.NET Core.
