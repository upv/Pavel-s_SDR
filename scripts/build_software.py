"""Render reviewed software landing pages and their discoverable links."""
import html
import json
from datetime import date
from pathlib import Path

LAB = "https://upv.github.io/Pavel-s_SDR/"
ORCID = "https://orcid.org/0009-0008-0633-9570"
COLLECTION = "https://zenodo.org/communities/wireless-intelligence-lab/"
REPORT = LAB + "publications/5g-testbed-part-1/"
REPORT_DOI = "https://doi.org/10.5281/zenodo.25275614"

def esc(value):
    return html.escape(str(value), quote=True)

def repo_url(project):
    return "https://github.com/upv/" + project["repo"]

def release_url(project):
    return repo_url(project) + "/releases/tag/" + project["version"]

def doi_url(project):
    return "https://doi.org/" + project["doi"]

def relative_url(project):
    return "software/" + project["slug"] + "/"

def canonical_url(project):
    return LAB + relative_url(project)

def load_projects(root):
    return json.loads((root / "site-assets/software.json").read_text(encoding="utf-8"))

def published_label(iso_date):
    return date.fromisoformat(iso_date).strftime("%B %-d, %Y")

def capture_links(project):
    if project["slug"] != "wirelessnn":
        return ""
    return '<a href="https://huggingface.co/spaces/Pavels-SDR-Lab/WirelessNN-PUSCH-Explorer">Open the PUSCH Explorer</a> · <a href="https://huggingface.co/datasets/Pavels-SDR-Lab/WirelessNN-5G-PUSCH-8RX">Download the 8-RX dataset</a>'

def capture_section(project):
    links = capture_links(project)
    if not links:
        return ""
    return f'<h2>Explore a measured 5G NR uplink</h2><p>Two UEs transmit two layers each on the same resources. Select a receive branch to inspect the shared PUSCH grid, then switch to an individual layer to see the OpenAirInterface channel estimates.</p><p>{links}</p><p>These eight CRC-selected snapshots illustrate the receiver outputs. They cannot establish BLER or ground-truth channel accuracy.</p>'

def software_listing(projects):
    entries = []
    for p in projects:
        links = capture_links(p)
        extra = f'<br>{links}' if links else ""
        entries.append(f'<li><strong><a href="{relative_url(p)}">{esc(p["shortName"])}</a></strong> — {esc(p["description"])} <a href="{release_url(p)}">Release {esc(p["version"])}</a> · <a href="{doi_url(p)}">DOI: {esc(p["doi"])}</a>{extra}</li>')
    return '<section id="software" aria-labelledby="software-title"><h2 id="software-title">Research software</h2><p>Versioned, open-source research software with documentation, release snapshots and citation information.</p><ul>' + ''.join(entries) + '</ul><p><a href="' + COLLECTION + '">Browse the laboratory&#39;s full Zenodo collection.</a></p></section>'

def source_code_metadata(p):
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareSourceCode",
        "@id": doi_url(p),
        "name": p["title"],
        "description": p["description"],
        "url": canonical_url(p),
        "sameAs": [doi_url(p), release_url(p)],
        "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]},
        "version": p["version"],
        "datePublished": p["date"],
        "creator": {"@type": "Person", "name": "Pavel Uydanov", "identifier": ORCID, "sameAs": ORCID},
        "codeRepository": repo_url(p),
        "programmingLanguage": p["language"],
        "license": p["license"],
        "keywords": p["keywords"],
        "inLanguage": "en",
        "isAccessibleForFree": True,
    }

def render_software(p, projects, shell):
    features = ''.join(f'<li>{esc(item)}</li>' for item in p["features"])
    related = ''.join(f'<li><a href="../{q["slug"]}/">{esc(q["shortName"])}</a></li>' for q in projects if q["slug"] != p["slug"])
    report = ''
    if p["relatedReport"]:
        report = f'<p>Research context: <a href="{REPORT}">An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation</a> (<a href="{REPORT_DOI}">separate technical report DOI</a>).</p>'
    cff = repo_url(p) + "/blob/" + p["version"] + "/CITATION.cff"
    body = f'''<article class="article"><p class="back"><a href="../../#software">All research software</a></p>
<p class="eyebrow">Open research software · {esc(p["version"])}</p><h1>{esc(p["title"])}</h1>
<p class="lead">{esc(p["description"])}</p>
<p class="meta">Pavel Uydanov · <a href="{ORCID}">ORCID 0009-0008-0633-9570</a> · <time datetime="{p["date"]}">{published_label(p["date"])}</time></p>
<div class="actions"><a class="button" href="{doi_url(p)}">Archived release (DOI)</a><a class="button secondary" href="{release_url(p)}">GitHub release</a><a class="button secondary" href="{repo_url(p)}">Source repository</a></div>
{capture_section(p)}<h2>Research scope</h2><p>{esc(p["use"])}</p><h2>Features and experiments</h2><ul>{features}</ul>
<h2>Reproducibility</h2><p>{esc(p["repro"])}</p><p class="notice">{esc(p["limits"])}</p>
<h2>Cite this software</h2><p>Uydanov, P. (2026). <em>{esc(p["title"])}</em> (Version {esc(p["version"])}) [Computer software]. Zenodo. <a href="{doi_url(p)}">{esc(p["doi"])}</a>.</p>
<p><a href="{cff}">Citation metadata (CITATION.cff)</a> · <a href="{p["license"]}">{esc(p["licenseLabel"])} software license</a></p>
<h2>Related research</h2>{report}<ul>{related}</ul><p><a href="{COLLECTION}">Pavel's SDR Lab collection on Zenodo</a>.</p></article>'''
    return shell(p["title"] + " | Pavel's SDR Lab", p["description"], canonical_url(p), body, "../../", structured=source_code_metadata(p))

def build_software(root, out, shell):
    projects = load_projects(root)
    for project in projects:
        directory = out / relative_url(project)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(render_software(project, projects, shell), encoding="utf-8")
    return projects
