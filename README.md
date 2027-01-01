# Suyavivaram

[![ci](https://github.com/Kaarnishwar-IT-Solutions/suyavivaram/actions/workflows/ci.yml/badge.svg)](https://github.com/Kaarnishwar-IT-Solutions/suyavivaram/actions/workflows/ci.yml)
[![pages](https://github.com/Kaarnishwar-IT-Solutions/suyavivaram/actions/workflows/pages.yml/badge.svg)](https://kaarnishwar-it-solutions.github.io/suyavivaram/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![format: urn:suyavivaram:2.0](https://img.shields.io/badge/format-urn%3Asuyavivaram%3A2.0-blue.svg)](spec/SPEC.md)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue.svg)](pyproject.toml)

**The XML/JSON is the source of truth. The PDF is just one rendering.**

Suyavivaram is an open, renderer-agnostic resume format plus a small toolkit.
Anyone can read, validate, diff, convert and render a resume — so it can power
a personal CV, a website's auto-builder, or an AI resume handler.

*Suyavivaram* (சுயவிவரம்) is Tamil for **résumé / CV** — literally "self-details".

```
resume.xml  ⇄  resume.json          (source of truth, one model)
      │
      ▼
  render   →   self-describing PDF (source attached)
           →   standalone HTML (print-friendly)
```

> Named in the spirit of **Peppol** — open, reusable, structured documents that
> render to a human-readable form. (Peppol defines procurement documents, not
> resumes; Suyavivaram borrows the *interoperability* principle.)

## Why

- **One model, many renderings.** Author once; render to PDF or HTML.
- **Open and portable.** MIT licensed. Plain XML/JSON, no lock-in, no account.
- **Machine + AI friendly.** A strict schema makes automated parsing and generation reliable.
- **Self-describing output.** The rendered PDF carries its own source XML/JSON.
- **Zero-dependency to consume.** Read the JSON, or validate the XML against the XSD.
- **Interoperable.** Import/export **JSON Resume**, and mirror Europass's CEFR language levels.

## Install

No package index required — install straight from GitHub.

From the latest release wheel:

```bash
pip install https://github.com/Kaarnishwar-IT-Solutions/suyavivaram/releases/download/v2.0.0/suyavivaram-2.0.0-py3-none-any.whl
```

Or directly from the repo:

```bash
pip install git+https://github.com/Kaarnishwar-IT-Solutions/suyavivaram
```

From a local clone (development):

```bash
git clone https://github.com/Kaarnishwar-IT-Solutions/suyavivaram
cd suyavivaram
pip install -e ".[dev]"
```

> On PyPI yet? No — use the GitHub installs above. (Say the word and we'll wire up PyPI via Trusted Publishing, which needs no API key.)

## Use

```bash
suyavivaram validate resume.xml      # or resume.json
suyavivaram convert  resume.xml resume.json
suyavivaram render   resume.xml -o resume.pdf
suyavivaram render   resume.json -o resume.html
suyavivaram serve                     # local web validator & preview (http://127.0.0.1:8000)
suyavivaram from-jsonresume resume.json -o resume.xml   # JSON Resume -> Suyavivaram
suyavivaram to-jsonresume   resume.xml  -o resume.json   # Suyavivaram -> JSON Resume
```

For either XML or JSON input, choose an output ending in `.html` or `.htm` to
create a standalone Modern-themed page with inline styles. Open it offline
in a browser and use **Print** to print or save a PDF. The default output
is still `resume.pdf`; source attachments apply only to direct PDF rendering.

As a library:

```python
from suyavivaram import xml_to_dict, to_json_string
from suyavivaram.render import render_pdf
from suyavivaram.render_html import render_html

data = xml_to_dict("resume.xml")
render_pdf(data, "resume.pdf", embed=("resume.xml", open("resume.xml", "rb").read()))
render_html(data, "resume.html")
```

## Validate online

Two ways to try it without installing anything:

- **Static web app** — open `docs/index.html` (published on GitHub Pages). Paste
  XML or JSON, validate against the schema in the browser, and preview the
  "Modern" theme live. Use *Print / Save as PDF* to export.
- **Local server** — `suyavivaram serve` runs the same page plus real XSD validation and
  real PDF endpoints (`/api/validate`, `/api/render`).

On a website: fetch `resume.json`, validate against
`schema/resume.schema.json`, render with your own template. The JSON model is the
contract — the PDF renderer here is only a reference implementation.

## The format

One model with **named fields**, in two equivalent serialisations:

| | XML | JSON |
|---|---|---|
| Spec | `schema/resume.xsd` | `schema/resume.schema.json` |
| Namespace / `$id` | `urn:suyavivaram:2.0` | `urn:suyavivaram:2.0` |

| Part | XML | JSON | Renders as |
|---|---|---|---|
| name | `<name>` | `name` | header title |
| title | `<title>` | `title` | header subtitle |
| contact | `<contact><email/>…</contact>` | `contact: {email, phone, location, website}` | header contact line |
| social profiles | `<profile network="…">url</profile>` | `contact.profiles: [{network, username, url}]` | header (network names) |
| summary | `<summary>` | `summary` | paragraph |
| competencies | `<group name><skill/></group>` | `competencies: [{name, skills}]` | multi-column table |
| projects | `<project><title/><notes><note/></notes></project>` | `projects: [{title, notes}]` | titled blocks |
| experience | `<position><role/><company/></position>` | `experience: [{role, company}]` | table |
| education | `<degree><qualification/></degree>` | `education: [{qualification}]` | lines |
| languages | `<language proficiency="…" level="…">name</language>` | `languages: [{language, proficiency, level}]` | bullet list |
| additional | `<item label>value</item>` | `additional: [{label, value}]` | bullet list |

`profiles` and `languages` use the same key names as **JSON Resume**, and
`level` carries an optional **CEFR** code (A1–C2) as in **Europass**.

See **[spec/SPEC.md](spec/SPEC.md)** for the full specification and
**[examples/](examples/)** for complete files (`resume.xml`, `resume.json`).

## Repository layout

```
schema/     resume.xsd, resume.schema.json   # the format
spec/       SPEC.md                           # the specification
examples/   resume.xml, resume.json           # full examples
src/suyavivaram/                               # toolkit (convert, validate, render, interop, serve, cli)
docs/                                         # static GitHub Pages validator & preview
tests/                                        # pytest suite
```

## Deployment (GitHub Pages)

The online validator is plain static files in `docs/` (`index.html`, `app.js`,
`resume.schema.json`, example documents) — no build step. It is deployed by
`.github/workflows/pages.yml`, which uploads `docs/` as a Pages artifact on every push
that touches `docs/` (or the workflow itself). Live at:

<https://kaarnishwar-it-solutions.github.io/suyavivaram/>

To host your own: fork, enable Pages with **Source: GitHub Actions**, and push.

## Contributing

See **[CONTRIBUTING.md](CONTRIBUTING.md)**. The schema is versioned; changes go
through the spec. This project follows the
**[Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md)**.

## License

MIT © 2026 Kaarnishwar IT Solutions — see [LICENSE](LICENSE).
