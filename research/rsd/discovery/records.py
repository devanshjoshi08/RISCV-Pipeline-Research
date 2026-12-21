"""Package or verify the post-E21 runs. No third-party binaries in the archive."""
import argparse,csv,hashlib,io,tarfile,re

from pathlib import Path
if not __debug__: raise RuntimeError('run with checks')
root=Path(__file__).resolve().parents[1]
stages={
 22:'anchors primary controls alternate sweep matmult0 matmult64681',
 23:'stage23 ageclear inputA inputB secondary unseen23 unseenSweep unseenAlt',
 24:'rtlorig rtlinputB rtlunseen',
 25:'loopsDev loopsNew',
 26:'shiftold4 shiftold64 shiftold256 shiftext4 shiftext64 shiftext256 shiftpad4 shiftpad64 shiftpad256 repeated',
 27:'guardNew guardDev',
 29:'hardNew hardDev clearNew clearDev',
 30:'gehlNew gehlDev'}
def load(f):
    with f.open() as stream:return list(csv.DictReader(stream))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def make(dst,tasks,run):
    with tarfile.open(dst,'x:xz',preset=1) as t:
        for job,row in tasks.items():
            src=run/job
            assert digest(src/'code.hex')==row['sha256']
            for name in ('code.sha256','reg.out.hex','serial.out.txt','sim.log'):
                data=(row['sha256']+'  code.hex\n').encode() if name=='code.sha256' else (src/name).read_bytes()
                entry=tarfile.TarInfo(job+'/'+name)
                entry.size=len(data)
                t.addfile(entry,io.BytesIO(data))
def references():
    paths=[('workloads/reference','e12/branch_reference'),('holdout/reference','e12/branch_holdout')]
    for d in ['extended','extended/long','extended/pair-a','extended/pair-b','unseen']+['e26/pad'+str(i) for i in (4,64,256)]:
        paths.append((d+'/reference',d+'/branches'))
    for pad in (4,64,256):
        for kind in ('ext','old'):
            stem=f'e16/{pad}/{kind}-'
            paths.append((stem+'reference',stem+'branches'))
    ref={}
    for rg,br in paths:
        regs={r['program']:r for r in load(root/(rg+'.csv'))}
        for r in load(root/(br+'.csv')):
            expect=regs.pop(r['program'])
            assert expect['instructions']==r['instructions'] and not int(expect['corrupt_a0'],16)
            words=[int(x,16) for x in expect['x0_through_x31'].split()]
            key=(r['program'],r['sha256'])
            assert ref.setdefault(key,(words,r))==(words,r)
        assert not regs
    return ref
def verify(dst,tasks,stage):
    refs=references()
    with tarfile.open(dst,'r|xz') as t:
        for job,r in tasks.items():
            def read(name):
                f=t.next();assert f.name==job+'/'+name
                return t.extractfile(f).read().decode()
            assert read('code.sha256')==r['sha256']+'  code.hex\n'
            words=[int(x,16) for x in read('reg.out.hex').split()]
            assert len(words)==65 and words[0]==0 and words[10]==0x600d0001 and words[32:]==[0x1004]+[0]*32
            expected,b=refs[r['program'],r['sha256']]
            assert expected==words[:32]
            assert r['instructions']==b['instructions'] and r['conditional']==b['conditional']
            assert int(r['jumps_before_goal'])==int(b['jal_before_goal'])+int(b['jalr_before_goal'])
            assert int(r['accepted'])==int(r['serviced'])+int(r['pending'])
            assert int(r['unmatched'])==int(r['overflow'])==0
            assert not read('serial.out.txt')
            full=read('sim.log'); s=full[-4096:]
            assert 'Simulation result: pc_goal' in s and 'Assertion failed' not in full
            table={'g10':0,'hybrid':0,'tagged':0,'ct':1,'gh':2,'ya':3,'cl':4,'xl':5,'cb':6,'wg':7}
            assert f"E22 {r['mode']} {table[r['model']]}\n" in full[:1024]
            assert re.search(r'^SETTING -?[0-9]+ [0-9]+ ([01])$',full[:1024],re.M)[1]==r['sweep']
            for name,k in [('Elapsed cycles','cycles'),('Num of committed RISC-V-ops','instructions'),('Num of branch prediction misses','branch_recoveries'),('Num of memory dependency prediction misses','memory_recoveries'),('Num of branch prediction misses detected on decode','decode_flushes')]:
                assert re.search('^'+name+': +([0-9]+)$',s,re.M)[1]==r[k],(job,k)
            for name,fields in [('RETIRE_STATS','conditional direction_miss target_miss jumps_before_goal jump_miss_before_goal unmatched'),('SERVICE_STATS','accepted serviced pending peak overflow queued provider_changed provider_skipped'),('HYBRID_STATS','updates disagreements global_correct'),('MODEL_EVENTS','reads writes')]:
                assert re.search('^'+name+' ([0-9 ]+)$',s,re.M)[1].split()==[r[k] for k in fields.split()],job
            if stage==24 or job.startswith('hard'):
                assert 'E24_COUNTS '+r['reads']+'\n' in s
                assert full.count('\nSITE ')==int(r['conditional'])
        assert t.next() is None
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--save',type=Path,help='location of raw experiment directories')
    p.add_argument('--stages',type=int,nargs='+',default=list(stages))
    a=p.parse_args()
    for stage in a.stages:
        tasks={}
        for group in stages[stage].split():
            expected=load(root/f'e{stage}'/(group+'.csv'))
            for r in expected:
                job=group+'/'+r['program']+'_'+r['model']+r['mode']
                assert job not in tasks
                tasks[job]=r
            if a.save:
                assert expected==load(a.save/group/'summary.csv')
                assert len(expected)==len(list((a.save/group).glob('*/sim.log')))
        dst=root/f'e{stage}/records.tar.xz'
        if a.save:make(dst,tasks,a.save)
        verify(dst,tasks,stage)
        print(f'E{stage}',len(tasks),'raw jobs checked',flush=True)
if __name__=='__main__':main()
