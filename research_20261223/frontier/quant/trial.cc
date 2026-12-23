#include "awq.hh"
#include <random>
using U=__uint128_t;
constexpr int MM[] = {80,88,96,104,112,120};
struct Matrix {
    U mat[256]={}; int m;
    Matrix(int fanin, int width, int s):m(width) {
        // low part of independent, shuffled near-regular layers
        mt19937 rng(s);
        vector<int> perm(256);
        for (int k=0;k<fanin;k++) {
            for (int i=0;i<256;i++) perm[i]=(i+k*(256-m))%m;
            shuffle(perm.begin(),perm.end(),rng);
            for(int i=0;i<256;i++){
                int val=perm[i];
                while(mat[i]&(U(1)<<val)) val=(val+1)%m;
                mat[i]|=U(1)<<val;
            }
        }
    }
    bool solve(const vector<int>& a)const{
        U piv[128]={};
        for(int r:a){
            U x=mat[r&255] | (U(r>>8)<<127);
            while(true){
                int i=__builtin_ctzll(uint64_t(x)|1ull<<63);
                if (i==63&&!uint64_t(x)){
                    if(!x)break;
                    i=64+__builtin_ctzll(uint64_t(x>>64));
                }
                if (i==127)return false;
                if(!piv[i]){piv[i]=x;break;}
                x^=piv[i];
            }
        }
        return true;
    }
};
vector<int> tails(const Row& r) {
    vector<int> a;
    for(int i=0;i<128;i++){
        int x=(r.w[i]-r.z+8)&15;
        bool middle=x>=6&&x<10;
        bool outer=x<4||x>=12;
        if(!middle)a.push_back(i+256*(x&1));
        if(outer)a.push_back(128+i+256*((x>>1)&1));
    }
    return a;
}
int main(int argc,char**argv) {
    int d=argc>1?atoi(argv[1]):3;
    cout<<"sample,n,fan,ideal";
    for(int m:MM)cout<<",fit"<<m<<",sol"<<m;
    cout<<"\n";
    vector<Matrix> mats; for(int m:MM)mats.emplace_back(d,m,53761);
    string key;int ng,nout;
    while(cin>>key>>ng>>nout){
        auto rows=loadrows(key,ng,nout); int n=rows.size();
        array<int,6> fit{},sol{};
        int cost=0;
        for(auto& r:rows){
            auto a=tails(r);cost+=a.size();
            for(int i=0;i<6;i++){
                fit[i]+=a.size()<=MM[i];
                if(a.size()<=MM[i]+8) sol[i]+=mats[i].solve(a);
            }
        }
        cout<<key<<','<<n<<','<<d<<','<<3.+cost/(128.*n);
        for(int i=0;i<6;i++)cout<<','<<double(fit[i])/n<<','<<double(sol[i])/n;
        cout<<"\n";
    }
}
