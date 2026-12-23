#include "common.hh"
using namespace regcheck;
struct Previous{int at=-1;U val=0,pc=0;int a=0,b=0;};
struct Check {
    U tested=0,different=0,unchanged=0,bad=0,alias=0,rotated=0,exclusive=0,fullsrc=0,subsrc=0,subboth=0;
    U aliaspairs=0;
    int samples=0;
    void observe(const int *last,int lo,int x,int y,U old,U now){
        tested++;different+=now!=old;
        if(last[x]>=lo||(y&&last[y]>=lo))return;
        unchanged++;if(now==old)return;bad++;
        bool good=false,has_full=false,has_sub=false;
        int match=0;
        for(int shift=0;shift<16;shift++){
            bool any=false;
            for(int src:{x,y}){
                if(!src)continue;
                auto s=id(src);int key=parent(src,shift);
                for(int t=3;t<=82;t++){
                    if(last[t]<lo||!gpr(t)||key!=parent(t,shift)||!(s.reads&id(t).writes))continue;
                    any=true;
                    if(!shift){
                        has_full|=full(src);has_sub|=!full(src);good=true;
                        if(t>=27)aliaspairs|=1ULL<<(t-27);
                        if(src>=27)aliaspairs|=1ULL<<(src-27);
                    }
                }
            }
            if(shift)match+=any;
        }
        alias+=good;rotated+=match;exclusive+=good&&!match;
        fullsrc+=has_full;subsrc+=has_sub;subboth+=has_full&&has_sub;
    }
    static void header(std::string prefix){
        for(std::string field:{"tested","changed","stable","bad","explained","rotated_sum","exclusive","fullsrc","subsrc","mixed","aliases"})
            std::cout<<","<<prefix<<"_"<<field;
    }
    void print()const{
        for(auto v:{tested,different,unchanged,bad,alias,rotated,exclusive,fullsrc,subsrc,subboth,U(std::popcount(aliaspairs))})
            std::cout<<","<<v;
    }
};
int main(int argc,char**argv){
    assert(argc>=4);int total=argc>4?atoi(argv[4]):1000000;
    bool pair=argc>5&&atoi(argv[5]);
    Data data(argv[1],total);
    std::unordered_map<U,Previous> loads,cmps;
    int last[256];std::fill_n(last,256,-1);
    Check a,b;
    U src=0,dst=0,fulls=0,fulld=0,subs=0,subd=0,sub8=0,sub16=0,sub32=0,all=0,flag=0,rip=0,apx=0,aflag=0,arip=0,branch=0,memory=0,high=0,top=0,subops=0;
    for(int n=0;n<total;n++){
        auto&r=data.q[n];
        bool haspart=false;
        for(bool output:{false,true}){
            auto*arr=output?r.dst:r.src;
            for(int j=0;j<(output?2:4);j++){
                auto x=arr[j];if(!x)continue;
                (output?dst:src)++;
                if(full(x))(output?fulld:fulls)++;
                if(gpr(x)&&!full(x)){
                    (output?subd:subs)++;haspart=true;
                    all|=1ULL<<(x-27);
                    int size=std::popcount(id(x).reads);sub8+=size==1;sub16+=size==2;sub32+=size==4;
                }
                if(x>=83&&x<=98)apx++;
            }
        }
        subops+=haspart;
        if(r.rd[0]||r.wr[0]){memory++;high+=std::max(r.rd[0],r.wr[0])>0xffffffffULL;}
        top+=r.ip>=0x8000000000000000ULL;
        if(r.br){branch++;flag+=r.has(25);rip+=r.has(26,true);aflag+=r.has(41);arip+=r.has(42,true);}
        // Repeated one-base loads. Restrict to GPR inputs with identical PC and operand ID.
        if(!r.br&&r.rd[0]&&!r.rd[1]&&!r.wr[0]&&gpr(r.src[0])&&(!r.src[1]||(pair&&gpr(r.src[1])))&&!r.src[2]&&!r.src[3]){
            int x=r.src[0],y=r.src[1];auto &p=loads[r.ip];
            if(p.at>=0&&n-p.at<=128&&p.a==x&&p.b==y)a.observe(last,p.at,x,y,p.val,r.rd[0]);
            p={n,r.rd[0],0,x,y};
        }
        // Pure GPR-to-flags compare/test immediately followed by a flags-only conditional.
        if(r.br&&r.has(25)&&r.has(26,true)&&n&&last[25]==n-1&&(!data.v2||data.kind[n]==2)){
            auto &q=data.q[n-1];bool plain=true;
            for(auto z:r.src)if(z&&z!=25&&z!=26)plain=false;
            if(plain&&!q.br&&!q.rd[0]&&!q.wr[0]&&q.dst[0]==25&&!q.dst[1]&&gpr(q.src[0])&&(!q.src[1]||gpr(q.src[1]))&&!q.src[2]){
                int x=q.src[0],y=q.src[1];
                auto &p=cmps[r.ip];
                if(p.at>=0&&n-1-p.at<=128&&p.pc==q.ip&&p.a==x&&p.b==y)b.observe(last,p.at,x,y,p.val,r.tk);
                p={n-1,r.tk,q.ip,x,y};
            }
        }
        for(auto x:r.dst)if(x)last[x]=n;
    }
    std::cout<<"suite,name,n,version,src,dst,fulls,fulld,subs,subd,sub8,sub16,sub32,subids,subops,branches,flags,rip,apx,aflags,arip,memory,high,top";
    Check::header("ea");Check::header("cond");std::cout<<"\n";
    std::cout<<argv[3]<<","<<argv[2]<<","<<total<<","<<data.v2;
    for(U v:{src,dst,fulls,fulld,subs,subd,sub8,sub16,sub32,U(std::popcount(all)),subops,branch,flag,rip,apx,aflag,arip,memory,high,top})std::cout<<","<<v;
    a.print();b.print();std::cout<<"\n";
}
