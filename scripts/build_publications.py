"""Build the public research site from the reviewed publication files only."""
from pathlib import Path
import html
import json
import re
import shutil
import textwrap
import markdown
from bs4 import BeautifulSoup
from build_software import build_software, software_listing, canonical_url

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'publications/5g-testbed-part-1'
OUT = ROOT / 'docs'
ARTICLE = OUT / 'publications/5g-testbed-part-1'
BASE = 'https://upv.github.io/Pavel-s_SDR/'
URL = BASE + 'publications/5g-testbed-part-1/'
TITLE = 'An Eight-Channel 5G SDR Testbed with Commercial UEs: Architecture and Experimental Validation'
DOI = '10.5281/zenodo.25275614'
DESCRIPTION = 'An eight-channel 5G SDR testbed with PuZhi P151Q, OpenAirInterface and commercial UEs: architecture, channel estimation, traffic, phase calibration and multi-user experiments.'
LANDING_DESCRIPTION = 'Independent wireless physical-layer research by Pavel Uydanov: 5G SDR testbed experiments, WirelessNN receiver and channel-estimation simulation, and SVD Lab matrix-factorization benchmarks.'
SEARCH_CONFIG = json.loads((ROOT / 'site-assets/search-verification.json').read_text())
for field in ('google_site_verification', 'bing_site_verification', 'indexnow_key'):
    value = SEARCH_CONFIG.get(field)
    if value is not None and not re.fullmatch(r'[A-Za-z0-9_-]{8,128}', value):
        raise ValueError('Invalid public search verification value: ' + field)


def diagram(source, number):
    """Render the four reviewed flowcharts as accessible, script-free SVG."""
    labels = dict(re.findall(r'(\w+)\["?([^\]\n]+?)"?\]', source))
    labels = {key: value.strip('"') for key, value in labels.items()}
    clean = re.sub(r'\[.*?\]', '', source)
    clean = re.sub(r'\|".*?"\|', '', clean)
    edges = re.findall(r'(\w+)\s*(<-->|-->|---)\s*(\w+)', clean)
    # Chained connections need their second edge captured independently.
    if number == 3:
        edges = [(a, '---', b) for row in [('A','E','I'),('B','F','J'),('C','G','K'),('D','H','L')] for a,b in zip(row,row[1:])]
    if number == 1:
        positions = {key: (20+i*182, 30) for i,key in enumerate(['RF','A','C','F','S'])}
        width, height, boxw, boxh = 930, 155, 164, 90
    elif number == 2:
        positions = {'CORE':(330,20),'HOST':(330,140),'FPGA':(330,290),**{f'RF{i}':(15+i*236,450) for i in range(4)}}
        width, height, boxw, boxh = 950, 565, 220, 84
    elif number == 3:
        positions = {key:(20+column*310,20+row*120) for row,keys in enumerate([('A','E','I'),('B','F','J'),('C','G','K'),('D','H','L')]) for column,key in enumerate(keys)}
        width, height, boxw, boxh = 930, 500, 250, 80
    else:
        positions = {'A':(70,20),'B':(70,140),'C':(70,260),'D':(70,380),'E':(555,380),'F':(555,510),'G':(70,640),'H':(70,760),'I':(70,880),'J':(555,880)}
        width, height, boxw, boxh = 950, 995, 315, 80
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="diagram-title-{number}"><title id="diagram-title-{number}">{html.escape("; ".join(labels.values()))}</title><defs><marker id="arrow-{number}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#5b7d88"/></marker></defs>']
    for a, connection, b in edges:
        ax,ay=positions[a]; bx,by=positions[b]
        if ay == by:
            x1,y1,x2,y2=ax+boxw,ay+boxh/2,bx,by+boxh/2
        else:
            x1,y1,x2,y2=ax+boxw/2,ay+boxh,bx+boxw/2,by
        markers = f' marker-end="url(#arrow-{number})"' if connection != '---' else ''
        if connection == '<-->': markers += f' marker-start="url(#arrow-{number})"'
        if number == 4 and a == 'D' and b == 'G':
            path=f'M {ax+boxw/2} {ay+boxh} V {by}'
        elif number == 4 and a == 'F':
            path=f'M {ax+boxw/2} {ay+boxh} V {by+boxh/2} H {bx+boxw}'
        elif number == 2 and a == 'FPGA':
            path=f'M {x1} {y1} V 420 H {x2} V {y2}'
        else: path=f'M {x1} {y1} L {x2} {y2}'
        parts.append(f'<path d="{path}" fill="none" stroke="#5b7d88" stroke-width="2"{markers}/>')
    if number == 2:
        parts.append('<text x="440" y="267" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#526474">40 Gb/s Ethernet / QSFP</text>')
    for key,(x,y) in positions.items():
        parts.append(f'<rect x="{x}" y="{y}" width="{boxw}" height="{boxh}" rx="9" fill="#f0f7f8" stroke="#b4d2d7"/>')
        lines=textwrap.wrap(labels[key],max(17,int(boxw/9)))
        for i,line in enumerate(lines):
            yy=y+boxh/2-(len(lines)-1)*10+i*20+5
            parts.append(f'<text x="{x+boxw/2}" y="{yy}" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#172b3b">{html.escape(line)}</text>')
    return '<div class="diagram">'+''.join(parts)+'</svg></div>'


