from tiles_run import *
import collections
def main():
 exe=stage('align')
 for ds in ['server','spec26','spec','gtrace_v2','cbp0_0']:
  source=ROOT/f'replay-{ds}-64-64-0-0-runs.csv'
  by=collections.defaultdict(list)
  for r in csv.DictReader(source.open()):
    if r['mode']=='cross':by[r['name']].append(r)
  with (ROOT/f'align-{ds}.csv').open('w') as fo:
   print(','.join(r)+',verified,gap_min,gap_max,gh_equal,gh_near,imli_equal,branch_rate,macro_rate,overlap,offset_min,offset_max,gh_diff,offset_changes,source_taken,source_end,end',file=fo)
   for case,path,width,count,*_ in series(ds):
    rows=by[case]
    if not rows:continue
    ids=('src','dst','source_start','start','calls','invert')
    db=''.join(' '.join(r[k] for k in ids)+'\n' for r in rows)
    output=subprocess.check_output([exe,path,str(width),str(count)],text=True,input=db).splitlines()
    assert len(output)==len(rows)
    for row,extra in zip(rows,output):
     assert extra.split(',')[0]==row['ok']
     print(*row.values(),extra,sep=',',file=fo)
if __name__=='__main__':main()
