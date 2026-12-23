#include "../../frontier/cut/model.hh"
using namespace cut;
struct Site{int flag=0,a=0,b=0,parent=0;bool readwrite=false,affected=false;};
int main(int argc,char**argv){
    int n=atoi(argv[4]),warm=atoi(argv[5]);
    Graph g(n,384,6,10,2);g.read(argv[1],false,false);
    vector<Site> flags(n+1);
    Source source(argv[1]);Rec r;
    int at[Regs]={};
    U branch=0,errors=0,mixed=0,down=0,bad=0,data=0,cc=0,later=0,near=0;
    for(int i=1;i<=n;i++){
        assert(source.read(r)&&r.pc==g.recs[i].pc);
        bool read=find(r.in,r.in+r.nin,64)!=r.in+r.nin;
        auto&s=flags[i];
        if(read){s.flag=at[64];
            if(r.nout==1&&r.out[0]==64){
                int operand=0;
                for(int j=0;j<r.nin;j++)if(r.in[j]!=64){
                    if(++operand==1)s.a=at[r.in[j]];
                    else s.b=at[r.in[j]];
                }
                assert(operand<=2);
                s.readwrite=true;
                mixed+=i>warm;
            }
            if(r.kind==3&&r.nin==1&&flags[s.flag].readwrite){
                s.affected=true;
                if(i>warm){
                    down++;bad+=g.recs[i].miss;
                    auto &a=flags[s.flag];
                    int flag=g.times[a.flag].done,source=max(g.times[a.a].done,g.times[a.b].done);
                    int begin=g.times[s.flag].ren+2;
                    if(g.recs[i].miss){
                        data+=source>max(begin,flag);cc+=flag>max(begin,source);
                        later+=max(source,flag)>begin+3;near+=s.flag==i-1;
                    }
                }
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65)at[r.out[j]]=i;
        if(i>warm&&r.kind==3){branch++;errors+=g.recs[i].miss;}
    }
    cout<<"name,mode,roi,cycles,branches,errors,mixed,affected,bad,data_late,cc_late,late,adjacent\n";
    vector<Time>timer(n+1);
    for(string mode:{"ref","early","first","fold","flip"}){
        for(int i=1;i<=n;i++){
            auto&s=flags[i];
            auto t=g.step(i,timer,(mode=="flip"&&flags[i-1].affected)?0:-1);
            if(mode=="ref")assert(t.ret==g.times[i].ret);
            if(s.readwrite&&(mode=="early"||mode=="first")){
                int c=timer[s.flag].done,a=max(timer[s.a].done,timer[s.b].done);
                t.done=mode=="early"?t.ren:min(t.done,max(t.ren+2,min(c,a))+1);
            }
            if(s.affected&&mode=="fold")t.done=t.ren;
            // Retirement still waits for unmodified completion.
            timer[i]=t;
        }
        cout<<argv[2]<<','<<mode<<','<<n-warm<<','<<timer[n].ret-timer[warm].ret;
        for(auto x:{branch,errors,mixed,down,bad,data,cc,later,near})cout<<','<<x;
        cout<<'\n';
    }
}