# English web summary. The archived Markdown and PDF remain version 1.0.
WEB_ABSTRACT = """We built an eight-channel 5G testbed with a PuZhi P151Q, NVIDIA DGX Spark, OpenAirInterface and commercial UEs. At 30.72 MS/s per channel, we recorded no transport errors during a 30-minute TX/RX test. A separate four-path conducted downlink reached 192 Mbit/s UDP with UE-reported rank 4. Conducted calibration yielded 0.038–0.214° RMS residual relative TX phase error over a held-out 20-second capture. We also demonstrated over-the-air traffic and captured four overlapping uplink streams from two UEs across eight receive branches."""
REPORT_STYLE = """@media screen {
header{padding-block:.55rem;gap:.35rem}
.wrap{padding-top:1.15rem}
.report-intro{max-width:64rem}
.report-intro h1{font-size:clamp(1.35rem,3vw,2.45rem);margin:0 0 .55rem;text-wrap:balance}
.report-intro .meta{line-height:1.45;margin:0}
.report-intro h2{font-size:1.15rem;margin:1rem 0 .3rem;color:var(--accent)}
.report-intro p{line-height:1.5;margin:0;max-width:92ch}
@media(max-width:600px){
header{padding:.45rem 1rem}
header .meta{display:none}
.wrap{padding-top:.8rem}
.report-intro .meta{font-size:.85rem}
.report-intro h2{margin-top:.6rem}
.report-intro p{line-height:1.38}
}
}"""
REPORT_REFERENCES = """<h2 id="references">References</h2>
<ol>
<li>M. Rouili et al., “<a href="https://niloysh.github.io/papers/conferences/2024-noms-ran-testbed.pdf">Evaluating Open-Source 5G SA Testbeds: Unveiling Performance Disparities in RAN Scenarios</a>,” <em>IEEE/IFIP NOMS</em>, 2024.</li>
<li>S. Cammerer et al., “<a href="https://arxiv.org/abs/2505.15848">Sionna Research Kit: A GPU-Accelerated Research Platform for AI-RAN</a>,” arXiv:2505.15848, 2025.</li>
<li>V. Popa et al., “<a href="https://doi.org/10.3390/s26175355">Over-the-Air Performance Evaluation of an Open-Source Private 5G SA Network for B5G Experimentation</a>,” <em>Sensors</em>, vol. 26, no. 17, art. 5355, 2026. doi:10.3390/s26175355.</li>
<li>G. Cisek and T. P. Zielinski, “<a href="https://arxiv.org/abs/1908.04376">Prototyping Software Transceiver for the 5G New Radio Physical Uplink Shared Channel</a>,” arXiv:1908.04376, 2019.</li>
</ol>"""

