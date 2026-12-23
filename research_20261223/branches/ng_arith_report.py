from ng_summary import *
def main():
 aliases=['Gap','Amask64','Azero32','Awide','Araw','Awide','Awide2']
 rows=[]
 stock=read(sorted(pl.Path().glob('ng-Gap-0-*.csv')))
 targets=['sierra.a.3','dacapo-spring','723.llvm_r.sp1','web_0_0']
 delayed={}
 for i,label in enumerate(aliases):
    delay=64 if i>=5 else 0
    results=read(sorted(pl.Path().glob(f'ng-{label}-{delay}-*.csv')))
    for k,r in results.items():
      if k[1] not in targets:continue
      ref=int(r['stock']['ref']);key=int(r['key2']['miss']);base=int(stock[k]['stock']['ref'])
      exact=int(r['exact']['miss']) if 'exact' in r else None
      if label=='Awide' and delay==64:delayed[k]=ref
      rows.append([label,delay,k[1],base,ref,base-ref,ref-exact if exact!=None else '',ref-key,delayed[k]-key if label=='Awide2' else ''])
 with open('ng_arith.csv','w') as f:
    w=csv.writer(f);w.writerow(['variant','delay','case','nominal','stock','stock_delta','exact','key2','net_vs_full_delayed']);w.writerows(rows)
 for mode in dict.fromkeys((r[0],r[1]) for r in rows):
    selected=[r for r in rows if tuple(r[:2])==mode]
    print(*mode,len(selected),'nominal,variant,delta,exact,key2,net_delayed',*[sum(int(v[i]) for v in selected) if all(v[i]!='' for v in selected) else None for i in range(3,9)])
if __name__=='__main__':main()
