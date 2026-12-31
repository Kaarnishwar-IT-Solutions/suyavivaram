"""Render a Suyavivaram model as standalone, print-friendly HTML."""
from html import escape
from pathlib import Path


_STYLE = """
body { margin: auto; max-width: 52rem; color: #2d2d2d; overflow-wrap: anywhere;
       font: 1rem/1.4 Calibri, Carlito, "Segoe UI", sans-serif; }
header { padding: 1.5rem; background: #1b2a4a; color: #fff; }
header p { color: #ccddee; font-size: .95em; }
header .title { color: #a0c4e8; font-size: 1.1em; }
main { padding: 0 1.5rem 1.5rem; }
h1, h2, h3 { margin: 0; break-after: avoid; }
h2 { margin: 1em 0 .4em; color: #2c5f8a; font-size: 1.1em;
     text-transform: uppercase; border-bottom: 2px solid #3a7cbd; }
h3 { color: #1b2a4a; font-size: 1.05em; }
p, ul { margin: .3em 0; }
ul { padding-left: 1.3em; }
article { margin-bottom: .8em; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: .3em .5em; }
thead, tbody tr:nth-child(even) { background: #e8f0f7; }
@page { margin: 14mm; }
@media print {
  body { max-width: none; font-size: 10pt; }
  main, header { padding: 0; }
  header { background: white; border-bottom: 2px solid #1b2a4a; }
  header, header p, header .title { color: #1b2a4a; }
  header, article, li, tr { break-inside: avoid; }
}
"""


def _fields(item, *keys):
    return " | ".join(escape(item[k]) for k in keys if item.get(k))


def _project(project):
    parts = [f"<article><h3>{escape(project['title'])}</h3>"]
    details = _fields(project, "role", "company", "duration")
    if details:
        parts.append(f"<p>{details}</p>")
    if project.get("description"):
        parts.append(f"<p>{escape(project['description'])}</p>")
    if project.get("notes"):
        notes = "".join(f"<li>{escape(note)}</li>" for note in project["notes"])
        parts.append(f"<ul>{notes}</ul>")
    return "".join(parts) + "</article>"


def render_html(data, out_path):
    """Write the model to a UTF-8 HTML file and return its path."""
    name = escape(data["name"])
    page = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{name} — Resume</title><style>{_STYLE}</style></head>",
        f"<body><header><h1>{name}</h1>",
    ]
    if data.get("title"):
        page.append(f'<p class="title">{escape(data["title"])}</p>')
    contact = data.get("contact", {})
    details = _fields(contact, "location", "email", "phone", "website")
    if details:
        page.append(f"<p>{details}</p>")
    for profile in contact.get("profiles", []):
        page.append("<p>" + _fields(profile, "network", "username", "url") + "</p>")
    page.append("</header><main>")

    if data.get("summary"):
        page.append(f"<h2>Professional Summary</h2><p>{escape(data['summary'])}</p>")
    if data.get("competencies"):
        page.append("<h2>Core Competencies</h2>")
        for group in data["competencies"]:
            skills = ", ".join(escape(skill) for skill in group["skills"])
            page.append(f"<p><strong>{escape(group['name'])}:</strong> {skills}</p>")
    if data.get("projects"):
        page.append("<h2>Key Projects</h2>")
        page.extend(_project(project) for project in data["projects"])
    if data.get("experience"):
        page.append("<h2>Professional Experience</h2><table><thead><tr>"
                    "<th>Period</th><th>Role</th><th>Organization</th></tr></thead><tbody>")
        for job in data["experience"]:
            cells = "".join(f"<td>{escape(job.get(k, ''))}</td>"
                            for k in ("period", "role", "company"))
            page.append(f"<tr>{cells}</tr>")
        page.append("</tbody></table>")
    if data.get("education"):
        page.append("<h2>Education</h2>")
        for degree in data["education"]:
            page.append("<p>" + _fields(degree, "qualification", "institution", "period") + "</p>")
    if data.get("languages"):
        page.append("<h2>Languages</h2>")
        for language in data["languages"]:
            page.append("<p>" + _fields(language, "language", "proficiency", "level") + "</p>")
    if data.get("additional"):
        page.append("<h2>Additional Details</h2>")
        for item in data["additional"]:
            page.append(f"<p><strong>{escape(item['label'])}:</strong> {escape(item['value'])}</p>")
    page.append("</main></body></html>")
    Path(out_path).write_text("\n".join(page), encoding="utf-8")
    return out_path
