"""Compare fixed active merge windows, no per-trace tuning of candidate."""
from hidden_report import *
from statistics import median
def get(label,stem='hidden'):
 return data(pathlib.Path('.').glob(f'{stem}-{label}-*.csv')) if stem=='hidden' else {}
def margin(label):
 r={}
 for file in pathlib.Path('.').glob(f'margin-{label}-*.csv'):
    ds=file.stem.split('-',2)[-1]
    for z in csv.DictReader(open(file)):
       key=ds,z.pop('case'),int(z.pop('packed'));m=modes[int(z.pop('mode'))]
       r.setdefault(key,{})[m]={k:int(v) for k,v in z.items()}
 return r
def runs(label='X'):
 v=get(label);z=margin(label);pilot={k[:2] for k in get('P')}
 counts={(r['dataset'],r['case']):int(r['roi']) for r in csv.DictReader(open('panel.csv'))}
 out=[]
 for k,w in sorted(v.items()):
    if len(w)<5 or k not in z:continue
    if any(m not in w for m in ['nr_skip','nr_hitsc','visible','tv_only','ta_vis']):continue
    for m in w:
      assert z[k][m]['miss']==w[m]['miss'] and z[k][m]['hits']==w[m]['hits']
    b=w['nr_skip'];c=w['nr_hitsc']
    d={'suite':k[0],'case':k[1],'packed':k[2],'pilot':int(k[:2] in pilot),'roi':counts.get(k[:2],0)}
    for field in ['hits','n','miss','target','hidden','stable','evicted','ntmiss','tkmiss']:d[field]=b[field]
    d.update({'applied':c['miss'],'gain':b['miss']-c['miss'],'nt_gain':b['ntmiss']-c['ntmiss'],'tk_gain':b['tkmiss']-c['tkmiss']})
    for m in ['visible','tv_only','ta_vis']:d[m]=w[m]['miss']-c['miss']
    for f in ['tage','warm1','warm8','warm32','best1','best8','best32']:d[f]=z[k]['nr_skip'][f]-c['miss']
    d['tage_net']=z[k]['nr_skip']['tage']-z[k]['nr_hitsc']['tage']
    d['prior_sc_net']=z[k]['nr_skip']['tage']-b['miss'];d['new_sc_net']=z[k]['nr_hitsc']['tage']-c['miss']
    out.append(d)
 return out
def report(label='X'):
 q=runs(label)
 if not q:return
 if len(q)==72:
   with open(f'hidden-summary-{label}.csv','w') as f:
      w=csv.DictWriter(f,fieldnames=list(q[0]));w.writeheader();w.writerows(q)
 fields='miss target gain nt_gain tk_gain visible tv_only ta_vis warm1 warm8 warm32 best1 best8 best32 tage_net'.split()
 print('suite n + - medMPKI',' '.join(fields))
 for group in ['pilot','rest','all',*sorted({r['suite'] for r in q})]:
    z=[r for r in q if group in (r['suite'],'all','pilot' if r['pilot'] else 'rest')]
    if not z:continue
    vals=[r['gain']*1000/r['roi'] for r in z if r['roi']]
    print(group,len(z),sum(r['gain']>0 for r in z),sum(r['gain']<0 for r in z),'%.4f'%(median(vals) if vals else float('nan')),*[sum(r[f] for r in z) for f in fields])
 return q
if __name__=='__main__':
 for label in sys.argv[1:] or ['X']:report(label)
