# HTML to ASP.NET MVC

An Agent Skill for converting designed HTML pages, website templates, and extracted UI folders into maintainable ASP.NET MVC Razor views inside an existing application.

The skill inspects the target project before editing, detects whether it uses ASP.NET MVC 5 or ASP.NET Core MVC, follows the existing architecture, and verifies the conversion through static checks, build steps, runtime smoke tests, and visual comparison when the required tools are available.

## Features

- Convert standalone HTML pages or website templates into Razor views.
- Support ASP.NET MVC 5 on .NET Framework and ASP.NET Core MVC.
- Reuse existing layouts, partial views, View Components, routing, assets, and project conventions.
- Create or update controllers and strongly typed ViewModels when required.
- Convert forms with model binding, server-side validation, antiforgery protection, and Post/Redirect/Get.
- Preserve responsive behavior, accessibility, JavaScript interactions, and frontend dependencies.
- Protect existing application code through preflight inspection and targeted edits.
- Generate conversion reports and verification results.

## Requirements

- Node.js 18 or newer for the `skills` CLI.
- A supported coding agent such as OpenAI Codex, Cursor, Claude Code, or another agent supported by the `skills` CLI.
- An existing ASP.NET MVC project when performing an in-project conversion.

## Install with `npx skills`

### Install for the current project

Run this command from your project directory:

```bash
npx skills add pcbimon/html-to-aspnet-mvc
```

The CLI will detect the skills in the repository and ask which supported agent should receive the skill.

### Install globally

Use the skill across projects for your user account:

```bash
npx skills add pcbimon/html-to-aspnet-mvc -g
```

### Install globally for OpenAI Codex

```bash
npx skills add pcbimon/html-to-aspnet-mvc -g -a codex
```

### Non-interactive installation for OpenAI Codex

Use this form in setup scripts or when you do not want confirmation prompts:

```bash
npx skills add pcbimon/html-to-aspnet-mvc -g -a codex -y
```

### List available skills before installing

```bash
npx skills add pcbimon/html-to-aspnet-mvc --list
```

## Update

Update the installed skill to the latest version from the repository:

```bash
npx skills update html-to-aspnet-mvc
```

For a global installation:

```bash
npx skills update html-to-aspnet-mvc -g
```

## Remove

Remove the skill interactively:

```bash
npx skills remove html-to-aspnet-mvc
```

Remove a global Codex installation without confirmation:

```bash
npx skills remove html-to-aspnet-mvc -g -a codex -y
```

## Example requests

After installation, ask your coding agent to use the skill with requests such as:

```text
Convert this HTML dashboard into the existing ASP.NET Core MVC project.
Reuse the current layout and Bootstrap version, create a strongly typed ViewModel,
and keep the existing controller logic unchanged.
```

```text
Convert the files in ./design-template into ASP.NET MVC 5 Razor views.
Map the pages to the Admin area, preserve the existing BundleConfig conventions,
and produce a conversion report.
```

```text
Replace only the UI of Views/Announcements/Index.cshtml with this HTML design.
Do not modify routing, authentication, or the shared layout without showing the proposed changes first.
```

## Expected inputs

For the best result, provide or identify:

1. The source HTML file, extracted template folder, or ZIP archive.
2. The target ASP.NET MVC project directory.
3. The intended operation, such as creating a view, replacing a view UI, merging a section, creating a partial, or converting multiple pages.
4. The target route, controller/action, view path, or naming instruction.

The skill inspects discoverable project details before asking questions.

## How it works

1. Inspect the source UI and target project without changing files.
2. Detect ASP.NET MVC 5 or ASP.NET Core MVC conventions.
3. Produce a concise preflight summary and proposed file plan.
4. Convert HTML into Razor views, layouts, partials, ViewModels, and controllers as needed.
5. Preserve model binding, validation, antiforgery, routing, accessibility, responsive behavior, and JavaScript behavior.
6. Run static checks and the deepest available build, runtime, and visual verification.
7. Write a Markdown conversion report and a JSON manifest for batch conversions.

## Repository structure

```text
html-to-aspnet-mvc/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── conversion-rules.md
│   ├── razor-forms-and-javascript.md
│   └── verification-and-reporting.md
└── scripts/
    ├── preflight_scan.py
    └── validate_aspnet_mvc_conversion.py
```

## Local installation during development

Clone the repository and install the skill from the local folder:

```bash
git clone https://github.com/pcbimon/html-to-aspnet-mvc.git
cd html-to-aspnet-mvc
npx skills add .
```

To install the local checkout globally for Codex:

```bash
npx skills add . -g -a codex
```

## Validation

Before publishing changes, verify that the repository still contains one valid `SKILL.md` entrypoint and that the scripts run successfully against representative ASP.NET MVC 5 and ASP.NET Core MVC projects.

## Skills CLI

Installation commands in this README use the open-source `skills` CLI maintained by Vercel Labs:

- Repository: https://github.com/vercel-labs/skills
- Documentation: https://skills.sh
