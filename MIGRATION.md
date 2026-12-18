# Migrating TaskLists: Legacy `.tasks` → YAML

PlumHound TaskLists have moved from the legacy **literal-list** `.tasks` format to a
schema-validated **YAML** format. This guide covers the field mapping, the automated
converter, and the manual touch-ups you may want to make afterward.

This is aimed at the community [PlumHound-Tasks](https://github.com/DefensiveOrigins/PlumHound-Tasks)
repo, so you can bring existing tasklists and report packs up to the new format.

---

## Why the change

The old format was a plain Python list literal, one task per line:

```python
["Report Title","Output-Format","Output-File","CypherQuery"]
```

It worked, but it had rough edges:

- **No validation** — a typo or a missing field failed silently or blew up deep in a run.
- **Quoting pain** — any double quote inside the Cypher query had to be rewritten as a
  single quote, because the whole task was one quoted literal.
- **No metadata** — there was nowhere to record a task's category, which the new report
  index and severity grouping rely on.

The YAML format is schema-validated on load (via Pydantic), so a malformed task fails
**fast** with a clear message naming the problem, and each task carries real fields you can
read and diff.

---

## Field mapping

| Legacy position | Legacy meaning | New YAML field | Notes |
|---|---|---|---|
| 1 | Report Title | `title` | Unchanged. |
| 2 | Output-Format | `format` | Same values: `HTML`, `CSV`, `HTMLCSV` (now also `STDOUT`, `JSON`). |
| 3 | Output-File | `output` | **Drop the file extension** — `Reports.html` becomes `Reports`. |
| 4 | CypherQuery | `cypher` | The query. Double quotes are fine again (see below). |
| — | *(none)* | `type` | `cypher` for a query; `directive` for `REPORT-INDEX` / `ZIP-TASKS`. |
| — | *(none)* | `category` | New. Used for the report index and severity grouping. See **Categories** below. |

### Quoting

In the legacy format you had to replace every double quote in a query with a single quote.
In YAML you don't — use a block scalar (`>` folds newlines into spaces, `|` keeps them) and
write the query naturally:

```yaml
  cypher: >
    MATCH (u:User) WHERE u.name = "ADMIN@EXAMPLE.COM"
    RETURN u.name, u.enabled
```

### Categories

`category` has no equivalent in the legacy format. The converter assigns it from a built-in
title → category map (Domain, Privilege, Kerberos, GPO, Hygiene, Owned, Certificates, and so
on). Any title not in the map falls back to `Uncategorized`, and the converter prints how many
landed there so you can see how much of your set the map covers. Review those and set a
meaningful category — this is what groups tasks in the report index and drives severity.

---

## Using the converter

The converter is `neo4jScript.py`. It is both a converter and a test harness: it converts
**every** `tasks/*.tasks` file in the folder to a matching `.yml`, confirms the generated YAML
parses, and then runs each query against a live Neo4j/BloodHound database to catch broken or
out-of-date Cypher.

Because it validates against a live database, you need Neo4j running with a dataset loaded.
Set the connection details at the top of the script (`URI`, `USER`, `PASSWORD`), then run it
from the PlumHound directory:

```shell
uv run .\neo4jScript.py
# or
python .\neo4jScript.py
```

Each `tasks\foo.tasks` is written out as `tasks\foo.yml`. Then run PlumHound against the new
file with `-y`:

```shell
python PlumHound.py -s "bolt://localhost:7687" -u neo4j -p "bloodhoundcommunityedition" -y .\tasks\default.yml
```

The converter handles the mechanical parts: positional fields → keys, stripping the output
extension, assigning a category from the built-in map, and marking `REPORT-INDEX` /
`ZIP-TASKS` as `type: directive`.

### Reading the converter output

The run ends with a summary and a few callouts:

- **`Loaded N tasks`** — how many tasks were parsed and written to YAML.
- **`!! N line(s) could NOT be parsed`** — lines that weren't valid, almost always a raw `"`
  inside the query (the legacy JSON format can't hold one). These are **not** converted — fix
  the source line (swap the inner `"` for `'`) and re-run, or the task is lost.
- **`N task(s) fell through to 'Uncategorized'`** — titles not in the category map; give these
  a category.
- **`All generated YAML files parsed cleanly`** — the output is well-formed YAML.
- **`Summary: W works, E empty, R errors, D directives skipped`** — `works` ran and returned
  rows; `empty` ran fine but returned nothing (normal on a small or mismatched dataset);
  `errors` are queries that failed and need their Cypher fixed; directives aren't run as
  queries.

---

## Before / after examples

### A normal query task

**Legacy:**

```python
["Domain Trusts","HTMLCSV","DomainTrusts","MATCH p=(n:Domain)-[r:TrustedBy]->(m:Domain) RETURN n.name as Domain1, r.trusttype as TrustType, r.isacl as IsACL, r.sidfiltering as SidFiltering, r.transitive as transitive,  m.name as Domain2 order by n.name, m.name"]
```

**YAML:**

```yaml
- title: "Domain Trusts"
  category: Domain
  type: cypher
  format: HTMLCSV
  output: DomainTrusts
  cypher: >
    MATCH p=(n:Domain)-[r:TrustedBy]->(m:Domain)
    RETURN n.name as Domain1, r.trusttype as TrustType, r.isacl as IsACL,
           r.sidfiltering as SidFiltering, r.transitive as transitive,
           m.name as Domain2
    order by n.name, m.name
```

### A directive task (report index)

**Legacy:**

```python
["Report Index","HTML","Reports.html","REPORT-INDEX"]
```

**YAML:**

```yaml
- title: "Report Index"
  category: Reports
  type: directive
  format: HTML
  output: Reports
  cypher: "REPORT-INDEX"
```

### A directive task (zip)

**Legacy:**

```python
["Zip Tasks","ZIP","Reports.zip","ZIP-TASKS"]
```

**YAML:**

```yaml
- title: "Zip Tasks"
  category: Reports
  type: directive
  format: ZIP
  output: Reports
  cypher: "ZIP-TASKS"
```

---

## Checklist after converting

- [ ] Give a real `category` to anything the converter marked `Uncategorized`.
- [ ] Confirm `output` values have **no** file extension.
- [ ] Confirm directive tasks (`REPORT-INDEX`, `ZIP-TASKS`) came through as `type: directive`.
- [ ] Keep the zip/report-index tasks **last** in the file, as before.
- [ ] Run once with `-y` and watch for validation errors — they'll name the offending task.