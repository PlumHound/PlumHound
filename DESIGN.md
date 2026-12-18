# Design Document: Modernized HTML Report Theme

## Purpose

PlumHound's original HTML output was assembled by string substitution against a fixed
header/footer/CSS, which made the reports hard to restyle and awkward to extend. This document
describes the redesign of the report theme and the decisions behind it.

The redesign had one hard constraint: **don't break existing customization.** Teams already
rely on the `head.html` / `tail.html` / `html.css` hooks and the `PH_TITLE` / `PH_DATE`
variables, so those had to keep working unchanged while everything else moved forward.

The work splits into four areas:

1. Templating engine & theme
2. Sortable & filterable tables
3. Report index / dashboard redesign
4. Preserving the customization hooks

---

## 1. Templating engine & theme

**Goal.** Replace ad-hoc string building with a real templating layer, and give the reports a
modern, readable look that works in both light and dark.

**Approach.** Rendering moved to **Jinja2** (`Environment` + `FileSystemLoader` over the
`templates/` directory). Markup lives in template files (e.g. `templates/index.html.j2`) with
the data passed in as context, so layout is separated from Python logic and is far easier to
change. Standard filters (`|lower`, `|safe`) handle the small transforms the templates need.

The visual theme is driven by **CSS custom properties**. A `:root` block defines the dark
palette and a `:root[data-theme="light"]` block overrides it for light mode, so the entire
theme flips by toggling one attribute. The selected mode is remembered in `localStorage`, so a
reader's choice persists across reports and visits.

**Tradeoffs.** Jinja2 adds a dependency, but it's small, ubiquitous, and removes a whole class
of quoting/escaping bugs that came with hand-built HTML. Theming through CSS variables (rather
than separate light/dark stylesheets) keeps a single source of truth and makes the toggle
trivial.

---

## 2. Sortable & filterable tables

**Goal.** Reports are tables of findings; analysts need to sort and filter them without
exporting to a spreadsheet.

**Approach.** Tables use **jQuery `tablesorter`** with the `theme.dark` base, plus a set of CSS
overrides so the widget matches the report theme in both modes. Column sorting and per-column
filtering come from the library; the report just emits a well-formed `<table>` and lets
tablesorter enhance it.
**Tradeoffs.** tablesorter brings a jQuery dependency (loaded from CDN), which is acceptable for
a self-contained report page and avoids writing and maintaining custom sort/filter code.

---

## 3. Report index / dashboard redesign

**Goal.** The report index was a flat list of links. It should instead give an at-a-glance read
on where the risk is.

**Approach.** The index (`modules/ph_ReportIndexer.py`) is rendered from
`templates/index.html.j2` and adds a lightweight severity model. A `CATEGORY_SEVERITY` map
(`lib/phSeverity.py`) assigns each task category a level — Critical / High / Medium / Low / Info
— and the index rolls those up into:

- **Severity counts** per level,
- **Badges** that label each report with its level, and
- a **proportional bar** showing the mix of severities across the run.

This turns the index into a small dashboard: a reader can see the shape of the results before
opening a single report.

**Tradeoffs.** Severity is assigned at the **category** level, not per finding, which keeps the
model simple and predictable. It means severity reflects the *kind* of check, not the count or
exploitability of individual results — a deliberate simplification that can be refined later if
needed.

---

## 4. Preserving the customization hooks

**Goal.** Everything above is new, but existing customizations must keep working.

**Approach.** The original hooks are retained as-is:

- `templates/head.html`, `templates/tail.html`, and `templates/html.css` remain the
  header / footer / stylesheet override points.
- The runtime variables `PH_TITLE` and `PH_DATE` are still substituted via the existing
  `ReplaceHTMLReportVars` path, so headers and footers stay dynamic.

New theme CSS layers on top of these rather than replacing them, so a team that has customized
`head.html` or `html.css` keeps their changes and simply gains the modern defaults where they
haven't overridden anything.

**Tradeoffs.** Keeping the legacy hooks alongside the new templating means two mechanisms coexist
(direct variable substitution for the hooks, Jinja2 for the new templates). That's a small amount
of extra surface area, accepted in exchange for backward compatibility.

---

## Non-goals

- Per-finding severity scoring (severity is per category).
- Removing the legacy header/footer/CSS mechanism (kept for compatibility).
- A build step or asset bundler for the static reports — they stay self-contained pages that
  open with no tooling.