def shell(title, description, canonical, body, prefix, scholarly=False, structured=None):
    extra=''
    if canonical == BASE:
        for field, name in [('google_site_verification', 'google-site-verification'), ('bing_site_verification', 'msvalidate.01')]:
            value = SEARCH_CONFIG.get(field)
            if value:
                extra += f'\n<meta name="{name}" content="{html.escape(value, quote=True)}">'
    if scholarly:
        fields={'citation_title':TITLE,'citation_author':'Uydanov, Pavel','citation_publication_date':'2026/12/16','citation_pdf_url':URL+'eight-channel-5g-testbed.pdf','citation_doi':DOI,'citation_language':'en','citation_technical_report_institution':"Pavel's SDR Lab",'DC.publisher':'Zenodo','DC.identifier':'doi:'+DOI,'DC.creator':'Pavel Uydanov','DC.type':'Text','DC.language':'en'}
        extra='\n'.join(f'<meta name="{k}" content="{html.escape(v,quote=True)}">' for k,v in fields.items())
        extra += '\n<style>' + REPORT_STYLE + '</style>'
        data={'@context':'https://schema.org','@type':'ScholarlyArticle','headline':TITLE,'description':DESCRIPTION,'abstract':WEB_ABSTRACT,'publisher':{'@type':'Organization','name':'Zenodo'},'author':{'@type':'Person','name':'Pavel Uydanov','identifier':'https://orcid.org/0009-0008-0633-9570'},'datePublished':'2026-12-16','version':'1.0','inLanguage':'en','url':URL,'identifier':'https://doi.org/'+DOI,'license':'https://creativecommons.org/licenses/by/4.0/','encoding':{'@type':'MediaObject','contentUrl':URL+'eight-channel-5g-testbed.pdf','encodingFormat':'application/pdf'},'isPartOf':{'@type':'CreativeWorkSeries','name':'Multichannel 5G Research Testbed'}}
        extra+='\n<script type="application/ld+json">'+json.dumps(data).replace('<','\\u003c')+'</script>'

    if structured:
        extra += '\n<script type="application/ld+json">' + json.dumps(structured).replace('<','\\u003c') + '</script>'
    software_nav = f'<a href="{prefix}index.html#software">Software</a>' if canonical == BASE or structured else ''
    if canonical == BASE:
        software_nav += '<a href="datasets/">Datasets</a><a href="#about">About</a><a href="#coverage">Media</a>'
    social = '<meta name="twitter:card" content="summary">' if structured else f'<meta property="og:image" content="{URL}assets/testbed.jpg"><meta name="twitter:card" content="summary_large_image">'
    footer = f'<a href="{prefix}index.html#software">Research software</a><a href="https://doi.org/{DOI}">Technical report DOI</a><a href="https://zenodo.org/communities/wireless-intelligence-lab/">Pavel\'s SDR Lab on Zenodo</a>' if structured else f'<a href="{prefix}publications/5g-testbed-part-1/license.html">CC BY 4.0 · third-party illustration exception</a><a href="https://doi.org/{DOI}">Version of record on Zenodo</a><a href="https://zenodo.org/communities/wireless-intelligence-lab/">Pavel\'s SDR Lab on Zenodo</a>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(description,quote=True)}"><meta name="author" content="Pavel Uydanov"><meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}"><meta property="og:title" content="{html.escape(title,quote=True)}"><meta property="og:description" content="{html.escape(description,quote=True)}"><meta property="og:site_name" content="Pavel's SDR Lab"><meta property="og:type" content="{'article' if scholarly else 'website'}"><meta property="og:url" content="{canonical}">{social}<link rel="stylesheet" href="{prefix}style.css">{extra}</head>
