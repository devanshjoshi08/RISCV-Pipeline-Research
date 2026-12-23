// Partial-operand screen. No current-branch outcome or unready comparison value is
// consumed by reference. Record both true operands for retrospective opportunity analysis.
#include "../memory/cbp.h"
#include "../branches/refbp.h"
struct V {u64 val=0,writer=0;int when=-1;u8 reg=255;bool is_load=false;};
struct Cmp {V x,y;u64 pc=0;int n=-1;};
#include "examples.h"
int main(int argc,char**argv){
    if(argc!=6)return 1;
    Reader rdr(argv[1]);Inst a;
    int n=0,delay=stoi(argv[4]),warm=stoi(argv[5]);
    Reference bp(delay,true,0);
    V regs[66];Cmp c;u64 expect=0;
    FILE* out=fopen(argv[2],"wb");if(!out)throw runtime_error(argv[2]);
    long cond=0,conditional=0,miss=0,cc=0,cc_m=0,paired=0,paired_m=0,neq=0,neq_m=0,invalid=0;
    long partial[5]{},pmiss[5]{},both[5]{},bmiss[5]{};
    int L[]={4,16,32,64,128};
    while(rdr.next(a)){
        if(n&&a.pc!=expect){fill(begin(regs),end(regs),V{});c=Cmp{};invalid++;}
        expect=a.branch()?a.target:a.pc+4;
        if(a.branch()){
            static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
            Macro m;m.pc=a.pc;m.taken=a.taken;m.target=a.target;m.type=types[a.type];
            auto g=bp.at(m,n);
            if(a.type==3){
                conditional++;bool roi=n>=warm;bool wrong=g.pred!=bool(a.taken);
                cond+=roi;miss+=wrong&&roi;
                if(a.nin==1&&a.src[0]==64&&c.n>=0){
                    cc+=roi;cc_m+=wrong&&roi;
                    if(c.x.when>=0&&c.y.when>=0&&c.x.reg!=c.y.reg&&n-c.n<65536){
                        paired+=roi;paired_m+=wrong&&roi;
                        neq+=roi&&c.x.val!=c.y.val;neq_m+=roi&&wrong&&c.x.val!=c.y.val;
                        bool livex=regs[c.x.reg].when==c.x.when,livey=regs[c.y.reg].when==c.y.when;
                        int ax=n-c.x.when,ay=n-c.y.when;
                        u8 bits=(livex?1:0)|(livey?2:0)|(c.x.is_load?4:0)|(c.y.is_load?8:0);
                        Example e{a.pc,c.pc,c.x.val,c.y.val,u32(n),ax,ay,uint16_t(n-c.n),u8(g.pred),a.taken,u8(g.confidence),c.x.reg,c.y.reg,bits};
                        if(fwrite(&e,sizeof(e),1,out)!=1)throw runtime_error("write");
                        if(roi)for(int i=0;i<5;i++){
                            bool x=livex&&ax>=L[i],y=livey&&ay>=L[i];
                            if(x!=y)partial[i]++,pmiss[i]+=wrong;
                            if(x&&y)both[i]++,bmiss[i]+=wrong;
                        }
                    }
                }
            }
        }
        for(int k=0;k<a.nout;k++)if(a.dst[k]==64){
            c=Cmp{};c.pc=a.pc;c.n=n;
            if(a.nin==2&&a.src[0]<32&&a.src[1]<32){
                c.x=regs[a.src[0]];c.y=regs[a.src[1]];
            }
        }
        for(int k=0;k<a.nout;k++){
            u8 r=a.dst[k];if(r<32)regs[r]={a.value[k],a.pc,n,r,a.load()&&a.base!=r};
        }
        ++n;
    }
    if(fclose(out)||n!=2400000)throw runtime_error("count");
    cout<<argv[3]<<","<<n<<","<<conditional<<","<<invalid<<","<<cond<<","<<miss<<","<<cc<<","<<cc_m<<","<<paired<<","<<paired_m<<","<<neq<<","<<neq_m;
    for(int i=0;i<5;++i)cout<<","<<partial[i]<<","<<pmiss[i]<<","<<both[i]<<","<<bmiss[i];
    cout<<"\n";
}
