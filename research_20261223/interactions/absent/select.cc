#include "../../frontier/cut/model.hh"
using namespace cut;
struct Sources{
    int left=0,right=0,cc=0;
    unsigned char ndata=0;
    bool flags=false,valid=false,first=false,second=false;
};
enum Mode{REF,MOVE,CONDWAIT,EQUAL,PICK,BYPASS,TWO,ONE,ALL,N};
const char* tags[]={"ref","move","conditional","equal","pick","bypass","binary","unary","all"};
struct State{
    int samples=0,errors=0,change=0;U val=0;
};
int main(int argc,char**argv){
    int n=atoi(argv[3]),warm=n/3;
    Graph g(n,384,6,10,2);g.read(argv[1],false,false);
    vector<Sources> labels(n+1);
    unordered_map<U,State> learn;
    Source source(argv[1]);Rec r;
    U value[Regs]={};int at[Regs]={};
    for(int i=1;i<=n;i++){
        assert(source.read(r));assert(g.recs[i].pc==r.pc);
        if(r.alu()&&r.nout==1&&r.out[0]<31){
            auto&x=labels[i];x.valid=true;
            for(int k=0;k<r.nin;k++){
                int reg=r.in[k];
                if(reg==64){x.flags=true;x.cc=at[64];x.valid&=x.cc>0;continue;}
                if((reg>=31&&reg!=65)||(reg!=65&&!at[reg])){x.valid=false;break;}
                bool match=(reg==65?U(0):value[reg])==r.v[0].lo;
                int producer=reg==65?0:at[reg];
                if(!x.ndata){x.left=producer;x.first=match;}
                else if(x.ndata==1){x.right=producer;x.second=match;}
                else x.valid=false;
                x.ndata++;
            }
            if(x.valid&&!x.flags&&x.ndata==1){
                auto&t=learn[r.pc];t.errors+=!x.first;t.change+=t.samples&&t.val!=r.v[0].lo;
                t.val=r.v[0].lo;t.samples++;
            }
        }
        for(int k=0;k<r.nout;k++)if(r.out[k]!=65){at[r.out[k]]=i;value[r.out[k]]=r.v[k].lo;}
    }
    cout<<"name,mode,n,cycles,branch,errors,cc,cc_value,two_equal,ready_late,ccwait,sourcewait,changed,advanced,cycles_early\n";
    vector<Time> timer(n+1);
    for(int mode=REF;mode<N;mode++){
        U branch=0,errors=0,valid=0,hits=0,both=0,late=0,ccwait=0,srcwait=0,changed=0,advanced=0,lead=0;
        for(auto&e:g.events)if(e.i>warm){branch++;errors+=e.miss;}
        for(int i=1;i<=n;i++){
            auto&y=g.recs[i];auto&x=labels[i];
            auto t=g.step(i,timer);
            if(mode==REF)assert(t.ret==g.times[i].ret);
            int issue=t.ren+2,left=timer[x.left].done,right=timer[x.right].done,flag=timer[x.cc].done;
            bool selected=x.first||x.second;
            int taken=x.first&&x.second?min(left,right):x.first?left:right;
            bool eq=x.first&&x.second;
            if(i>warm&&x.valid&&x.ndata&&x.flags){
                valid++;hits+=selected;both+=eq;
                if(selected){
                    late+=t.done>t.ren+4;ccwait+=flag>max(issue,taken);
                    srcwait+=max(left,right)>max({issue,taken,flag});
                }
            }
            auto modify=[&](int out){
                assert(out<=t.done);
                if(i>warm){changed++;advanced+=out<t.done;lead+=t.done-out;}
                // The unmodified completion still constrains retirement for validation.
                t.done=out;
            };
            if(mode!=REF&&x.valid&&selected){
                bool exactMove=false;
                if(!x.flags&&x.ndata==1){
                    auto&stat=learn.at(y.pc);exactMove=!stat.errors&&stat.change>1&&stat.samples>=16;
                }
                if(exactMove||mode==ALL||(!x.flags&&x.ndata==1&&mode==ONE)||(!x.flags&&x.ndata==2&&mode==TWO)||(x.flags&&mode==BYPASS))modify(max(t.ren,taken));
                else if(x.flags&&mode==CONDWAIT)modify(max({issue,taken,flag})+1);
                else if(x.flags&&eq&&mode==EQUAL)modify(max({issue,left,right})+1);
                else if(x.flags&&mode==PICK)modify(max(issue,taken)+1);
            }
            timer[i]=t;
        }
        cout<<argv[2]<<","<<tags[mode]<<","<<n-warm<<","<<timer[n].ret-timer[warm].ret;
        for(auto v:{branch,errors,valid,hits,both,late,ccwait,srcwait,changed,advanced,lead})cout<<","<<v;
        cout<<"\n";
    }
}
