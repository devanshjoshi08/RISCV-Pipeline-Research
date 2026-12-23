"""Cross-check selective Pythia interventions after the all-greedy stop control."""
from warm_gate import *
from warm_match import compare
def replay(t):
    s=(HERE/'warm_event.hh').read_text()
    s=subst(s,'#include <vector>','#include <vector>\n#include <tuple>\n#include <map>')
    s=subst(s,' context c{};',r''' context c{};
 std::map<std::tuple<uint64_t,uint64_t,uint64_t>,context> donor;
 unsigned matched=0,missed=0,suppress=0,inject=0,replace=0;
 auto signature(const context& p){return std::make_tuple(p.id,p.pc,p.va);}''')
    k='   fetch=fopen("schedule","wb");pf=fopen("pf","wb");assert(fetch&&pf);'
    s=subst(s,k,k+r'''
   if(policy==2){
     auto tape=fopen("ref_pf","rb");assert(tape);context entry;
     while(fread(&entry,sizeof(entry),1,tape))if(entry.type==0){
       auto ok=donor.emplace(signature(entry),entry);
       assert(ok.second&&entry.id&&entry.pc&&entry.va);
     }
     assert(feof(tape));fclose(tape);
   }''')
    k='   c.implemented=policy==1?false:natural;'
    s=subst(s,k,k+r'''
   if(policy==2&&c.type==0){
     auto it=donor.find(signature(c));
     if(it!=donor.end()){
       ++matched;
       c.implemented=it->second.native;c.draw=it->second.draw;
       suppress+=natural&&!c.implemented;inject+=c.implemented&&!natural;
       replace+=natural&&c.implemented&&c.draw!=draw;
       donor.erase(it);
     }else ++missed;
   }
   if(policy==3&&c.warm&&natural){++suppress;c.implemented=false;}''')
    k='   fclose(fetch);fclose(pf);'
    s=subst(s,k,k+r'''
   auto f=fopen("matched","w");assert(f);
   fprintf(f,"%u,%u,%u,%u,%u,%u\n",matched,missed,suppress,inject,replace,unsigned(donor.size()));fclose(f);''')
    (t/'warm_event.hh').write_text(s)
    return build(t)
def decode(x):
    return list(struct.iter_unpack('<4Q2I4BI',x[1]))
def compare_to_ref(a,b):
    for j,(m,n) in enumerate(zip(a,b)):
        if m[9] and m[7]:print('warm_draw',j,*m[:6],m[6],m[10],*n[:6],n[6],n[10],sep=',',file=sys.stderr)
    for key in [[0,1,2,6],[3],[4],[10]]:
        i=next((j for j,(m,n)in enumerate(zip(a,b))if any(m[z]!=n[z] for z in key)),None)
        if i is not None:print('first',key,i,a[i],b[i],file=sys.stderr)
def one(t,exe,a,p):
    result=run(t,exe,a,p)
    print('coupled',p,a,(t/'matched').read_text().strip(),sep=',',file=sys.stderr,flush=True)
    if p==0 or (p==2 and a==0):
        reference=next(x for x in csv.DictReader((HERE/'warm_gate.csv').open())if int(x['policy'])==0 and int(x['alt_stops'])==a)
        assert sha(t/'schedule')==reference['fetch'] and sha(t/'pf')==reference['pf']
    return result
def main():
    assert sha(HERE/'WARM_MATCH.md')==(HERE/'warm_match.sha256').read_text().split()[0]
    print((HERE/'warm_gate.csv').read_text().splitlines()[0],flush=True)
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=replay(t);inputs(t)
        a=one(t,exe,0,0);(t/'ref_pf').write_bytes(a[1])
        b=one(t,exe,1,0);compare_to_ref(decode(a),decode(b))
        for p in [2,3]:
            x=one(t,exe,0,p);y=one(t,exe,1,p);analyse(p,x,y)
if __name__=='__main__':main()
