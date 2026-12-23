#include "../../frontier/cut/model.hh"
#include "family.hh"
using namespace cut;
struct Target {
    int old=0,a=0,b=0;
    bool active=false,viaOld=false,viaData=false,firstOld=false,firstData=false;
};
struct Report {
    fam::Class rules;
    int seen=0,bad=0,valid=0,possible=0,errors=0,firstErrors=0;
    int brancherr=0,viaOld=0,viaData=0,correctOld=0,correctData=0,appliedOld=0,appliedData=0;
};
int main(int argc,char**argv){
    int n=atoi(argv[4]),warm=atoi(argv[5]);Graph g(n,384,6,10,2);g.read(argv[1],false,false);
    vector<Target> selected(n+1);
    Source src(argv[1]);Rec r;
    int at[Regs]={};U val[Regs]={};
    map<U,Report> sites;
    fam::Case pending;Target old;U parent=0,last=0;
    bool ready=false;
    int total=0,miss=0,errors=0;
    for(int i=1;i<=n;i++){
        assert(src.read(r)&&r.pc==g.recs[i].pc);
        if(r.pc!=last){fill_n(at,Regs,0);ready=false;}
        last=r.br()?r.target:r.pc+4;
        if(r.kind==3&&i>warm){total++;errors+=g.recs[i].miss;}
        if(ready&&r.pc==parent+4&&r.kind==3&&r.nin==1&&r.in[0]==64&&at[64]==i-1){
            pending.taken=r.taken;
            auto&s=sites[parent];auto&cl=s.rules;
            if(i<=warm)cl.train(pending);
            else {
                s.seen++;s.bad+=g.recs[i].miss;
                if(cl.eligible()){
                    auto q=cl.query(pending);
                    s.valid++;s.possible+=q.any;
                    s.errors+=!q.valid;s.firstErrors+=!q.firstValid;s.brancherr+=!q.branchOK;
                    s.viaOld+=q.literal;s.viaData+=q.data;
                    bool exactOld=true,exactData=true;
                    for(auto&rule:cl.candidates)for(int j=0;j<15;j++)if((cl.branches>>j)&1){
                        exactOld&=fam::test(j,rule.literal)==pending.taken;
                        exactData&=fam::test(j,rule.calc(pending))==pending.taken;
                    }
                    s.correctOld+=q.literal&&exactOld;s.correctData+=q.data&&exactData;
                    auto&t=selected[i];t=old;t.active=true;t.viaOld=q.literal;t.viaData=q.data;
                    t.firstOld=q.firstLiteral;t.firstData=q.firstData;
                    if(g.recs[i].miss){miss++;s.appliedOld+=t.viaOld;s.appliedData+=t.viaData;}
                }
            }
        }
        ready=false;
        if(r.kind==0&&r.nout==1&&r.out[0]==64&&r.nin>=2&&r.nin<=3&&find(r.in,r.in+r.nin,64)!=r.in+r.nin){
            ready=true;pending={};old={};parent=r.pc;
            for(int j=0;j<r.nin;j++){
                int x=r.in[j];if(x!=65&&!at[x])ready=false;
                if(x==64){pending.old=val[x];old.old=at[x];}
                else{
                    if(x>=31&&x!=65)ready=false;
                    if(pending.count++){old.b=at[x];pending.b=val[x];}
                    else{old.a=at[x];pending.a=val[x];}
                }
            }
            pending.observed=r.v[0].lo;
            assert(!ready||(pending.old>=0&&pending.old<16&&pending.observed<16));
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){at[r.out[j]]=i;val[r.out[j]]=r.v[j].lo;}
    }
    if(getenv("SITES")){
        cout<<"name,pc,samples,trainT,candidates,bits,guard,literal,imm,wide,add,swap,seen,bad,valid,possible,errors,firstErr,branchErr,viaOld,viaData,correctOld,correctData,applyOld,applyData,families\n";
        for(auto&[pc,s]:sites){
            auto&cl=s.rules;fam::Rule a=cl.candidates.empty()?fam::Rule{}:cl.candidates[0];
            cout<<argv[2]<<','<<hex<<pc<<dec<<','<<cl.samples<<','<<cl.nt<<','<<cl.candidates.size()<<','<<cl.branches<<','<<a.guard<<','<<a.literal<<','<<a.immediate<<','<<a.wide<<','<<a.add<<','<<a.swap;
            for(int x:{s.seen,s.bad,s.valid,s.possible,s.errors,s.firstErrors,s.brancherr,s.viaOld,s.viaData,s.correctOld,s.correctData,s.appliedOld,s.appliedData})cout<<','<<x;
            cout<<',';
            if(cl.eligible())for(auto &f:cl.candidates)
                cout<<f.guard<<'/'<<f.literal<<'/'<<f.immediate<<'/'<<f.wide<<'/'<<f.add<<'/'<<f.swap<<'|';
            cout<<'\n';
        }
        return 0;
    }
    cout<<"name,mode,roi,cycles,branches,errors,selected,old,data,both,oldSaved,dataSaved,ticks\n";
    vector<Time> times(n+1);
    for(string mode:{"ref","old","data","both","plus","minus","first","full"}){
        int oldCount=0,dataCount=0,both=0,oldSaved=0,dataSaved=0,ticks=0;
        for(int i=1;i<=n;i++){
            auto t=g.step(i,times);
            auto&a=selected[i];
            if(a.active&&g.recs[i].miss){
                int flag=times[a.old].done,data=max(times[a.a].done,times[a.b].done);
                bool viaOld=a.viaOld,viaData=a.viaData;
                if(mode=="first"){viaOld=a.firstOld;viaData=a.firstData;}
                if(mode=="full")viaOld=viaData=true;
                if(mode=="ref")assert(t.ret==g.times[i].ret);
                oldCount+=viaOld;dataCount+=viaData;both+=viaOld&&viaData;
                if(mode=="ref")viaOld=viaData=false;
                if(mode=="old")viaData=false;
                if(mode=="data")viaOld=false;
                int cost=mode=="plus"?3:mode=="minus"?1:2;
                int pathOld=viaOld?max(t.ren+2,flag)+cost:INT_MAX;
                int pathData=viaData?max(t.ren+2,data)+cost:INT_MAX;
                if(min(pathOld,pathData)<t.done){
                    bool choose=pathOld<=pathData;
                    oldSaved+=choose;dataSaved+=!choose;ticks+=t.done-min(pathOld,pathData);
                    t.done=min(pathOld,pathData);
                }
            }
            times[i]=t;
        }
        cout<<argv[2]<<','<<mode<<','<<n-warm<<','<<times[n].ret-times[warm].ret<<','<<total<<','<<errors<<','<<miss<<','<<oldCount<<','<<dataCount<<','<<both<<','<<oldSaved<<','<<dataSaved<<','<<ticks<<'\n';
    }
}
