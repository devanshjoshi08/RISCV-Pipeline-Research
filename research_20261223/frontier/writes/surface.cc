#include "dyad.hh"
#include "../cross/v2.hh"
#include <iostream>
#include <vector>
#include <algorithm>
using namespace dyad;
using namespace std;
struct Store{u64 a;int n,i,r,ctrl,cond;bool valid;};
struct Load{u64 a;int n,i;};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,width,total_load,total_store,bytes,wide,span,aligned,adjacent,join,cross,overlap_younger,overlap_older,cross_read,all_intervening,same_region,ctrl,cond,maxrange\n";return 0;}
    assert(argc==5);
    int n=atoi(argv[3]),warm=atoi(argv[4]);
    v2::Stream trace(argv[1]);vector<Store>stores;vector<Load>loads;
    int ctrl=0,cond=0,nload=0,nstore=0,bytes=0;
    for(int i=0;i<n;++i){
        const auto&z=trace.next();
        ctrl+=z.bytes[8]!=0;cond+=z.bytes[8]&&z.bytes[120]==2;
        if(z.address(0)){
            loads.push_back({z.address(0),z.size(0),i});
            nload+=i>=warm;
        }
        if(z.address(4)){
            int len=z.size(4);
            stores.push_back({z.address(4),len,i,int(loads.size()),ctrl,cond,!z.address(0)&&natural(z.address(4),len)});
            nstore+=i>=warm;bytes+=len*(i>=warm);
        }
    }
    for(int width:{16,32,64}){
        int wide=0,span=0,aligned=0,adj=0,join=0,cross=0,ctr=0,cn=0,longest=0;
        vector<unsigned char>mark(n);
        for(int q=0;q<int(stores.size());++q){
            auto&b=stores[q];if(b.i<warm)continue;
            wide+=b.n>width;span+=(int(b.a%width)+b.n>width);
            aligned+=b.valid;
            if(!b.valid||b.n>width)continue;
            int lo=q;u64 used=dyad::span(b.a%width,b.n);
            for(int p=q-1;p>=max(0,q-3);--p){
                auto&a=stores[p];if(!a.valid||a.n>width||a.a/width!=b.a/width)break;
                auto z=dyad::span(a.a%width,a.n);if(z&used)break;
                lo=p;used|=z;
                if(p+1==q){
                    adj++;ctr+=b.ctrl>a.ctrl;cn+=b.cond>a.cond;
                    cross+=b.r>a.r;
                }
                join++;longest=max(longest,b.i-a.i);
            }
            if(lo==q)continue;
            for(int j=lo;j<q;++j)for(int k=stores[j].r;k<stores[j+1].r;++k){
                auto&l=loads[k];auto&m=mark[l.i];m|=1;
                m|=(l.a/width<=b.a/width&&(l.a+l.n-1)/width>=b.a/width)?2:0;
                for(int p=lo;p<=q;++p){
                    auto&a=stores[p];if(l.a<a.a+a.n&&a.a<l.a+l.n)m|=p<=j?4:8;
                }
            }
        }
        int younger=0,older=0,both=0,between=0,region=0;
        for(int i=warm;i<n;++i){auto v=mark[i];younger+=bool(v&8);older+=bool(v&4);both+=(v&12)==12;between+=bool(v&1);region+=bool(v&2);}
        cout<<argv[2]<<','<<n-warm<<','<<width<<','<<nload<<','<<nstore<<','<<bytes<<','<<wide<<','<<span<<','<<aligned<<','<<adj<<','<<join<<','<<cross<<','<<younger<<','<<older<<','<<both<<','<<between<<','<<region<<','<<ctr<<','<<cn<<','<<longest<<'\n';
    }
}