<body><a class="skip" href="#main">Skip to content</a><header><a class="brand" href="{prefix}index.html">Pavel's SDR Lab <span class="meta">/ Pavel Uydanov</span></a><nav aria-label="Main navigation"><a href="{prefix}index.html#publications">Publications</a>{software_nav}<a href="https://orcid.org/0009-0008-0633-9570">ORCID</a><a href="https://github.com/upv/Pavel-s_SDR">GitHub</a></nav></header>
<main id="main" class="wrap">{body}</main><footer class="footer"><p>Independent research on software-defined radio and experimental 5G systems.</p><p>{footer}</p></footer></body></html>'''


def main():
    ARTICLE.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/'site-assets/style.css',OUT/'style.css')
    (OUT/'datasets').mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'site-assets/datasets.html',OUT/'datasets/index.html')
    # Explicit public-file allowlist: never copy workspace results or journals.
    for name in ['eight-channel-5g-testbed.pdf','CITATION.bib','citation.json','LICENSE.md','SHA256SUMS','article.md','README.md']:
        shutil.copyfile(SOURCE/name,ARTICLE/name)
    for image in ['oai-core-official.png','phase-endpoints.png','phase-rms.png','testbed.jpg','throughput.png','ue.jpg']:
        (ARTICLE/'assets').mkdir(exist_ok=True)
        shutil.copyfile(SOURCE/'assets'/image,ARTICLE/'assets'/image)
    source=(SOURCE/'article.md').read_text()
    body=source[source.index('## Motivation'):]
    counter=iter(range(1,5))
    body=re.sub(r'```mermaid\n(.*?)```',lambda m:diagram(m.group(1),next(counter)),body,flags=re.S)
    body=re.sub(r'```math\n.*?```','<div class="equation" role="math" aria-label="y equals H x plus n"><b>y</b> = <b>H</b><b>x</b> + <b>n</b></div>',body,flags=re.S)
    converter=markdown.Markdown(extensions=['tables','fenced_code','toc','sane_lists'])
    rendered=converter.convert(body)
    soup=BeautifulSoup(rendered,'html.parser')
    soup.find(id='references-and-further-reading').string = 'Annotated reading guide'
    toc=['<li><a href="#abstract">Abstract</a></li>']
    for heading in soup.find_all('h2'): toc.append(f'<li><a href="#{heading["id"]}">{heading.get_text()}</a></li>')
    toc.append('<li><a href="#references">References</a></li>')
    for table in soup.find_all('table'):
        wrapper=soup.new_tag('div',attrs={'class':'table-scroll','tabindex':'0','role':'region','aria-label':'Scrollable data table'});table.wrap(wrapper)
    for img in soup.find_all('img'):img['loading']='lazy';img['decoding']='async'
    article=f'''<section class="report-intro"><h1>{TITLE}</h1>
<p class="meta"><strong>Pavel Uydanov</strong> · Pavel's SDR Lab · <a href="https://orcid.org/0009-0008-0633-9570">ORCID</a><br>Technical report · Part I · Version 1.0 · <time datetime="2026-12-16">December 16, 2026</time></p>
<h2 id="abstract">Abstract</h2>
<p>{html.escape(WEB_ABSTRACT)}</p></section><div class="actions"><a class="button" href="eight-channel-5g-testbed.pdf">Download PDF</a><a class="button secondary" href="https://doi.org/{DOI}">DOI / Zenodo</a><a class="button secondary" href="CITATION.bib">Cite this report</a></div><p class="notice">The complete web edition of Part I. The PDF is the version of record. Measurements describe the configurations and observation windows reported below.</p><div class="layout"><aside class="toc" aria-label="Article contents"><strong>On this page</strong><ul>{''.join(toc)}</ul></aside><article class="article">{soup}<h2 id="citation">Citation and license</h2><p>Uydanov, P. (2026). <em>{TITLE}</em> (Version 1.0). Zenodo. <a href="https://doi.org/{DOI}">{DOI}</a>.</p><p><a href="CITATION.bib">BibTeX</a> · <a href="citation.json">CSL-JSON</a> · <a href="license.html">License and third-party notice</a> · <a href="article.md">Markdown source</a></p>{REPORT_REFERENCES}</article></div>'''
    (ARTICLE/'index.html').write_text(shell(TITLE+' | Pavel Uydanov',DESCRIPTION,URL,article,'../../',True))
    license_text=(SOURCE/'LICENSE.md').read_text().replace('../../LICENSE','https://github.com/upv/Pavel-s_SDR/blob/main/LICENSE')
    (ARTICLE/'license.html').write_text(shell('Publication license | Pavel Uydanov','License and third-party illustration notice.',URL+'license.html','<article class="article">'+markdown.markdown(license_text)+'<p><a href="./">Back to the article</a></p></article>','../../'))
    projects = build_software(ROOT, OUT, shell)
    landing=f'''<p class="eyebrow">Open research notes &amp; technical reports</p><h1>Building and measuring<br>real 5G systems.</h1><p class="lead">A publication series on software-defined radio, multichannel hardware and experiments with OpenAirInterface and commercial user equipment.</p><p class="meta">Pavel Uydanov · Independent researcher</p><section id="publications" aria-labelledby="publications-title"><h2 id="publications-title">Publications</h2><div class="paper-card"><div class="copy"><p class="eyebrow">Part I · December 16, 2026</p><h2><a href="publications/5g-testbed-part-1/">{TITLE}</a></h2><p>Platform architecture, 5G signal processing and channel estimation, followed by transport, live-traffic, conducted phase-calibration and multi-user experiments.</p><div class="actions"><a class="button" href="publications/5g-testbed-part-1/">Read the article</a><a class="button secondary" href="publications/5g-testbed-part-1/eight-channel-5g-testbed.pdf">PDF</a></div><p class="meta">Technical report · Version 1.0 · <a href="https://doi.org/{DOI}">DOI: {DOI}</a></p></div><img src="publications/5g-testbed-part-1/assets/testbed.jpg" alt="The NVIDIA Spark host and eight-channel P151Q radio testbed"></div></section><section><h2>About this series</h2><p class="lead">Part I establishes the hardware and software platform and documents its initial measurements. Later articles will focus on calibration, channel estimation, multi-user reception and real-time signal processing.</p><p>Each report distinguishes measured results from hypotheses and states the configuration, method and limits of its experiments.</p></section><section id="datasets"><h2>Datasets</h2><p><a href="datasets/">WirelessNN 5G NR PUSCH · 8 RX</a> — Explore four simultaneous uplink streams from two devices, download the measured grids and reproduce a receive-power chart.</p></section>{software_listing(projects)}
