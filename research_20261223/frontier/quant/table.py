import csv,statistics,sys,itertools
def report(file,keys,names=()):
 d=list(csv.DictReader(open(file)))
 print('name',*keys)
 for name,vals in itertools.groupby(d,lambda x:x.get('run','all')):
  if names and name not in names:continue
  rows=list(vals)
  print(name,*[round(statistics.mean(float(r[k]) for r in rows),5)for k in keys])
if __name__=='__main__':
 report('layout.csv','Hw Hcenter Hside Hside_scale Hside_last Hu_w Hu_center Hu_side'.split())
 report('awq_trials.csv','ideal sol80 sol88 sol96 sol104 sol112 sol120'.split())
 report('bf_trials.csv','entropy huff zip wide tree fit solved rawslot'.split())
 report('joint_trials.csv','solved mean rawbpw zip_local zip_direct packed_same'.split(),['joint128.4','joint512.4','wire3.32'])
 report('direct_trials.csv','solve direct packeddirect localzip zipdesired zip12direct'.split(),sys.argv[1:]or ['dir0.3','dir0.4','dir2.3','dir2.4','mesh26.53761','mesh26.88103'])
