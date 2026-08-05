---
name: html-to-aspnet-mvc
description: Convert one or more designed HTML pages, extracted website folders, or ZIP-based UI templates into maintainable ASP.NET MVC Razor views inside an existing project. Use for classic ASP.NET MVC 5 on .NET Framework or ASP.NET Core MVC; creating or updating .cshtml views, layouts, partials, controllers, view models, routes, bundles, and page assets; integrating Bootstrap, jQuery, compiled Tailwind, or vanilla JavaScript; preserving responsive and accessible behavior; and verifying the result through static checks, build, runtime smoke tests, visual comparison, and conversion reports.
---

# HTML to ASP.NET MVC

## Objective

Convert designed HTML into project-compatible ASP.NET MVC code while preserving visual fidelity, existing architecture, JavaScript behavior, responsive behavior, accessibility, model binding, validation, authorization boundaries, and security controls. Work inside the existing project rather than generating an isolated demo unless explicitly requested.

Support both:

- ASP.NET MVC 5 on .NET Framework with `System.Web.Mvc`, `Global.asax`, `App_Start`, `RouteConfig`, `BundleConfig`, and Razor views.
- ASP.NET Core MVC with SDK-style projects, `Program.cs` or `Startup.cs`, endpoint routing, Tag Helpers, static web assets, and Razor views.

Detect the MVC family from project files. Never mix MVC 5 and ASP.NET Core conventions in the same project.

Keep skill-facing reports, code comments, and new identifiers in English unless the project has a stable alternative convention. Preserve source UI copy exactly. Do not add localization or modify resource, culture, date, or translation infrastructure unless requested.

## Required Inputs

Obtain or locate:

1. Source HTML: a standalone file or website folder/ZIP.
2. Target ASP.NET MVC project folder.
3. Conversion mode: create view, replace view UI, merge section, create partial/component, or batch conversion.
4. Target route/controller/action/view path or a clear naming instruction.

Do not ask for facts discoverable in source or project files. Inspect first, then ask only about unresolved high-impact decisions.

## Core Workflow

### 1. Run a read-only preflight

Inspect the source and target before editing. Use `scripts/preflight_scan.py` when practical.

Determine:

- MVC 5 versus ASP.NET Core MVC and exact target framework.
- Solution/project structure, SDK style, project references, package references, nullable/implicit-using conventions, and C# language style.
- Existing `Controllers`, `Views`, `Areas`, layouts, `_ViewStart.cshtml`, `_ViewImports.cshtml`, shared partials, View Components, editor/display templates, and conventions.
- Routing style: conventional, attribute, area, endpoint routing, or a mix.
- Existing Bootstrap, jQuery, validation libraries, compiled Tailwind, plugins, bundling/minification, LibMan, npm/Vite/Webpack, import maps, and static asset conventions.
- Existing dependency injection, services, repositories, Entity Framework, APIs, authentication, authorization, antiforgery, validation, logging, error handling, and exception filters/middleware.
- Git status, uncommitted files, build scripts, launch settings, IIS Express/Kestrel configuration, and available toolchain.
- Source forms, repeated components, dynamic regions, destructive actions, file operations, external actions, placeholder data, and hidden assumptions.

Produce a concise preflight summary and proposed file plan. Read `references/conversion-rules.md` for the detailed decision matrix.

### 2. Ask only risk-based questions

Always resolve the mode, target path/route, and whether an existing target may be replaced.

Ask before changes that would:

- Modify shared layouts, `_ViewStart.cshtml`, `_ViewImports.cshtml`, `web.config`, `Global.asax`, `RouteConfig`, `BundleConfig`, `Program.cs`, `Startup.cs`, global middleware, authentication, authorization, global CSS/JavaScript, package references, or frontend build pipelines.
- Introduce upload handling, delete/approve/workflow actions, sensitive exports/downloads, personal data, financial actions, or a new service/data contract.
- Replace existing controller/business logic or resolve an architectural conflict that cannot be patched safely.

Use project conventions for ordinary decisions. Do not repeatedly ask about Razor syntax, partial selection, responsive behavior, accessibility, naming, security, or verification.

### 3. Protect the project

Prefer targeted patches. Never replace an entire existing controller, view, layout, or configuration file when a focused edit is sufficient.

If Git is present:

- Inspect status and diff before editing.
- Preserve all existing user changes.
- Never commit, push, reset, checkout, clean, stash, or discard changes unless explicitly instructed.

If Git is absent, back up modified existing files under a timestamped `.html-to-aspnet-mvc-backup/` folder outside deployable output and static asset folders.

Treat shared layouts, routing, startup/configuration, authentication, global assets, package files, existing controllers with business logic, and custom project-file sections as high-impact. Show proposed edits before applying them.

### 4. Map HTML into Razor composition

