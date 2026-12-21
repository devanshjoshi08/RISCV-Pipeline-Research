#!/usr/bin/env python3
"""Independent audit of sweep completeness, ratios, references and preservation."""
import csv,hashlib,itertools,json,math,re
from pathlib import Path
D=Path(__file__).resolve().parent; root=D.parents[1]
m=json.loads((D/'manifest.json').read_text()); rows=list(csv.DictReader((D.parent/'parameter_sweep.csv').open()))
keys=[c['key'] for c in m['configs']]; names=m['benchmark_names']; stages=[6,7,8]; designs=['baseline','sgf']
index={(r['key'],int(r['stage']),r['design'],r['benchmark']):r for r in rows}
assert len(rows)==len(index)==900
assert set(index)==set(itertools.product(keys,stages,designs,names))
ref={(int(r['stage']),r['design'],r['benchmark']):r for r in csv.DictReader((D.parent/'results_verilator.csv').open())}
for (key,stage,design,name),r in index.items():
 base=index[key,stage,'baseline',name];sgf=index[key,stage,'sgf',name];current=index['p64_h6_b32',stage,design,name]
 for f in ['instructions','branches','checksum']:
  assert r[f]==base[f]==current[f],(key,stage,design,name,f)
 assert math.isclose(float(r['mpki']),1000*int(r['mispredictions'])/int(r['instructions']),rel_tol=1e-14)
 assert math.isclose(float(r['cpi']),int(r['cycles'])/int(r['instructions']),rel_tol=1e-14)
 assert math.isclose(float(r['matched_sgf_speedup']),int(base['cycles'])/int(sgf['cycles']),rel_tol=1e-14)
 assert math.isclose(float(r['speedup_over_current_same_design']),int(current['cycles'])/int(r['cycles']),rel_tol=1e-14)
 if key=='p64_h6_b32':
  for f in ['cycles','instructions','branches','mispredictions','checksum']:assert r[f]==ref[stage,design,name][f]
 for f in ['pht_depth','history_bits','btb_depth','ras_depth','conf_filter']:assert base[f]==sgf[f]
 for r2 in [r]:
  log=D/'logs'/f"{key}_{stage}_{design}_{name}.log"
  match=re.search(r'RESULT cycles=(\d+) instructions=(\d+) branches=(\d+) mispredictions=(\d+) checksum=([0-9a-fA-F]+)',log.read_text());assert match
  assert list(map(int,match.groups()[:4]))==[int(r[f]) for f in ['cycles','instructions','branches','mispredictions']]
  assert int(match[5],16)==int(r['checksum'],16)
old=json.loads((D/'preexisting_tracked_hashes.json').read_text())
changed=[p for p,h in old.items() if not (root/p).is_file() or hashlib.sha256((root/p).read_bytes()).hexdigest()!=h]
audit={'tracked_files_checked':len(old),'changed_preexisting_files':changed,'all_preserved':not changed,'rows_verified':len(rows),'matched_pairs_verified':len(rows)//2,'current_reference_rows_verified':60,'csv_matches_raw_logs':True,'metrics_and_ratios_verified':True}
(D/'preservation_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
assert not changed,changed
print(json.dumps(audit,indent=2))