<section id="about"><h2>About Pavel’s SDR Lab</h2>
<p>I’m Pavel Uydanov, an independent researcher working on 5G receivers. I use software-defined radios and commercial devices to study how synchronization, channel estimation and interference affect the signals a base station can decode.</p>
<p>To reproduce an experiment, start with the <a href="#publications">technical reports</a> and <a href="datasets/">measured uplink data</a>. For questions about the testbed, <a href="https://github.com/upv/Pavel-s_SDR/issues">open a GitHub issue</a> and include your radio model and software version.</p>
<p><a href="https://orcid.org/0009-0008-0633-9570">ORCID</a> · <a href="https://scholar.google.com/citations?user=nDcXj2AAAAAJ">Google Scholar</a> · <a href="https://openalex.org/A5169386237">OpenAlex</a></p></section>
<section id="coverage"><h2>Media &amp; Coverage</h2>
<h3>Independent coverage</h3>
<p>RTL-SDR.com · December 21, 2026 · <a href="https://www.rtl-sdr.com/testing-a-5g-uplink-receiver-on-an-antsdr-e316-without-building-a-full-5g-network/">Testing a 5G uplink receiver on an ANTSDR E316 without building a full 5G network</a>. The experiment uses RF loopback to test the receiver with a known uplink waveform.</p>
<h3>Technical discussions by Pavel Uydanov</h3>
<ul><li>NVIDIA Developer Forums · <a href="https://forums.developer.nvidia.com/t/running-an-eight-channel-5g-sdr-testbed-on-dgx-spark-with-openairinterface-and-a-puzhi-p151q/392585">Running an eight-channel 5G testbed on DGX Spark with OpenAirInterface and a Puzhi P151Q</a></li>
<li>NVIDIA Developer Forums · <a href="https://forums.developer.nvidia.com/t/from-sionna-phy-to-real-world-5g-testbeds-an-experimental-platform-for-ai-native-ran-research/392588">From Sionna PHY simulations to real-world 5G testbeds</a></li>
<li>Sionna Discussions · <a href="https://github.com/NVlabs/sionna/discussions/1225">Comparing channel estimators on measured 5G uplink data</a></li></ul></section>'''
    (OUT/'index.html').write_text(shell("Pavel's SDR Lab | SDR & 5G research",LANDING_DESCRIPTION,BASE,landing,''))
    (OUT/'404.html').write_text(shell('Page not found | Pavel Uydanov','This page could not be found.',BASE+'404.html','<h1>Page not found</h1><p><a href="'+BASE+'">Return to publications</a></p>',BASE))
    (OUT/'.nojekyll').write_text('')
    if SEARCH_CONFIG.get('indexnow_key'):
        key = SEARCH_CONFIG['indexnow_key']
        (OUT / (key + '.txt')).write_text(key, encoding='utf-8')
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in [BASE,URL,BASE+'datasets/']+[canonical_url(p) for p in projects])+'</urlset>\n')
    print(json.dumps({'html_pages':5+len(projects),'diagrams':4,'source_bytes':len(source.encode()),'article_url':URL}))


if __name__ == '__main__':
    main()