Preserve semantic HTML for presentation. Add Razor only where server rendering, model data, routing, validation, authorization-aware UI, or reusable composition requires it.

Default mappings:

- Whole-page shell: existing `_Layout.cshtml` whenever compatible.
- Repeated shared markup: partial view.
- Reusable server-rendered component with its own data retrieval/logic: View Component in ASP.NET Core; child action only when already established in MVC 5.
- Strongly typed page data: dedicated ViewModel rather than domain entities when the UI shape differs.
- Repeated items: `foreach` over a typed collection or an existing display/editor template.
- Static link: normal anchor; application route: MVC URL helper or Tag Helper according to project family.
- Static image/script/style path: project-standard asset helper or root-relative convention.
- Page-specific title, metadata, styles, and scripts: existing sections and layout conventions.

Do not create a new layout when the existing layout can host the design. Do not copy `<html>`, `<head>`, or `<body>` into ordinary views. Preserve source classes and DOM structure where practical. Record source-to-target ID and route mappings.

### 5. Convert forms with model binding and validation

Read `references/razor-forms-and-javascript.md` before implementing nontrivial forms.

Use a strongly typed ViewModel for form input. Bind only intended properties.

For POST forms:

- Include antiforgery protection using the project-family convention.
- Validate `ModelState` and return the same view with validation errors when invalid.
- Repopulate select lists and other transient view data before returning the view.
- Use Post/Redirect/Get after successful state-changing operations unless the project deliberately uses another pattern.
- Use server-side validation even when client validation exists.
- Preserve validation message placement and accessible error summaries.
- Never rely on hidden inputs, disabled controls, client validation, or UI visibility for authorization.

Do not invent create/update/delete behavior from a static mockup. Create presentation markup, ViewModel shape, and clearly marked integration points when the service contract is unknown.

### 6. Preserve and adapt JavaScript

Prefer classes and `data-*` attributes for selectors. Avoid coupling scripts to generated names or repeated IDs.

- Keep pure UI interactions client-side.
- Use unobtrusive validation already configured by the project.
- Preserve existing AJAX/fetch patterns when appropriate.
- For server-rendered fragments, make initialization idempotent and rerun it after fragment replacement.
- Serialize server data to JavaScript using the project serializer and HTML-safe JSON practices; never concatenate untrusted values into scripts.
- Keep page-specific JavaScript in project-consistent files or sections.
- Do not add jQuery solely because the source uses simple DOM operations when the project is jQuery-free.

For MVC 5, use compatible helpers and bundling conventions. For ASP.NET Core, use Tag Helpers, static web assets, and the existing frontend pipeline. Never place MVC 5 helpers such as `@Scripts.Render` into ASP.NET Core or ASP.NET Core Tag Helpers into MVC 5.

### 7. Manage CSS, frameworks, and assets

Analyze dependencies before copying anything.

- Reuse compatible libraries already present.
- Never load duplicate Bootstrap, jQuery, validation, icon, or plugin versions.
- Preserve dependency order and licenses.
- Prefer page-specific assets and a page wrapper to reduce global collisions.
- Scope risky selectors such as `body`, `html`, `*`, `:root`, `.container`, `.row`, `.card`, and generic elements when imported styles are not intentionally global.
- Resolve asset paths correctly for areas, nested routes, virtual directories, and deployment subpaths.
- Treat CSS background URLs as relative to the CSS file.
- Do not switch CDN/local policy without authorization.
- Do not overwrite same-named assets without comparing and remapping references.

Support HTML/CSS/vanilla JavaScript, detected Bootstrap versions, jQuery plugins, compiled Tailwind CSS, and design-tool exports. Do not add a Node pipeline merely to support compiled Tailwind. Require source components before rewriting React, Vue, or Angular UI; do not reverse-engineer minified bundles and claim a reliable conversion.

### 8. Use the existing MVC architecture

Inspect before generating controllers or server logic. Follow the project's controller base classes, services, repositories, Entity Framework usage, DI pattern, mapping conventions, async style, result types, filters, logging, and error handling.

- Keep controllers thin.
- Prefer dedicated ViewModels for rendering and input.
- Reuse existing services and mapping layers.
- Use async actions only when the called APIs are async and project conventions support it.
- Preserve cancellation-token conventions in ASP.NET Core.
- Do not invent SQL, connection strings, database schemas, repositories, roles, claims, policies, or permissions.
- Use clear TODOs at unresolved service boundaries.
- Avoid overposting through explicit ViewModels and deliberate binding.
- Keep GET actions free of state-changing behavior.

Ask about a data source only when the choice materially changes the architecture and cannot be inferred.

### 9. Respect routing and areas

Reuse the existing route style.

