"""Assemble a portable evidence index and run checks on the extracted archive."""
from pathlib import Path
import hashlib,html,subprocess,sys,zipfile,re,tempfile,json
from evidence import entries,SHA
from layout import BASE,HOME,OUT
from pypdf import PdfReader
from urllib.parse import urlsplit
def escape(t): return html.escape(str(t))
doc="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Architecture review | Evidence index</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f6;color:#153047;font:16px/1.52 system-ui,sans-serif}
main{max-width:1030px;margin:auto;padding:26px 20px 70px}header{background:#102f43;color:white;border-top:6px solid #47b69e;padding:30px clamp(22px,5vw,54px);border-radius:10px}
h1,h2{font-family:Georgia,serif;line-height:1.25}h1{font-size:clamp(29px,4vw,39px);margin:12px 0}h2{margin:7px 0;color:#153047;font-size:25px}a{color:#00675f;text-underline-offset:3px}header a{color:#b7f1e7}p{margin:12px 0}b{font:700 13px/1.3 system-ui,sans-serif;letter-spacing:.06em}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:6px 18px;margin:20px 0}nav a{font-size:14px}section{background:white;padding:25px 27px;border:1px solid #d7e1e3;border-radius:9px;margin:16px 0;scroll-margin-top:18px}section:target{border-color:#00766d;box-shadow:inset 4px 0 #00766d}section b{color:#00746b}aside{float:right;font-size:14px}details{margin:7px 0;padding:7px 10px;background:#f2f6f6;overflow-wrap:anywhere}summary{cursor:pointer;font:14px/1.55 ui-monospace,monospace}pre{white-space:pre-wrap;font:14px/1.55 ui-monospace,monospace;overflow-wrap:anywhere}small{color:#435765}code{font-size:14px}li{margin:5px 0}
</style><main id="top"><header><b>RISC-V &nbsp; / &nbsp; REVIEW ONLY &nbsp; / &nbsp; 20 DEC 2026</b>
<h1>Evidence behind the comparisons</h1><p>Research is paused. These are records of completed work and frozen plans. The status in the handoff supersedes recommendations in older notes.</p>
<p><a href="../Research-Brief.pdf">One-page brief</a> &nbsp; / &nbsp; <a href="../Research-Handoff.pdf">Full report</a> &nbsp; / &nbsp; <a href="../SHA256SUMS">File digests</a></p></header>
<p>Each entry matches a report footer. Expand a file for a plain-text preview or open the original. Historical cross-references inside notes use the full repository. For the offline checks, run <code>python3 -B verify.py</code> from the extracted folder. No network or simulator is needed. The script checks the package, reconstructs two logged comparisons and tests selected arithmetic.</p>
<small>E1-E14 freeze 887f41b &nbsp; / &nbsp; research/rsd &nbsp; / &nbsp; Percentages use the denominator stated in each study.</small><nav>"""
assets={}
def add(name,b):
    assert name not in assets,name
    assets[name]=b
for n,(title,*_) in enumerate(entries,1):
    doc+=f'<a href="#E{n}"><b>E{n}</b> &nbsp; {escape(title)}</a>'
doc+='</nav>'
for n,(title,pages,note,files) in enumerate(entries,1):
    doc+=f'<section id="E{n}"><aside><a href="#top">Index</a></aside><b>E{n} &nbsp; / &nbsp; REPORT {pages}</b><h2>{escape(title)}</h2><p>{escape(note)}</p>'
    for f in files.split():
        path=BASE/f
        body=path.read_bytes()
        if not f.startswith('handoff/historical/'):
            assert subprocess.check_output(['git','show',SHA+':research/rsd/'+f],cwd=BASE)==body,f
        add('Evidence/files/'+f,body)
        assert not any(z in body for z in (b'/Users/',b'@utexas.edu')), f
        doc+=f'<details><summary>{escape(f)}</summary><p><a href="files/{f}">Open original</a> &nbsp; <small>{len(body):,} bytes</small></p>'
        if not f.endswith('.xz'):
            t=body.decode()
            if len(t)>12000:t=t[:12000]+'\n\n[Preview ends here. Open the original for all rows.]'
            doc+=f'<pre>{escape(t)}</pre>'
        else:doc+='<small>Compressed verification data. The offline script reads this file.</small>'
        doc+='</details>'
    doc+='</section>'
doc+='</main></html>'
add('Evidence/index.html',doc.encode())
add('verify.py',(HOME/'verify.py').read_bytes())
add('START-HERE.txt',("""RISC-V ARCHITECTURE REVIEW    /    PAUSED    /    20 DECEMBER 2026

1. Read Research-Brief.pdf and Research-Handoff.pdf.
2. Open Evidence/index.html in your browser. The E numbers match the PDF footers.
3. To check the extracted files, open a terminal here and run python3 -B verify.py.
   Use a standard Python 3 installation with lzma. The script runs the two local
   checkers in chains/equal and rejoin/fetch with no write options.
   No network, external packages, simulation or proprietary inputs are needed.

The archive contains selected unmodified tables, research notes, scripts and
compressed experiment outputs from research/rsd at """+SHA+""".
It omits raw benchmark traces, applications and the full simulator builds.
Links inside source notes may depend on the full repository. E15 contains separate historical aggregate tables and a fault log extract.
For clean-checkout commands see page 15. Earlier research plans do not authorize new runs.
""").encode())
web=set()
for name,np in [('Research-Handoff.pdf',17),('Research-Brief.pdf',1)]:
    path=OUT/name
    add(name,path.read_bytes())
    pdf=PdfReader(path)
    assert len(pdf.pages)==np
    for j,page in enumerate(pdf.pages,1):
        assert page.extract_text().strip() and len(page['/Annots'])>=2
        for annot in page['/Annots']:
            a=annot.get_object()
            if '/A' not in a: continue
            url=a['/A']['/URI']
            if url.startswith('https://'): web.add(url)
            else:
                assert url.startswith('Evidence/index.html#')
                assert 'id="'+urlsplit(url).fragment+'"' in doc
assert len(web)==14 and web<=set(json.loads((HOME/'sources.json').read_text()).values())
digests=''.join(hashlib.sha256(b).hexdigest()+'  '+k+'\n' for k,b in sorted(assets.items()))
add('SHA256SUMS',digests.encode())
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'Research-Review-Kit.zip'
    with zipfile.ZipFile(f,'w') as z:
        for k,v in sorted(assets.items()):
            info=zipfile.ZipInfo(k,(2026,12,20,23,25,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16
            z.writestr(info,v)
    with zipfile.ZipFile(f) as z:
        assert z.testzip() is None
        z.extractall(d)
    for url in re.findall('href="([^"]+)"',doc):
        if url.startswith('#'):assert 'id="'+url[1:]+'"' in doc
        else:assert (Path(d)/'Evidence'/url).is_file(),url
    subprocess.run([sys.executable,'-B','verify.py'],check=True,cwd=d)
    (OUT/f.name).write_bytes(f.read_bytes())
    print('Checks passed',len(assets),'archive members',len(web),'external reading links')
