#include "refbp.h"
struct Op{
    u64 pc=0,target=0;
    Type type=NONE;
    bool taken=false,pred=false,read=false,flags=false,changes=false,memory=false,opaque=false;
    bool miss()const{return pred!=taken;}
};
struct Shape {
    int count=0,length=0;
    u64 second=0;
    bool safe=false,flags=false,memory=false;
    bool operator==(const Shape&x)const{return length==x.length&&second==x.second&&safe==x.safe&&flags==x.flags&&memory==x.memory;}
};
struct Entry {u64 target=0;Shape shape;bool varying=false;int bias=1;};
struct Counts {
#define STATS(F) F(branches) F(misses) F(ntbad) F(links) F(common) F(adjacent) F(memory) F(pure) F(dead) F(stale) F(near) F(aerr) F(berr) F(anyunique) F(cleanunique) F(deadunique) F(nta) F(ntab) F(nta_clean) F(nta_dead) F(nta_adj) F(takenA) F(takenA_clean) F(takenA_dead) F(takenA_bias) F(takenA_adj) F(drop2) F(drop2pure) F(drop2dead) F(readflags) F(alive)
#define DECL(k) int k=0;
STATS(DECL)
#undef DECL
void print(const char*name,int n){
    cout<<"name,n";
#define LABEL(k) cout<<","#k;
STATS(LABEL)
#undef LABEL
    cout<<"\n"<<name<<','<<n;
#define FIELD(k) cout<<','<<k;
STATS(FIELD)
#undef FIELD
    cout<<'\n';
}
};
int main(int argc,char**argv){
    assert(argc==6);
    int width=atoi(argv[3]),n=atoi(argv[4]),warm=atoi(argv[5]),flag=width?25:64;
    vector<Op>ops(n);
    Input input(argv[1],width,n);Reference bp(64);
    Counts z;
    for(int i=0;i<n;i++){
        auto p=input.bytes.data()+input.pos;
        auto m=input.next();
        auto&o=ops[i];o.pc=m.pc;o.target=m.target;o.type=m.type;o.taken=m.taken;
        if(width){
            for(int k=16;k<64;k++)o.memory|=p[k]!=0;
            for(int k=12;k<16;k++)o.read|=p[k]==flag;
        }else{
            auto kind=p[8];o.memory=kind==1||kind==2;
            int at=9+(o.memory?10+(kind==2):0)+(m.type==NONE?0:1+8*m.taken);
            for(int k=0;k<p[at];k++)o.read|=p[at+k+1]==flag;
        }
        for(int j=0;j<m.nout;j++){o.flags|=m.dst[j]==flag;o.changes|=m.dst[j]!=flag;}
        o.opaque=m.type==NONE&&!m.nout;
        if(m.type!=NONE){
            auto g=bp.at(m,i);o.pred=g.pred;
            if(i>=warm&&m.type==COND){z.branches++;z.misses+=o.miss();z.ntbad+=o.miss()&&!o.taken;}
        }
    }
    auto shape=[&](int i){
        Shape s;if(ops[i].type!=COND||ops[i].taken)return s;
        s.safe=!ops[i].changes&&!ops[i].memory&&!ops[i].flags;
        for(int k=i+1;k<n&&k<=i+8;k++){
            auto&x=ops[k];auto len=x.pc-ops[k-1].pc;
            if(width?(len>15||len==0):len!=4)return Shape{};
            s.safe&=!x.memory&&!x.changes&&!x.opaque;
            s.memory|=x.memory;
            s.flags|=x.flags;
            if(x.type!=NONE){
                if(x.type!=COND)return Shape{};
                s.second=x.pc;s.length=k-i;s.count=1;return s;
            }
        }
        return Shape{};
    };
    auto dead=[&](int exit){
        for(int i=exit;i<n&&i<exit+64;i++){
            if(ops[i].read)return false;
            if(ops[i].flags)return true;
        }
        return false;
    };
    unordered_map<u64,Entry> seen;
    vector<unsigned char> tags(n);
    for(int i=0;i<n;i++){
        int j=i-128;
        if(j>=0&&ops[j].type==COND){
            auto&o=ops[j];auto&h=seen[o.pc];
            h.bias=clamp(h.bias+(o.taken?1:-1),0,3);
            if(o.taken){h.varying|=h.target&&h.target!=o.target;h.target=o.target;}
            else{auto s=shape(j);if(s==h.shape)s.count+=h.shape.count;h.shape=s;}
        }
        auto&o=ops[i];if(i<warm||o.type!=COND)continue;
        auto prev=seen.find(o.pc);
        if(prev==seen.end())continue;
        auto&pa=prev->second;
        auto&s=pa.shape;
        if(s.count<2||!s.second||pa.varying||!pa.target)continue;
        auto partner=seen.find(s.second);
        if(partner==seen.end())continue;
        auto&pb=partner->second;
        if(!pb.target||pb.varying)continue;
        z.links++;
        if(pa.target!=pb.target)continue;
        int k=i+s.length;
        if(o.taken?(o.target!=pa.target):(!(shape(i)==s)||k>=n||(ops[k].taken&&ops[k].target!=pa.target))){z.stale++;continue;}
        z.common++;z.adjacent+=s.length==1;z.memory+=s.memory;z.near+=(s.second>>5)==(o.pc>>5);
        bool ok=s.safe;
        bool unused=ok&&(!s.flags||dead(o.taken?i+1:k+1));
        z.pure+=ok;z.dead+=unused;z.readflags+=ok&&s.flags;z.alive+=ok&&!unused;
        auto tag=[&](int q){
            if(!ops[q].miss())return;
            if(!(tags[q]&1))z.anyunique++;
            if(ok&&!(tags[q]&2))z.cleanunique++;
            if(unused&&!(tags[q]&4))z.deadunique++;
            tags[q]|=1|(ok?2:0)|(unused?4:0);
        };
        tag(i);z.aerr+=o.miss();
        if(o.taken){
            if(!o.miss())continue;
            z.takenA++;z.takenA_clean+=ok;z.takenA_dead+=unused;z.takenA_bias+=unused&&pb.bias>1;z.takenA_adj+=unused&&s.length==1;
        }else{
            tag(k);auto&b=ops[k];z.berr+=b.miss();
            if(o.miss()){
                z.nta++;
                if(b.taken){z.ntab++;z.nta_clean+=ok;z.nta_dead+=unused;z.nta_adj+=unused&&s.length==1;}
            }
            if(o.miss()&&b.miss()){z.drop2++;z.drop2pure+=ok;z.drop2dead+=unused;}
        }
    }
    z.print(argv[2],n-warm);
}
