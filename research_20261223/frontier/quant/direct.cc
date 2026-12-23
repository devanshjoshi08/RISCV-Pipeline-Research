#include "folded.hh"
#include "block.hh"
// Direct aligned formats. 512 coefficients per tile and 256 or 128 shared scalar pivots.
// 11-line primary contains 8b literal sign/mantissa, 2b center, 1b shared linear tail per coefficient.
// Pivot bytes included in tail. First pivot 255 reserves sidecar mode.
// On failure, keep first 10 bits/weight in slot, read 6 more lines for raw 6 exponent bits;
// 32-bit side index follows marker. All alignments are 64-byte.
using Bits=Word<512>;
static constexpr int W=512;
struct Fold {
    Router<W> solver;
    int head;
    bool forced;
    Fold(int t,int d,int group,unsigned seed,int sub,int mode): solver(t+2,d,seed,sub),head(W/group*8),forced(mode==1) {
        assert(sub>0&&W%sub==0);
        mt19937 rng(seed);
        if(mode==1){
            for(int h=0;h<head;h++){Bits b{};b.set(h);solver.mat.push_back(b);}
            return;
        } // tie physical header bits to pivot values
        if(mode>=22){twostage(solver,head,sub,mode-20,rng,true);return;}
        if(mode>=12){twostage(solver,head,sub,mode-10,rng);return;}
        if(mode>=4){foldgen(solver,head,sub,d,mode-3,rng);return;}
        if(mode==2||mode==3){ // fixed 3/4 contiguous XOR stream, all 512 lane heads
            int width=W-head;
            for(int j=0;j<W;j++){
                vector<int> positions;
                for(int k=0;k<d;k++){
                    int p;
                    do p=rng()%(mode==2?width-(t+2)+1:width);while(find(positions.begin(),positions.end(),p)!=positions.end());
                    positions.push_back(p);
                }
                for(int b=0;b<t+2;b++){
                    auto& x=solver.mat[b*W+j];x=Bits{};
                    for(int p:positions)x.set(head+(p+b)%width);
                }
            }
            return;
        }
        // fixed shifted subgroups, no pivot bits used by linear decoder
        assert((W-head)%(W/sub)==0);
        int n=(W-head)/(W/sub);
        for(int b=0;b<t+2;b++){
            for(int j=0;j<W;j++)solver.mat[b*W+j]=Bits{};
            for(int k=0;k<d;k++){
                vector<int> p(sub);
                for(int j=0;j<sub;j++)p[j]=j%n;
                shuffle(p.begin(),p.end(),rng);
                int shift=rng()%(W/sub);
                for(int j=0;j<W;j++){
                    auto& x=solver.mat[b*W+j];
                    int base=head+((j/sub+shift)%(W/sub))*n,lane=p[j%sub];
                    while(x.has(base+lane))lane=(lane+1)%n;
                    x.set(base+lane);
                }
            }
        }
    }
};
static constexpr int R=255;
int main(int argc,char**argv){
    int t=argc>1?atoi(argv[1]):4;
    int d=argc>2?atoi(argv[2]):3;
    int group=argc>3?atoi(argv[3]):128;
    int sub=argc>4?atoi(argv[4]):32;
    int mode=argc>5?atoi(argv[5]):0;
    unsigned seed=argc>6?atoi(argv[6]):53761;
    Fold f(t,d,group,seed,sub,mode);
    Codes c{t};
    cout<<"sample,n,t,d,group,sub,mode,seed,outsider,cap,linear,solve,packed,zip11,zip12,top15,localzip,zipdesired,direct,packeddirect,zipdirect,zip12direct,top15direct\n";
    string key;int n;
    while(cin>>key>>n){
        auto src=loadbytes(key,n*2);
        vector<uint8_t> es(n);
        for(int i=0;i<n;i++)es[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
        assert(n%W==0);
        int range=0,over=0,rf=0,ok=0,pack=0,z11=0,z12=0,z15=0,zm=0,zmm=0;
        for(int i=0;i<n;i+=W){
            vector<int> a;
            array<uint8_t,W> sel{};
            array<uint8_t,W> bases{};
            Bits hdr{};
            bool valid=true;
            int miss=0,miss15=0;
            for(int j=0;j<W;j+=group){
                auto* p=es.data()+i+j;
                int base=c.pivot(p,group);
                if(base<0||base==R)valid=false;
                bases[j/group]=base;
                for(int t=0;t<8;t++)if((base>>t)&1)hdr.set(j/group*8+t);
                array<int,257> h{};
                for(int k=0;k<group;k++)h[p[k]+1]++;
                partial_sum(h.begin(),h.end(),h.begin());
                auto best=[&](int w){int z=0;for(int o=w;o<=256;o++)z=max(z,h[o]-h[o-w]);return group-z;};
                miss+=best(7);miss15+=best(15);
            }
            zm+=miss; zmm=max(zmm,miss);
            // Bitmap payload plus one 8-bit pivot per group. 11.5 lines unavailable.
            z11+=8*miss+f.head<=0;
            z12+=8*miss+f.head<=W;
            z15+=miss15==0;
            if(!valid){range++;continue;}
            if(f.forced)for(int p=0;p<f.head;p++)a.push_back((p+f.solver.mat.size()-f.head)*2+hdr.has(p));
            for(int j=0;j<W;j++){
                int x=c.rank(es[i+j],bases[j/group]);sel[j]=min(3,x);
                if(x>=3) {
                    int ext=min(3,x-3);
                    for(int t=0;t<2;t++)a.push_back((j+t*W)*2+(ext>>t&1));
                    if(x>=6)for(int b=0;b<t;b++)a.push_back((j+(2+b)*W)*2+((x-6)>>b&1));
                }
            }
            int size=a.size()+(f.forced?0:f.head);
            pack+=size<=W;
            if(size>W+8){over++;continue;}
            Bits sol;
            int status=f.solver.solve(a,sol);
            if(!status||status<0){if(size>W)over++;else rf++;continue;}
            if(!f.forced)for(int p=0;p<f.head;p++)if(hdr.has(p))sol.set(p);
            ok++;
            for(int j=0;j<W;j++){
                int e=0;
                for(int k=0;k<8;k++)e+=int(sol.has(j/group*8+k))<<k;
                assert(e==bases[j/group]);
                int x=sel[j];
                auto bit=[&](int k){return f.solver.mat[k*W+j].dot(sol);};
                if(x==3) {
                    int ext=bit(0)+2*bit(1);
                    if(ext==3)for(int q=0;q<t;q++)ext+=bit(q+2)<<q;
                    x+=ext;
                }
                int y=c.decode(x,e);
                int bits=src[2*(i+j)]+256*src[2*(i+j)+1];
                int out=(bits&0x807f)|(y<<7);
                assert(bits==out);
            }
        }
        double tiles=n/W;
        assert(ok+range+over+rf==tiles);
        cout<<key<<','<<n<<','<<t<<','<<d<<','<<group<<','<<sub<<','<<mode<<','<<seed<<','<<range<<','<<over<<','<<rf<<','<<ok/tiles<<','<<pack/tiles<<','<<z11/tiles<<','<<z12/tiles<<','<<z15/tiles<<','<<11+8.*zm/n+8./group<<','<<11+8.*zmm/W+8./group<<','<<11+6*(1-ok/tiles)<<','<<11+6*(1-pack/tiles)<<','<<11+6*(1-z11/tiles)<<','<<12+5*(1-z12/tiles)<<','<<12+5*(1-z15/tiles)<<"\n";
    }
    return 0;
}
