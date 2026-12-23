#pragma once
#include "block.hh"
// 512 source bits need not be globally random.
// 32-lane phase. Separate H precompute banks shared by several tail masks.
// y[b][lane] = H[bank][permutation(b,lane)] XOR x[tap(b,lane)].
// H costs (d-2) XOR gates for each shared lane. y costs one more.
// Combining rows across phases by shifts keeps all operations fixed-wired.
inline void foldgen(Router<512>&r,int head,int sub,int degree,int banks,mt19937& rng){
    constexpr int W=512;
    int rows=W/sub,ns=(W-head)/rows;
    assert(ns*rows==W-head);
    vector<vector<int>> source(banks*(degree-1)+r.tails,vector<int>(W));
    vector<vector<int>> lookup(r.tails,vector<int>(W));
    int pre=banks*(degree-1);
    for(int k=0;k<pre+r.tails;k++){
        vector<int> perm(sub);for(int i=0;i<sub;i++)perm[i]=i%ns;
        shuffle(perm.begin(),perm.end(),rng);
        int delta=rng()%rows;
        for(int i=0;i<W;i++)source[k][i]=head+((i/sub+delta)%rows)*ns+perm[i%sub];
        if(k>=pre){
            iota(perm.begin(),perm.end(),0);shuffle(perm.begin(),perm.end(),rng);
            for(int i=0;i<W;i++)lookup[k-pre][i]=i/sub*sub+perm[i%sub];
        }
    }
    for(int b=0;b<r.tails;b++)for(int i=0;i<W;i++) {
        auto& z=r.mat[b*W+i]; z=Word<W>{};
        auto use=[&](int p){Word<W> tmp{};tmp.set(p);z.add(tmp);};
        int h=(b%banks)*(degree-1);
        for(int k=h;k<h+degree-1;k++)use(source[k][lookup[b][i]]);
        use(source[pre+b][i]);
    }
}
// Two balanced XOR stages. First phase precomputes 'banks' vectors of two-input parities.
// Each second stage output XORs one lane drawn from two distinct banks.
inline void twostage(Router<512>&r,int head,int sub,int banks,mt19937& rng,bool regular=false){
    constexpr int W=512;
    int rows=W/sub,ns=(W-head)/rows;
    assert(ns*rows==W-head&&banks>=2&&banks<=6&&r.tails==6);
    vector<vector<Word<W>>> pool(banks,vector<Word<W>>(W));
    vector<int> shifts(rows);iota(shifts.begin(),shifts.end(),0);shuffle(shifts.begin(),shifts.end(),rng);
    for(int k=0;k<banks*2;k++){
        vector<int> p(sub);
        for(int i=0;i<sub;i++)p[i]=(i+k*sub)%ns;
        shuffle(p.begin(),p.end(),rng);
        for(int i=0;i<W;i++)pool[k/2][i].set(head+((i/sub+shifts[k%rows])%rows)*ns+p[i%sub]);
    }
    int pairs[][6][2]={
        {{0,1},{0,1},{0,1},{0,1},{0,1},{0,1}},
        {{0,1},{1,2},{0,2},{0,1},{1,2},{0,2}},
        {{0,1},{2,3},{0,2},{1,3},{0,3},{1,2}},
        {{0,1},{2,3},{0,4},{1,2},{3,4},{1,3}},
        {{0,1},{2,3},{4,5},{1,2},{3,4},{0,5}},
    };
    for(int b=0;b<r.tails;b++){
        auto& ab=pairs[banks-2][b];
        vector<int> p(sub),q(sub);
        iota(p.begin(),p.end(),0);iota(q.begin(),q.end(),0);
        if(regular){
            // Circulant edge permutations, long cycles, no intra-lane endpoint conflicts.
            int offsets[][6]={
             {0,1,3,8,12,18},
             {0,1,2,4,8,16},
             {0,0,1,2,4,8},
             {0,0,1,2,4,8},
             {0,0,0,1,2,4}
            };
            int k=offsets[banks-2][b]%sub;
            rotate(q.begin(),q.begin()+k,q.end());
        }else{shuffle(p.begin(),p.end(),rng);shuffle(q.begin(),q.end(),rng);}
        for(int j=0;j<W;j++){
            auto& x=r.mat[b*W+j];
            x=pool[ab[0]][j/sub*sub+p[j%sub]];
            x.add(pool[ab[1]][j/sub*sub+q[j%sub]]);
        }
    }
}
