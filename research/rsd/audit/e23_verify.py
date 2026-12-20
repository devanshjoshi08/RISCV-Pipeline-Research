"""Verify the E23 RSD grid against raw files, architectural references and E22 anchors."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import geometric_mean
import re
from hashlib import sha256
import e22_verify as v

v.TABLE['wg']=7
from e22_verify import ROOT,rows,check
STANDARD=('ct30','ct31','ct32','ct33')
SECOND=('wg30','wg31','cl30','cl31','ct8','ct9')
GRID={'stage23':STANDARD,'ageclear':STANDARD[:2],'inputA':STANDARD[:2],'inputB':STANDARD[:2],
      'secondary':SECOND,'unseen23':STANDARD,'unseenSweep':STANDARD[:2],'unseenAlt':(*SECOND,'ct0')}
SWEEP={'ageclear','unseenSweep'}


def extra_refs(folder,size,scratch=None):
    fields=('branches.csv','reference.csv','manifest.csv')
    if scratch:
        for f in fields:
            check((scratch/f).read_bytes()==(folder/f).read_bytes(),f)
    branch,reference,manifest,stock=({r['program']:r for r in rows(folder/f)}
                                      for f in (*fields,'stock.csv'))
    check(len(stock)==size and stock.keys()==branch.keys()==reference.keys()==manifest.keys(),folder)
    out={}
    for p,b in branch.items():
        r,s,m=reference[p],stock[p],manifest[p]
        regs=[int(x,16) for x in r['x0_through_x31'].split()]
        check(len(regs)==32 and regs[10]==int(r['a0'],16)==0x600d0001,p)
        check(regs[0]==int(r['corrupt_a0'],16)==0,p)
        check(s['status']=='PASS' and s['registers']=='32' and s['a0']==r['a0'] and int(s['pc'],16)==0x1004,p)
        check(s['instructions']==r['instructions']==b['instructions']==m['instructions'],p)
        check(b['sha256']==s['sha256']==m['hex_sha256'],p)
        if scratch:
            check(sha256((scratch/(p+'.hex')).read_bytes()).hexdigest()==b['sha256'],p)
            check([int(x,16) for x in (scratch/(p+'.regs')).read_text().split()]==regs+[0x1004],p)
        out[p]=(folder,b,regs+[0x1004]+[0]*32)
    return out


def source(root):
    src=root/'e23a/Processor/Src'
    old=root/'e22a/Processor/Src'
    for f in ['tage.hpp','smaller.hpp','loop.hpp','models.hpp','FetchUnit/FetchUnitTypes.sv']:
        check((src/f).read_bytes()==(old/f).read_bytes(),f)
    for f in ['compact/tage.hpp','compact/loop.hpp','baselines/models.hpp']:
        check((src/Path(f).name).read_bytes()==(ROOT/f).read_bytes(),f)
    rtl=(src/'FetchUnit/Gshare.sv').read_text()
    check((ROOT/'synthesis/phase.svh').read_text() in rtl,'phase implementation')
    expected={8:(10,5,2,1),9:(10,6,2,1),31:(30,22,2,1),32:(30,22,2,3),
              33:(30,22,1,1),34:(30,22,2,2)}
    actual={int(m):tuple(map(int,s.split(','))) for m,s in
            re.findall(r'(\d+): return phase_next\(h,y,([0-9,]+)\);',rtl)}
    check(actual==expected,'history map')
    for s in ['30: return {h[28:0],y};','assert(historyMode>=30 || nextBrGlobalHistory[29:10]==0);',
              'assert(historyMode>=30 || br.globalHistory[29:10]==0);',
              'advance(nextBrGlobalHistory,brPredTaken[i])',
              'advance(port.brResult[i].globalHistory,port.brResult[i].execTaken)',
              'nextBrGlobalHistory = port.brResult[i].globalHistory;',
              'e22_update(tableMode,br.brAddr,br.globalHistory,br.execTaken);',
              'taggedDir[i]<=e22_read(tableMode,pcIn+i*INSN_BYTE_WIDTH,nextBrGlobalHistory);',
              'serve(deferred[headPtr]);','if (phtWE[i]) serve(port.brResult[i]);']:
        check(s in rtl,s)
    wide=(src/'wide.hpp').read_text()
    for s in ['4 * 256 * 4','0x3fffffffu','((h & 3u) << 6)','(h & 255u)',
              'h ^ (h >> 8) ^ (h >> 16) ^ (h >> 24)']:
        check(s in wide,s)
    direction=(src/'direction.cpp').read_text()
    for s in ['if(m==7)return wide.predict(p,h);','if(m==7)wide.train(p,h,y);',
              'if(m==1)return normal.predict(p,h);','if(m==1||m==5)normal.train(p,h,y);',
              'if(m==4||m==6)trimmed.train(p,h,y);','if(m==4||m==5)adjunct.train(p,y);']:
        check(s in direction,s)
    obj=src.parent/'Project/Verilator/obj_dir'
    sites=[r for f in obj.glob('VTestMain___024root*.cpp')
           if (r:=re.findall(r'e22_(read|update)_TOP\(vlSelfRef',f.read_text()))]
    check(sites==[['read','update','update','update']],sites)
    print('Verified mode map, predictor files, update dispatch and generated DPI call order.')


def verify(root):
    source(root)
    dev=v.references()
    unseen=extra_refs(ROOT/'unseen',8,opt.unseen)
    check(set(dev).isdisjoint(unseen),'program overlap')
    refs={'inputA':extra_refs(ROOT/'extended/pair-a',7,opt.pairs/'pair-a'),
          'inputB':extra_refs(ROOT/'extended/pair-b',7,opt.pairs/'pair-b')}
    for pair in rows(ROOT/'extended/pairs.csv'):
        p=pair['program']
        a,b=[(opt.pairs/f'pair-{q}'/(p+'.text')).read_bytes() for q in ('a','b')]
        check(a==b and sha256(a).hexdigest()==pair['text_sha256'],p)
    print('Both input images have identical code within each of the seven pairs.')
    out={}
    for stage,models in GRID.items():
        programs=refs.get(stage,unseen if stage.startswith('unseen') else dev)
        jobs={p+'_'+m:(p,m) for p in programs for m in models}
        paths={f.name:f for f in (root/stage).iterdir() if f.is_dir()}
        check(paths.keys()==jobs.keys(),stage)
        normalized='sweep' if stage in SWEEP else 'native'
        records={}
        for name,(p,m) in jobs.items():
            try:
                rec,_=v.verify(paths[name],normalized,p,m,programs[p],{})
            except Exception as exc:
                raise ValueError((stage,name,exc)) from exc
            records[p,m]=rec
        for summary in (root/stage/'summary.csv',ROOT/'e23'/(stage+'.csv')):
            raw=rows(summary)
            check(len(raw)==len(jobs) and {r['program']+'_'+r['model']+r['mode'] for r in raw}==jobs.keys(),summary)
            for r in raw:
                key=r['program'],r['model']+r['mode']
                check({k:str(n) for k,n in records[key].items()}==r,(summary,key))
        out[stage]=records
        print(stage,len(records),'passed',len(programs),'programs',sum(int(r[1]['instructions']) for r in programs.values()),
              'instructions',sum(int(r[1]['conditional']) for r in programs.values()),'conditional per mode',
              'peak',max(r['peak'] for r in records.values()),'pending',sum(r['pending'] for r in records.values()))
    for stage,f in [('stage23','primary'),('ageclear','sweep')]:
        prior=[r for r in rows(ROOT/'e22'/(f+'.csv')) if r['model']=='ct' and r['mode']=='30']
        check(len(prior)==18,stage)
        for r in prior:
            check({k:str(n) for k,n in out[stage][r['program'],'ct30'].items()}==r,(stage,r['program']))
    print('All 36 raw-30 anchors reproduce E22. Total jobs',sum(map(len,out.values())))
    return out


def delta(label,batch,new='ct31',base='ct30',omit=()):
    progs=sorted({p for p,_ in batch}-set(omit))
    pairs=[(batch[p,new],batch[p,base]) for p in progs]
    ratios=[a['cycles']/b['cycles'] for a,b in pairs]
    diffs=[a['direction_miss']-b['direction_miss'] for a,b in pairs]
    loo=[geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(len(progs))]
    def signs(xs):
        return '/'.join(map(str,[sum(x<0 for x in xs),sum(x==0 for x in xs),sum(x>0 for x in xs)]))
    equal=sum(all(a[k]==b[k] for k in a if k not in ('mode','model')) for a,b in pairs)
    print(label,new,'vs',base,f'cycles {geometric_mean(ratios)-1:+.5%}',signs([x-1 for x in ratios]),
          f'LOO {min(loo)-1:+.5%} {max(loo)-1:+.5%}',f'direction {sum(diffs):+}',signs(diffs),
          f'aggregate ties {equal}')
    if label in ('stage23','unseen23','inputA','inputB','unseenSweep','unseenAlt'):
        print('  ',', '.join(f"{p} {a['cycles']-b['cycles']:+}/{d:+}"
              for p,(a,b),d in zip(progs,pairs,diffs) if a['cycles']!=b['cycles'] or d) or 'all equal')


def report(out):
    print('Signs are wins/ties/losses. Individual differences are cycles/direction errors.')
    for key in ('stage23','ageclear','inputA','inputB','unseen23','unseenSweep'):
        batch=out[key]
        delta(key,batch)
        if key in ('stage23','unseen23'):
            delta(key,batch,base='ct32')
            delta(key,batch,base='ct33')
            delta(key+' period-one',batch,new='ct33')
            delta(key+' no-age',batch,new='ct32')
            if key=='unseen23':
                for omit in (('cover','duff'),('cover','duff','expint'),('cover','duff','expint','stringsearch1')):
                    delta('omit '+','.join(omit),batch,omit=omit)
            else:
                delta('omit edn,statemate,fdct,aha-compress',batch,omit=('edn','statemate','fdct','aha-compress'))
    for key in ('secondary','unseenAlt'):
        batch=out[key].copy()
        if key=='secondary':
            for r in rows(ROOT/'e22/primary.csv'):
                if r['model']=='ct' and r['mode']=='0':
                    batch[r['program'],'ct0']={k:v if k in ('program','model','sha256') else int(v) for k,v in r.items()}
        for x,y in [('wg31','wg30'),('cl31','cl30'),('ct8','ct0'),('ct9','ct0')]:
            delta(key,batch,x,y)
    pairs=sorted({p for p,_ in out['inputA']})
    ratios=[geometric_mean(out[k][p,'ct31']['cycles']/out[k][p,'ct30']['cycles']
                           for k in ('inputA','inputB')) for p in pairs]
    print('Input pairs, equal weight by program',f'{geometric_mean(ratios)-1:+.5%}')
    for p in ('fdct','tarai'):
        for model in STANDARD[:2]:
            a,b=[out[k][p,model] for k in ('inputA','inputB')]
            check(a['sha256']!=b['sha256'] and all(a[k]==b[k] for k in a if k!='sha256'),(p,model))
    print('FDCT and tarai have distinct input images and equal aggregate metrics between A and B in both modes.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('--pairs',type=Path,default=Path('/tmp/rsd-extended-batch'))
    ap.add_argument('--unseen',type=Path,default=Path('/tmp/rsd-unseen-e23/batch'))
    opt=ap.parse_args()
    report(verify(opt.root))
