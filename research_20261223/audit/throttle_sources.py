"""Identify the exact already-false allocation throttle in preprocessed predictor code."""
from pathlib import Path
import csv,hashlib,os,re,subprocess,sys,tempfile
from cbp_probe import HERE,source_root,check
from cbp_sources import PIN
from prefix_probe import overlay
PAT=re.compile(r'if\s*\(\s*pred_taken\s*==\s*resolveDir\s*\)\s*if\s*\(\s*\(\s*MYRANDOM\s*\(\s*\)\s*&\s*31\s*\)\s*!=\s*0\s*\)\s*ALLOC\s*=\s*false\s*;')
def candidates(label,base,d):
    if label=='large':return base/'cbp2016_tage_sc_l_192kb.h'
    if label=='ball':return base/'cbp2016_tage_sc_l.h'
    if label=='runlts':return d/'my_cond_branch_predictor.cc'
    if label=='ros':return d/'tage_sc_l.h'
    if label=='tage':return d/'my_cond_branch_predictor.h'
    return d/'cbp2016_tage_sc_l.h'
def main():
    meta={r['label']:r for r in csv.DictReader(open(HERE/'cbp_archives.csv'))}
    source=source_root()/'large'
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('profile source version source_sha256 first_condition_line gate_line preprocessed_count'.split())
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        for name in ['large',*meta]:
            d=source if name=='large'else Path(tmp)/name
            if d!=source:
                d.mkdir();overlay(name,d,HERE/'.cbp_external')
                (d/'lib').symlink_to(source/'lib',target_is_directory=True)
            path=candidates(name,source,d)
            raw=path.read_bytes();text=raw.decode(errors='replace')
            marker=PAT.search(text);start=gate=''
            if marker:
                start=text.count('\n',0,marker.start())+1
                gate=text.count('\n',0,text.index('MYRANDOM',marker.start()))+1
            unit=d/('my_cond_branch_predictor.cc'if name=='runlts'else 'cond_branch_predictor_interface.cc')
            pp=subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-DNDEBUG','-w','-E','-P','-I',d,'-I',source,unit],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            check(pp.returncode==0,(name,pp.stderr[-1500:]))
            count=len(PAT.findall(pp.stdout.decode(errors='replace')))
            expected=name in ['large','ball','pip','runlts','mpp','csc','lvcp']
            check(count==int(expected) and bool(marker)==expected,(name,count,marker))
            version=PIN if name=='large' else meta[name]['name']
            writer.writerow([name,path.name,version,hashlib.sha256(raw).hexdigest(),start,gate,count])
if __name__=='__main__':main()
