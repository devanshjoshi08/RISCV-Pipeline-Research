"""Verify archived aggregate joins, exact control records and replay coverage."""
import csv,gzip,hashlib,sys,subprocess
from pathlib import Path
from rank_compare import validate
def records(f):
    with open(f)as h:return list(csv.DictReader(h))
for f,cmd in [
    ('rank_results.csv',['rank_compare.py','--anchors','--active','rank_active.csv']),
    ('rank_trajectory.csv',['trajectory_compare.py'])]:
    r=subprocess.run([sys.executable,'-B']+cmd,stdout=subprocess.PIPE,check=True)
    validate(r.stdout==Path(f).read_bytes(),'aggregate mismatch',f)
if Path('pip_streams').is_dir():
    r=subprocess.run([sys.executable,'-B','trajectory_compare.py','--streams','pip_streams'],stdout=subprocess.PIPE,check=True)
    validate(r.stdout==Path('stream_hashes.csv').read_bytes(),'stream mismatch')
inputs={r['trace']:r for r in records('stream_hashes.csv')}
for file in ('perturb_pilot.csv','perturb_bundle.csv'):
    r=records(file);validate(len(r)==10,file)
    fingerprints={}
    for a in r:
        t=a['trace'];fingerprints.setdefault(t,a['warm_fingerprint'])
        validate(fingerprints[t]==a['warm_fingerprint'],t,'warmup')
        validate(int(a['trial_errors'])-int(a['baseline_errors'])==int(a['extra'])-int(a['repaired'])+int(a['direct_added']),t,'error accounting')
        if a['mode']=='noop':
            validate(a['stream_hash']==inputs[t]['sha256'],t,'no-op')
        else:
            validate(sum(int(v)for k,v in a.items()if k.startswith('flip_'))==int(a['extra'])+int(a['repaired']),t,'changed count')
            validate(int(a['unchanged_tail'])+int(a['macro'])+int(a['last_changed_after'])==2400000,t,'tail')
rr=records('tape_paired.csv');validate(len(rr)==16,'incomplete tape experiment',len(rr))
for t in sorted(set(x['trace']for x in rr)):
    pairs={(x['treatment'],int(x['threshold'])):x for x in rr if x['trace']==t}
    validate(len(pairs)==8,t,'unexpected intervention set')
    b=pairs['record',0];c=pairs['replay',0]
    schedule=gzip.decompress(Path(f'rng_tapes/{t}.stock.bin.gz').read_bytes())
    validate(len(schedule)==2400001*12 and hashlib.sha256(schedule).hexdigest()==b['tape_sha256'],t,'tape identity')
    counts=[2400001-schedule[i::12].count(255)for i in range(12)]
    validate(sum(counts)==int(b['draws']) and sum(counts[:6])==counts[3]==int(b['speculative_draws']),t,'site counts')
    validate(b['stream_hash']==c['stream_hash'] and c['common_raw_changed']==c['missing_from_trial']==c['tape_miss']=='0',t,'original replay')
    for seed in (700000,1600000):
        native=pairs['native',seed];taped=pairs['tape',seed]
        validate(taped['common_applied_changed']=='0',t,seed,'inexact replay')
        for (kind,s),row in pairs.items():
            if s!=seed:continue
            validate(row['preseed_sha256']==native['preseed_sha256'] and row['warm_fingerprint']==b['warm_fingerprint'],t,s,kind,'prefix')
            validate(int(row['tape_miss'])+int(row['native_common'])==int(row['draws']),t,s,kind,'coverage')
            validate(int(row['native_common'])+int(row['missing_from_trial'])==sum(counts),t,s,kind,'native coverage')
    print(t,'draws by phase and site',counts)
print('Trajectory checks passed')
frozen=records('rng_frozen.csv')
validate(len(frozen)==16,'incomplete callback ablations')
for a in frozen:
    if a['rng']=='original':
        mode='record'if a['mode']=='noop'else 'native'
        q,=[x for x in rr if x['trace']==a['trace']and x['treatment']==mode and x['threshold']==a['threshold']]
        for k in ['input_sha256','stream_hash','baseline_errors','trial_errors','changed_duration','cycle_delta','extra','repaired']:
            validate(q[k]==a[k],a['trace'],k,'native cross-check')
        if a['mode']=='delay':validate(a['first_draw_kind']=='history',a['trace'],'first divergence')
    if a['rng']=='local':validate(a['changed_equal_position']==a['changed_tokens']=='0',a['trace'],'slot consistency')
    if a['rng']=='latched':validate(a['changed_tokens']=='0',a['trace'],'unstable history tokens')
print('Callback-phase controls passed')
