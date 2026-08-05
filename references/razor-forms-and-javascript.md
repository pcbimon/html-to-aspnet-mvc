# Razor Forms and JavaScript

## Contents

1. Form selection
2. MVC 5 form pattern
3. ASP.NET Core form pattern
4. Validation and binding
5. JavaScript and JSON
6. AJAX and fragment updates
7. Common failure patterns

## 1. Form selection

Use a server POST form when the interaction changes server state or submits data to MVC. Keep pure UI toggles, filters over already-loaded data, modal open/close, and other visual behavior client-side.

Before implementing a form, identify:

- Action route and HTTP method.
- Input ViewModel and allowed fields.
- Validation rules and error placement.
- Antiforgery convention.
- Authorization and ownership checks.
- Success behavior and Post/Redirect/Get target.
- Required select-list or auxiliary data reconstruction.
- File upload policy, if applicable.

Do not infer destructive or sensitive operations from button labels alone.

## 2. MVC 5 form pattern

Use the project's helper style. A typical pattern is:

```cshtml
@model Project.Web.ViewModels.ContactInputModel

@using (Html.BeginForm("Contact", "Support", FormMethod.Post, new { @class = "contact-form" }))
{
    @Html.AntiForgeryToken()
    @Html.ValidationSummary(false, "Please correct the highlighted fields.", new { @class = "validation-summary" })

    <div class="form-group">
        @Html.LabelFor(model => model.Email)
        @Html.TextBoxFor(model => model.Email, new { @class = "form-control", autocomplete = "email" })
        @Html.ValidationMessageFor(model => model.Email)
    </div>

    <button type="submit" class="btn btn-primary">Send</button>
}
```

Typical controller shape:

```csharp
[HttpPost]
[ValidateAntiForgeryToken]
public ActionResult Contact(ContactInputModel model)
{
    if (!ModelState.IsValid)
    {
        return View(model);
    }

    // Call the established service here.
    return RedirectToAction("ThankYou");
}
```

Follow existing async, DI, filters, and action-result conventions instead of copying this mechanically.

## 3. ASP.NET Core form pattern

Use Tag Helpers when the project imports them:

```cshtml
@model Project.Web.ViewModels.ContactInputModel

<form asp-controller="Support" asp-action="Contact" method="post" class="contact-form">
    <div asp-validation-summary="ModelOnly" class="validation-summary"></div>

    <div class="mb-3">
        <label asp-for="Email" class="form-label"></label>
        <input asp-for="Email" class="form-control" autocomplete="email" />
        <span asp-validation-for="Email" class="text-danger"></span>
    </div>

    <button type="submit" class="btn btn-primary">Send</button>
</form>
```

The Form Tag Helper normally emits the antiforgery token for eligible POST forms. Confirm the project's antiforgery configuration and do not disable it to simplify conversion.

Typical controller shape:

```csharp
[HttpPost]
[ValidateAntiForgeryToken]
public async Task<IActionResult> Contact(ContactInputModel model, CancellationToken cancellationToken)
{
    if (!ModelState.IsValid)
    {
        return View(model);
    }

    // Await the established service here.
    return RedirectToAction(nameof(ThankYou));
}
```

Use project conventions for minimal hosting, controller base classes, cancellation, and service calls.

## 4. Validation and binding

- Use Data Annotations or the validation library already present.
- Preserve server-side validation regardless of client validation.
- Use a dedicated input model to limit bound properties.
- Keep field names compatible with collection and nested-object binding.
- Use editor templates or indexed names carefully for repeated form rows.
- Repopulate dropdown/list options before returning an invalid view.
- Do not trust IDs, prices, roles, ownership, or workflow states from hidden fields.
- Validate uploaded file size, extension/content type, storage destination, authorization, scanning, and overwrite policy.
- Use accessible validation summaries and connect field errors to inputs.

## 5. JavaScript and JSON

Prefer classes and `data-*` selectors:

```html
<button type="button" class="js-open-details" data-item-id="@item.Id">View details</button>
```

For server data required by JavaScript, prefer a safe JSON script block or project-standard serializer. Do not build JavaScript by concatenating user-controlled strings.

ASP.NET Core example:

```cshtml
<script type="application/json" id="page-data">
    @Html.Raw(System.Text.Json.JsonSerializer.Serialize(Model.ClientData))
</script>
```

Use raw output only for serializer-produced JSON and ensure the established serializer escaping policy is safe for HTML embedding. In MVC 5, use the serializer/helper already established by the project.

Keep initialization idempotent:

```javascript
(function () {
    "use strict";

    function initialize(root) {
        var scope = root || document;
        scope.querySelectorAll("[data-widget]:not([data-initialized])").forEach(function (element) {
            element.dataset.initialized = "true";
            // Initialize widget.
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        initialize(document);
    });

    window.pageUi = { initialize: initialize };
}());
```

## 6. AJAX and fragment updates

Reuse existing fetch, jQuery AJAX, HTMX, Turbo, or project-specific patterns. Do not introduce a new client framework solely for one converted page.

For state-changing requests:

- Send antiforgery data using the project's established pattern.
- Handle validation errors as structured responses or returned fragments consistently.
- Reinitialize replaced fragments idempotently.
- Preserve focus and announce status.
- Avoid duplicate event binding through delegation or teardown/reinit.
- Do not use GET for mutations.

For server-rendered partial replacement, ensure the returned partial has a stable typed model and does not duplicate layout-level assets.

## 7. Common failure patterns

- MVC 5 helpers used in ASP.NET Core or Core Tag Helpers used in MVC 5.
- Document-level tags copied into a child view.
- POST form without antiforgery or server authorization.
- Returning an invalid view without rebuilding dropdown data.
- Binding a domain entity directly and exposing unintended properties.
- Duplicate IDs inside loops.
- Hard-coded root paths that fail under an area, virtual directory, or path base.
- Inline JavaScript with unsafe string concatenation.
- Loading duplicate jQuery/Bootstrap/validation versions.
- Partial views that include scripts repeatedly.
- GET actions that mutate state.
- Raw HTML rendering without an established sanitization boundary.
