"""Independent per-shuffle paired statistics. No assumption of independent handshakes."""
from statistics import median as med
from collections import defaultdict
from csv import DictReader,writer
from pathlib import Path
arms=['str_x','stp_x','str_q','stp_q','first','none','scalar_all','ends']
ctrl=['default','strong','acquire_fence','sequential_fence','isb','nop32','address','ldp_x','ldr_q','ldp_d','ldr_x','ldr_q_rev','q0','q16','q32','q48']
byte=['ldr_q','two_ldr_x','ldp_x','ldr_x_high','ldr_x_low','ldr_w','dmb','dsb','add64','add256']
pref=['default','pldl1keep','pldl1strm','pldl2keep','last','upper_x','upper_b','plus32','first','last_post']
with Path('m5summary.csv').open('w')as f:
 out=writer(f)
 out.writerow('test variant nruns offsets med_test_ns med_control_ns med_delta_ns med_ratio positive_over_10pct min_ratio max_ratio'.split())
 for name,labels in [('align',arms),('persist',arms),('control',ctrl),('byte',byte),('byte128',byte),('pref',pref)]:
    result=defaultdict(lambda:defaultdict(dict))
    for r in DictReader(open(f'm5{name}.csv')):
       z=result[int(r['kind'])][int(r['trial'])]
       assert int(r['offset'])not in z
       z[int(r['offset'])]=float(r['ns'])
    for k,runs in sorted(result.items()):
       if labels==byte:
          offsets=range(9,16) if k==4 else range(1,4)if k==5 else range(1,8) if k in (1,3) else range(1,16)
       elif labels==pref:offsets=range(1,16)
       else:offsets=[8,72]
       dif=[];rat=[];c=[];a=[]
       for m in runs.values():
          assert len(m)==(64 if labels in (byte,pref) else 16)
          control=lambda j:m[j+32]
          dif.append(med(m[j]-control(j) for j in offsets))
          rat.append(med(m[j]/control(j) for j in offsets))
          c.append(med(control(j) for j in offsets));a.append(med(m[j]for j in offsets))
       out.writerow([name,labels[k],len(runs),len(offsets),*[round(med(q),4)for q in [a,c,dif,rat]],sum(r>1.1 for r in rat),round(min(rat),4),round(max(rat),4)])
