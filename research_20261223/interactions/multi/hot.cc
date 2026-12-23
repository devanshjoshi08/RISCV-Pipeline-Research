#include "../../frontier/trace.hh"
#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
struct Site{
    U pc=0;int count=0,nz=0,delta=0,n=0,conflicts=0,example=0,k=0,kind=0,d=0;
    int ids[3]{};
    Val sample[4]{},prev{};
};
int main(int argc,char**argv){
    Source in(argv[1]);Rec r;Val v[Regs]{};bool known[Regs]{};
    unordered_map<U,Site> samples;
    int warm=400000,tot=atoi(argv[3]);
    for(int i=0;i<tot;i++){
        assert(in.read(r));
        if(i>=warm&&r.nout==1&&r.out[0]>=32&&r.out[0]<64&&r.kind!=1&&r.kind!=2){
            int d=r.out[0],s=-1;
            bool all=r.nin<=3;
            for(int j=0;j<r.nin;j++){
                int q=r.in[j];all&=known[q]||q==65;
                if(q==d)s=j;
            }
            if(s!=-1){
                auto&h=samples[r.pc];h.pc=r.pc;h.count++;h.nz+=r.v[0].hi!=0;h.delta+=h.prev.hi!=r.v[0].hi;h.prev=r.v[0];
                if(all&&(!h.example||!h.sample[0].hi)){
                    h.example=i;h.n=r.nin;h.kind=r.kind;h.d=d;h.k=s;h.sample[0]=r.v[0];
                    for(int j=0;j<h.n;j++){h.ids[j]=r.in[j];h.sample[j+1]=v[r.in[j]];}
                }
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){v[r.out[j]]=r.v[j];known[r.out[j]]=true;}
    }
    vector<Site> a;for(auto&[k,p]:samples)a.push_back(p);
    sort(a.begin(),a.end(),[](auto&x,auto&y){return x.count>y.count||(x.count==y.count&&x.pc<y.pc);});
    cout<<"name,pc,count,high,change,macro,kind,d,src0,src1,src2,result,a,b,c\n";
    for(auto&s:a){
        cout<<argv[2]<<",0x"<<hex<<s.pc<<dec<<","<<s.count<<","<<s.nz<<","<<s.delta<<","<<s.example<<","<<s.kind<<","<<s.d;
        for(int j=0;j<3;j++)cout<<","<<(j<s.n?s.ids[j]:-1);
        for(auto x:s.sample)cout<<","<<hex<<setfill('0')<<setw(16)<<x.hi<<setw(16)<<x.lo<<dec;
        cout<<"\n";
    }
}