- MVC 5: inspect `RouteConfig`, attribute routing, `AreaRegistration`, and URL helpers.
- ASP.NET Core: inspect `MapControllerRoute`, `MapAreaControllerRoute`, attribute routes, route groups, and endpoint configuration.
- Keep controller/action names and route values compatible with existing navigation and authorization.
- Use area-aware links and form actions.
- Do not change default routes or introduce route conflicts silently.
- Do not hard-code deployment-host URLs when an application-relative route is intended.

### 10. Apply security-aware conversion

Preserve existing security controls and never weaken framework protections.

- Require authorization on the server; conditional UI is not authorization.
- Validate route, query, form, header, and file values server-side.
- Encode untrusted output by default. Use raw HTML only for content already sanitized by an established policy.
- Use antiforgery protection for browser-based state-changing requests according to project convention.
- Never concatenate SQL or commands.
- Avoid open redirects; validate return URLs with the framework helper.
- Prevent overposting with input ViewModels or explicit binding.
- Do not expose exceptions, secrets, connection strings, credentials, tokens, claims, or personal data in output or reports.
- Treat uploads as incomplete until size, type, filename, storage, authorization, malware scanning, and overwrite policies are known.
- Ask for policy decisions on destructive or sensitive actions.

### 11. Preserve responsive behavior and accessibility

Use the source responsive design as the visual baseline while adapting it to the real layout and framework version.

- Keep compatible Bootstrap grids, CSS Grid, Flexbox, and media queries.
- Avoid multiple framework versions.
- Test within the actual header/sidebar/content constraints.
- Add responsive wrappers to wide tables.
- Inspect fixed/sticky elements, modals, dropdowns, overflow, z-index, images, and validation layout.

Target WCAG AA without claiming compliance unless tested:

- Preserve semantic landmarks, heading order, labels, and visible focus.
- Use native buttons and links instead of clickable generic containers.
- Connect labels, inputs, validation messages, descriptions, and error summaries.
- Add accessible names to icon-only controls.
- Do not communicate state by color alone.
- Preserve keyboard behavior for modal, tab, accordion, dropdown, and custom interactions.
- Move focus or announce status appropriately after validation or fragment updates.

### 12. Handle shared layout and batch conversion

For multiple pages, first create a source inventory and source-to-target map. Analyze shared navigation, footer, assets, components, CSS, JavaScript, routes, ViewModels, and layouts.

Present an architecture plan before changing shared structure. Convert in phases:

1. Inventory and mapping.
2. Shared layout and components.
3. Per-page views and controller/ViewModel integration points.
4. Static validation.
5. Whole-project build, runtime, navigation, and visual verification.

Track each page as passed, needs review, blocked, or failed. Preserve completed pages when another page fails. Create a JSON manifest for batch conversion.

### 13. Verify progressively

Read `references/verification-and-reporting.md` and run the deepest supported levels:

1. Project inspection and baseline status.
2. Static validation with `scripts/validate_aspnet_mvc_conversion.py`.
3. Build using the existing build script, Visual Studio MSBuild for MVC 5, or `dotnet build` for ASP.NET Core when appropriate.
4. Runtime smoke test using the existing IIS Express, IIS, or Kestrel configuration.
5. Visual comparison at 1440x900, 768x1024, and 390x844 when browser tooling is available.

Build before editing when practical and distinguish pre-existing failures from new failures. Do not upgrade packages, change feeds, alter authentication/ports/certificates, deploy, publish, or contact production systems automatically.

### 14. Report the result

Always provide a concise chat summary and create a Markdown report under `conversion-reports/` or another nondeployable project convention.

Include:

- Source, target, mode, MVC family, and framework.
- Routes, controller/action/view mapping, layout, and shared components.
- Created, modified, skipped, conflicted, and unchanged high-impact files.
- ViewModel/form decisions, dependency decisions, ID mappings, and placeholder content.
- Verification status for inspection, static validation, build, runtime, and visual comparison.
- New versus pre-existing failures.
- Security, data-source, accessibility, and environment limitations.
- Developer handoff checklist.

Create a JSON manifest for batch or automation work. Never include secrets or sensitive runtime data.

## Naming Defaults

Use project conventions. If none are stable:

- PascalCase controller, ViewModel, view, partial, and View Component names.
- Controller suffix `Controller`.
- ViewModels named by page/use case, such as `AnnouncementIndexViewModel` or `EditProjectInputModel`.
- Partial views prefixed with `_`.
- Meaningful HTML IDs and `data-*` hooks; no random numeric suffixes.

## Non-Goals

Do not:

- Introduce or modify localization infrastructure.
- Rewrite a modern SPA from a minified production bundle.
- Invent business rules, database design, authorization policy, or deployment configuration.
- Refactor unrelated project code.
- Migrate MVC 5 to ASP.NET Core or vice versa unless explicitly requested.
- Claim build, runtime, visual, accessibility, or security verification that was not performed.
