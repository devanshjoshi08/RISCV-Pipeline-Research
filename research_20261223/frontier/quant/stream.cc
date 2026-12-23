#include "awq.hh"
#include <random>
using U=__uint128_t;
static int bottom(U x) {assert(x);return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));}
static int parity(U x){return __builtin_parityll(uint64_t(x)^uint64_t(x>>64));}
struct Matrix {
    vector<U> mat; int m;
    Matrix(int fanin,int width,int lanes,int bits,int s):m(width),mat(lanes*bits) {
        // each tap fixed across all tiles, no mask lookup
        assert(m<=128);
        mt19937 rng(s);
        size_t n=mat.size();
        vector<int> perm(n);
        for(int k=0;k<fanin;k++) {
            for(int j=0;j<bits;j++){
                for (int i=0;i<lanes;i++) perm[i]=(i+(k+j*fanin)*lanes)%m;
                shuffle(perm.begin(),perm.begin()+lanes,rng);
                for(int i=0;i<lanes;i++){
                    int val=perm[i];
                    U& x=mat[j*lanes+i];
                    while(x&(U(1)<<val)) val=(val+1)%m;
                    x|=U(1)<<val;
                }
            }
        }
    }
    bool solve(const vector<int>& a,U& sol)const{
        U piv[128]={};
        int rhs[128]={};
        for(int r:a){
            U x=mat[r>>1];int y=r&1;
            while(x){
                int i=bottom(x);
                if(!piv[i]){piv[i]=x;rhs[i]=y;break;}
                x^=piv[i];y^=rhs[i];
            }
            if(!x&&y)return false;
        }
        sol=0;
        for(int i=m-1;i>=0;i--) if (rhs[i]^parity(piv[i]&sol)) sol|=U(1)<<i;
        for(int r:a)assert(parity(mat[r>>1]&sol)==(r&1));
        return true;
    }
};
template<class C> double csize(C& h) {
    priority_queue<long,vector<long>,greater<long>> heap;
    for(long q:h) if(q>0)heap.push(q);
    long c=0;while(heap.size()>1){long a=heap.top();heap.pop();long b=a+heap.top();heap.pop();heap.push(b);c+=b;}
    return c;
}
int main(int argc,char**argv) {
    int d=argc>1?atoi(argv[1]):3;
    int width=argc>2?atoi(argv[2]):128;
    int lanes=argc>3?atoi(argv[3]):128;
    int seed=argc>4?atoi(argv[4]):53761;
    Matrix mat(d,width,lanes,6,seed);
    cout<<"sample,n,d,m,lanes,entropy,huff,zip,wide,tree,fit,solved,raw,tails,overflow,rankfail,outsider,rawslot,maxload\n";
    string key;int n;
    while(cin>>key>>n){
        auto src=loadbytes(key,n*2); assert(n%lanes==0);
        array<long,256> hist{};vector<int> sym;
        for(int i=0;i<n;i++){
            int e=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
            hist[e]++;sym.push_back(e);
        }
        array<int,256> order{},rank{};
        iota(order.begin(),order.end(),0);
        stable_sort(order.begin(),order.end(),[&](int a,int b){return hist[a]>hist[b];});
        for(int i=0;i<256;i++)rank[order[i]]=i;
        double entropy=0;
        for(double q:hist)if(q)entropy+=q*log2(n/q);
        auto best=[&](int k){
            int b=0;for(int i=0;i+k<=256;i++)b=max(b,accumulate(hist.begin()+i,hist.begin()+i+k,0));
            return double(n-b)/n;
        };
        int active=0, fit=0, solved=0, outsider=0, over=0, rf=0, maxload=0;
        vector<int> a; vector<int> sel(lanes);
        for(int b=0;b<n;b+=lanes){
            bool outside=false;a.clear();
            for(int j=0;j<lanes;j++){
                int r=rank[sym[b+j]];
                sel[j]=min(3,r);
                if(r>=3) {
                    int x=min(3,r-3);
                    for(int k=0;k<2;k++)a.push_back((j+k*lanes)*2+(x>>k&1));
                    if(r>=6){
                        outside|=r>=22;
                        for(int k=0;k<4;k++)a.push_back((j+(k+2)*lanes)*2+((r-6)>>k&1));
                    }
                }
            }
            active+=a.size();
            maxload=max(maxload,(int)a.size());
            if(outside){outsider++;continue;}
            if(a.size()<=width)fit++;
            U sol;
            if(!mat.solve(a,sol)) {if(a.size()>width)over++;else rf++; continue;}
            solved++;
            for(int j=0;j<lanes;j++){
                int r=sel[j];
                auto get=[&](int k){return parity(mat.mat[j+k*lanes]&sol);};
                if(r==3){
                    int x=get(0)+2*get(1);
                    if(x==3)x+=get(2)+2*get(3)+4*get(4)+8*get(5);
                    r+=x;
                }
                assert(sym[b+j]==order[r]);
            }
        }
        double blocks=n/lanes;
        cout<<key<<','<<n<<','<<d<<','<<width<<','<<lanes<<','<<8+entropy/n<<','<<8+csize(hist)/n<<','<<11+8*best(7)<<','<<12+8*best(15)<<','<<10+double(active)/n<<','<<fit/blocks<<','<<solved/blocks<<','<<1-solved/blocks<<','<<active<<','<<over<<','<<rf<<','<<outsider<<','<<16-(6-double(width)/lanes)*solved/blocks+1./lanes<<','<<maxload<<"\n";
    }
}
