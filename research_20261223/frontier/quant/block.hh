#pragma once
#include "awq.hh"
#include <random>
template<int WIDTH>
struct Word {
    static constexpr int NS=(WIDTH+63)/64;
    array<uint64_t,NS> v{};
    void set(int k){v[k>>6]|=1ull<<(k&63);}
    bool has(int k)const{return (v[k>>6]>>(k&63))&1;}
    int pivot()const{for(int i=0;i<NS;i++)if(v[i])return 64*i+__builtin_ctzll(v[i]);return -1;}
    void add(const Word& y){for(int i=0;i<NS;i++)v[i]^=y.v[i];}
    int dot(const Word& y)const{uint64_t p=0;for(int i=0;i<NS;i++)p^=v[i]&y.v[i];return __builtin_parityll(p);}
};
template<int W>
struct Router {
    using U=Word<W>;
    int tails,d,span;
    vector<U> mat;
    Router(int t,int degree,unsigned seed,int sub=0):tails(t),d(degree),span(sub?sub:W),mat(W*t){
        assert(W%span==0);
        mt19937 rng(seed);
        // Independent row permutations for each tap; conflict repair rebalances approximately.
        vector<int> perm(span);
        for(int k=0;k<d;k++)for(int j=0;j<t;j++){
            iota(perm.begin(),perm.end(),0); shuffle(perm.begin(),perm.end(),rng);
            int blockshift=rng()%(W/span);
            for(int i=0;i<W;i++) {
                int val=perm[i%span]+((i/span+blockshift)%(W/span))*span;
                U& x=mat[j*W+i];
                while(x.has(val)) val=(val+1)%span+(val/span)*span;
                x.set(val);
            }
        }
    }
    // -1 over capacity, 0 inconsistent despite capacity, 1 solved
    int solve(const vector<int>& a,U& sol)const{
        if(a.size()>W+8) return -1;
        array<U,W> piv{};
        array<uint8_t,W> rhs{};
        array<bool,W> set{};
        for(int r:a){
            U x=mat[r>>1];int y=r&1;
            while(true){
                int i=x.pivot();
                if(i<0){if(y)return a.size()>W?-1:0;break;}
                if(!set[i]){set[i]=1;piv[i]=x;rhs[i]=y;break;}
                x.add(piv[i]);y^=rhs[i];
            }
        }
        sol=U{};
        for(int i=W-1;i>=0;i--) if (set[i]&&(rhs[i]^piv[i].dot(sol)))sol.set(i);
        for(int r:a)assert(mat[r>>1].dot(sol)==(r&1));
        return 1;
    }
};
struct Codes {
    int tail;
    int count()const{return 6+(1<<tail);}
    int rank(int e,int b)const {
        int x=e-b;
        if(x>=0&&x<3)return x;
        if(x==-1)return 3;
        if(x==3)return 4;
        if(x==-2)return 5;
        if(x>=4&&x<8)return x+2;
        if(x<0)return 7-x;
        return count();
    }
    int decode(int r,int b)const{
        if(r<3)return b+r;
        if(r==3)return b-1;
        if(r==4)return b+3;
        if(r==5)return b-2;
        if(r<10)return b+r-2;
        return b+7-r;
    }
    int active(int r)const{return r<3?0:r<6?2:2+tail;}
    int pivot(const uint8_t* e,int n)const {
        int lo=*min_element(e,e+n),hi=*max_element(e,e+n);
        array<int,256> h{};
        for(int i=0;i<n;i++)h[e[i]]++;
        int best=-1,score=-1;
        auto f=[&](int x){return x>=0&&x<=255?h[x]:0;};
        for(int b=max(0,hi-7);b<=min(255,lo+count()-8);b++) {
            int s=(tail+2)*(f(b)+f(b+1)+f(b+2))+tail*(f(b-1)+f(b-2)+f(b+3));
            if(s>score){score=s;best=b;}
        }
        return best;
    }
};
