#define main direct_entry
#include "direct.cc"
#undef main
// Count cold lines per aligned interval, no prior reuse. Report 512*lines/coefficients.
// Raw values are exact exponent bytes. No model output or weight dtype transformations.
constexpr int widths[]={32,64,128,256,512,1024,2048,4096};
constexpr int NW=sizeof(widths)/sizeof(*widths);
using Counts=array<double,NW>;
static int lines(int lo,int hi){return hi<=lo?0:(hi+511)/512-lo/512;}
static string key;
static int n;
static void report(string mode,double bpw,double spill,double escape,double extra,Counts a,Counts b={}){
    cout<<key<<','<<mode<<','<<n<<','<<bpw<<','<<spill<<','<<escape<<','<<extra;
    for(int t=0;t<NW;t++)cout<<','<<a[t]*512/n;
    for(int t=0;t<NW;t++)cout<<','<<(b[t]?b[t]:a[t])*512/n;
    cout<<"\n";
}
struct Candidate {
    Fold f{4,4,128,53761,32,26};
    Codes c{4};
    bool solve(const uint8_t* e,int& capacity){
        vector<int> a;
        for(int j=0;j<W;j+=128){
            int b=c.pivot(e+j,128);
            if(b<0||b==255){capacity=0;return false;}
            for(int p=j;p<j+128;p++){
                int x=c.rank(e[p],b);
                if(x>=3){
                    for(int k=0;k<2;k++)a.push_back(2*(p+k*W)+((min(3,x-3)>>k)&1));
                    if(x>=6)for(int k=0;k<4;k++)a.push_back(2*(p+(2+k)*W)+(((x-6)>>k)&1));
                }
            }
        }
        capacity=a.size()<=480;
        Word<W> sol;
        if(a.size()>488)return false;
        return f.solver.solve(a,sol)==1;
    }
};
static Candidate candidate;
static void direct(const vector<uint8_t>& e){
    int success=0,pack=0;
    for(int i=0;i<n;i+=W){int fit;success+=candidate.solve(e.data()+i,fit);pack+=fit;}
    double fail=1.-W*double(success)/n,packed=1.-W*double(pack)/n;
    Counts a{},b{},raw{};
    for(int t=0;t<NW;t++){
        int w=min(W,widths[t]);
        for(int p=0;p<W;p+=w){
            int fallback=lines(6*p,6*(p+w));
            int sm=lines(8*p,8*(p+w));
            a[t]+=1+lines(10*p,10*(p+w))+fail*fallback;
            b[t]+=1+sm+lines(0,2*(p+w))+packed*fallback;
            raw[t]+=lines(16*p,16*(p+w));
        }
        for(Counts* z:{&a,&b,&raw}) (*z)[t]*=n/W;
    }
    report("raw",16,0,0,0,raw);
    report("cycle",11+fail*6,fail,0,0,a);
    report("packed",11+packed*6,packed,0,0,b);
}
static void pools(const vector<uint8_t>& e,int w){
    array<int,256> h{};for(auto q:e)h[q]++;
    int k=(1<<w)-1,best=0,base=0;
    for(int i=0;i+k<=256;i++){
        int good=accumulate(h.begin()+i,h.begin()+i+k,0);
        if(good>best){best=good;base=i;}
    }
    int ns=0;for(int i=0;i<256;i++)if(h[i]&&(i<base||i>=base+k))ns++;
    int dict=1;while(1<<dict<ns)dict++;
    vector<int> prefix(n+1);for(int i=0;i<n;i++)prefix[i+1]=prefix[i]+(e[i]<base||e[i]>=base+k);
    double miss=double(n-best)/n;
    // A fixed P-byte slot per tile, 0 header for inline, FF for overflow + 24b address.
    // On overflow, use floor((P-4)*8/literal) inline literals and overflow to 64B aligned lines.
    for(int literal:{8,dict})for(int P:{4,8,16,32,64}){
        if(w==3&&P==4)continue;
        if(w==4&&P>=32)continue;
        int slots=(P-1)*8/literal,spilled=(P-4)*8/literal,spill=0,spillLines=0;
        Counts a{},b{};
        for(int i=0;i<n;i+=W){
            int m=prefix[i+W]-prefix[i];
            if(m>slots){spill++;spillLines+=lines(0,literal*(m-spilled));}
        }
        for(int t=0;t<NW;t++){
            int width=widths[t];
            for(int start=0;start<n;start+=width){
                int prevPool=-1;
                for(int i=start/W*W;i<start+width;i+=W){
                    int u=max(start-i,0),v=min(start+width-i,W);
                    int x=prefix[i+u]-prefix[i],y=prefix[i+v]-prefix[i],m=prefix[i+W]-prefix[i];
                    bool esc=x!=y;
                    int pool=(i/W)*P/64;
                    int side=esc&&pool!=prevPool;
                    if(esc)prevPool=pool;
                    if(esc&&m>slots&&y>spilled)
                        side+=lines(literal*max(x-spilled,0),literal*(y-spilled));
                    // Separate sign/mantissa plane and code plane. Fetch prefix on an actual escape.
                    a[t]+=lines(8*u,8*v)+lines(esc?0:w*u,w*v)+side;
                    // Interleaved direct codes. Oracle rank for lower bound, never use as implemented.
                    b[t]+=lines((8+w)*u,(8+w)*v)+side;
                }
            }
        }
        // Hot per-tensor table, one or more 64B lines charged once for all elements.
        int header=literal==8?1:ns+1;
        double cost=8+w+P/64.+double(512*spillLines+512*((header+63)/64))/n;
        report("p"+to_string(w)+(literal==8?"raw":"dict")+to_string(P),cost,double(spill)*W/n,miss,literal,a,b);
    }
}
void heading(){
    cout<<"sample,mode,n,bpw,spill,escape,literal";
    for(string k:{"aligned","oracle"})for(int w:widths)cout<<','<<k<<w;
    cout<<"\n";
}
#ifndef SLAB_TEST
int main(){
    heading();
    while(cin>>key>>n){
        assert(n%4096==0);
        auto src=loadbytes(key,n*2);vector<uint8_t> e(n);
        for(int i=0;i<n;i++)e[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
        direct(e);pools(e,3);pools(e,4);
    }
}

#endif
