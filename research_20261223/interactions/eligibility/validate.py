"""Input provenance, independent event accounting against simulator JSON and pilot table."""
from pathlib import Path
import hashlib,csv,gzip,json
here=Path(__file__).resolve().parent
root=here.parents[1]
src=root/'scratch/eligible'
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
raw=src/'gtrace_v2_tango_1508192.trace'
manifest,=[r for r in read(root/'inputs/gtrace_v2_prefix.csv') if r['name']=='tango']
compressed=root/'scratch/traces/gtrace_v2'/manifest['path']
assert checksum(compressed)==manifest['sha256']
with gzip.open(compressed,'rb') as f:
    assert raw.read_bytes()==f.read(1508192*64)
orig=checksum(raw)
stats=read(here/'replay.csv')
tage=read(here/'tage.csv')
types=['DIRECT_JUMP','INDIRECT','CONDITIONAL','DIRECT_CALL','INDIRECT_CALL','RETURN']
for row in read(root/'eligible/pilot.csv'):
    if row['case']!='tango':continue
    m=row['mode']
    def path(extension):return src/'pilot'/('tango_'+m+'.'+extension)
    j=json.loads(path('json').read_text())[0]['roi']
    c=j['cores'][0]
    assert row['trace_sha']==orig and row['bp_sha']==checksum(path('bp')) and row['block_sha']==checksum(path('hit'))
    assert row['roi_sha']==hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
    values={x['metric']:int(x['value']) for x in stats if x['mode']==m}
    t,=[x for x in tage if x['fixed']=='0'and x['policy']==m]
    for i,k in enumerate(types):assert values['miss_'+str(i)]==c['mispredict']['BRANCH_'+k]
    assert values['total_misses']==sum(c['mispredict'].values())==int(row['miss'])
    assert values['cond_misses']==int(row['cond'])
    assert values['redirected_hidden_n']+values['redirected_missing_t']==int(row['blocked_btb'])
    assert values['hits_wrong']==int(row['hit_err'])==int(t['hit_errors'])
    assert values['events']==int(t['events'])==int(row['events'])
    for key,new in [('roi',None),('hits','hits'),('missed_t','missing'),('hidden','hidden'),('eligible','eligible')]:
        if new:assert int(t[new])==int(row[key])
        else:assert sum(int(t[v]) for v in ['hits','missing','hidden'])==int(row[key])
    for item in ['instructions','cycles']:assert c[item]==int(row[item])
    print('checked',m,values['total_misses'],values['cond_misses'],values['redirected_hidden_n'],values['redirected_missing_t'],values['peak_contexts'])
