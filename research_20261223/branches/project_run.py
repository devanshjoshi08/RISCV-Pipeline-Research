from tiles_run import *
def main():
 p=argparse.ArgumentParser()
 p.add_argument('datasets',nargs='+')
 p.add_argument('--delay',type=int,default=64)
 p.add_argument('--match',default='.')
 p.add_argument('--exe',type=Path)
 a=p.parse_args()
 exe=a.exe or stage('project')
 for ds in a.datasets:
  cols='name,mode,total,base,covered,monitored,reads,projected,correct,cov_miss,extra,offers,wins,losses,proj_correct,proj_wrong,proj_extra,from_word'
  basefile=ROOT/f'tiles-C1-{ds}.csv'
  compare={r['name']:r for r in csv.DictReader(basefile.open()) if r['mode']=='cross' and r['closed']=='0'} if basefile.exists() else {}
  with (ROOT/f'project-{ds}-{a.delay}.csv').open('w') as fo:
   print(cols,file=fo)
   for case,path,width,count,*_ in series(ds):
    if not re.search(a.match,case):continue
    if ds=='spec26_phase2':count=1800000
    assert 0<count<=4000000
    cmd=[exe,path,*map(str,(width,count,a.delay)),case]
    rows=subprocess.check_output(cmd,text=True).strip().splitlines()
    assert len(rows)==10
    for row in rows:
      r=dict(zip(cols.split(','),row.split(','),strict=True))
      if case in compare and a.delay==64:
        z=compare[case]
        assert r['total']==z['branches'] and r['base']==z['misses'],(case,z,r)
      print(row,file=fo)
    print(ds,case,r['base'],r['cov_miss'],flush=True)
    fo.flush()
if __name__=='__main__':main()
