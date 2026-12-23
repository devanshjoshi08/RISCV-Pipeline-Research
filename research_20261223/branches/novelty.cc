// B30. Correct-path program-order load locality observers. No claim of EA readiness.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint64_t;using I=uint32_t;
struct Vis{U pc,target,btb;I m,f,x,s;uint8_t y,q,forced,pre,action,warm,h,raw;};
struct Raw{U pc;uint8_t b,t,d[2],s[4];U w[2],r[4];};
static_assert(sizeof(Vis)==48&&sizeof(Raw)==64);
struct Cache{
 vector<array<U,8>> rows;
 Cache(int kb):rows(kb*2){}
 bool get(U line){
   auto&r=rows[line%rows.size()];int a=0;while(a<8&&r[a]!=line+1)++a;
   for(int i=min(7,a);i;i--)r[i]=r[i-1];r[0]=line+1;return a<8;
 }
};
struct L{
 U pc=0,ea=0;I m=0,d=0;bool own=false,global=false,line=false,l1=false,l2=false;int gap=0;
};
struct C{int n=0,bad=0;void add(bool e){++n;bad+=e;if(n>=128){n/=2;bad=(bad+1)/2;}}bool vote()const{return 3*bad>=2*n&&2*bad-n>=6;}};
constexpr int M=13;
struct Query {U pc,ea;I x;bool q,e;int gap;bool direct;array<I,M> code{};};
struct Stats{
 int n=0,err=0,right=0,wrong=0,rc=0,wc=0;
 void add(const Query&q,bool vote){
   n++;err+=q.e;
   if(vote){right+=q.e;wrong+=!q.e;rc+=q.e*min(24,max(0,q.gap-2));wc+=(!q.e)*(12+min(24,q.gap));}
 }
};
struct Row{array<array<C,16>,M> cnt;array<Stats,M> local;unordered_map<U,bool> ea;};
struct Replay{
 I k,j=0;
 vector<Query> q;
 array<array<Stats,M>,2> total;
 unordered_map<U,array<Row,2>> rows;
 Replay(I t):k(t){}
 void run(I old,const Vis&v,const L*l){
    I now=k==0?v.f:max(old,v.f)+k;
    while(j<q.size()&&q[j].x+2<=now){
       auto&y=q[j++];auto&r=rows[y.pc][y.q];
       for(int i=0;i<M;++i)r.cnt[i][y.code[i]].add(y.e);
       rows[y.pc][0].ea[y.ea]=y.q^y.e;
    }
    if(v.x<=now||!l||!v.btb||v.forced)return;
    Query e{v.pc,l->ea,v.x,bool(v.q),v.y!=v.q,int(v.x-now),l->d==0};
    auto&x=rows[e.pc][e.q];auto&objects=rows[e.pc][0].ea;
    auto a=objects.find(e.ea);I prev=a==objects.end()?2:a->second;
    e.code={0,l->global,l->line,l->own,l->l1,l->l2,I(l->gap>8),I(l->gap),I((l->ea>>3)&7),prev,prev,I(2*l->own+l->l1),I(2*l->own+l->l2)};
    q.push_back(e);if(v.m<2000000)return;
    for(int i=0;i<M;i++){
       bool vote=x.cnt[i][e.code[i]].vote();
       if(i==9&&prev==2)vote=false;
       x.local[i].add(e,vote);total[0][i].add(e,vote);
       if(e.direct)total[1][i].add(e,vote);
    }
 }
 void emit(const char*label){
    for(int d=0;d<2;++d)for(int i=0;i<M;++i){
       auto&z=total[d][i];
       cout<<label<<','<<k<<','<<d<<','<<i<<','<<z.n<<','<<z.err<<','<<z.right<<','<<z.wrong<<','<<z.right-z.wrong<<','<<z.rc<<','<<z.wc<<'\n';
    }
    for(auto&[pc,pair]:rows)for(int b=0;b<2;b++)for(int i=0;i<M;++i){
        auto&z=pair[b].local[i];
        if(z.right+z.wrong>=32)
          cerr<<label<<','<<k<<','<<hex<<pc<<dec<<','<<b<<','<<i<<','<<z.n<<','<<z.err<<','<<z.right<<','<<z.wrong<<','<<z.right-z.wrong<<','<<z.rc<<','<<z.wc<<'\n';
    }
 }
};
int main(int argc,char**argv){
   assert(argc==4);ifstream f(argv[1],ios::binary),c(argv[2],ios::binary);assert(f&&c);
   unordered_map<U,unordered_set<U>> loads;
   unordered_set<U> seen;
   unordered_map<U,I> lines;
   Cache first(32),second(512);
   L reg[256]{};
   I older=0;
   vector<Replay> tapes;for(I k:{0,8,32})tapes.emplace_back(k);
   Vis v{};Raw a{};
   assert(c.read((char*)&v,sizeof(v)));
   for(I m=0;m<3500000;++m){
      assert(f.read((char*)&a,sizeof(a)));
      L z{};
      for(int s:a.s)if(s&&s!=26&&reg[s].ea&&reg[s].m>=z.m){z=reg[s];z.d++;}
      if(m==v.m){
         assert(a.pc==v.pc&&v.y==a.t);
         if(v.x){
            assert(v.x>=v.f);
            bool have=z.ea&&z.m+64>=m&&z.d>0;
            if(have)z.d--;
            for(auto&t:tapes)t.run(older,v,have?&z:nullptr);
            older=max(older,v.x);
         }
         assert(c.read((char*)&v,sizeof(v)));
      }
      for(U ea:a.r)if(ea){
         U line=ea/64;auto&lm=lines[line];int g=lm?min(14,31-__builtin_clz(1+m-lm)):15;
         L w{a.pc,ea,m,0,!loads[a.pc].insert(ea).second,!seen.insert(ea).second,bool(lm),first.get(line),second.get(line),g};
         lm=m+1;
         if(ea==a.r[0])z=w;
      }
      for(U ea:a.w)if(ea){
         U line=ea/64;seen.insert(ea);lines[line]=m+1;first.get(line);second.get(line);
      }
      for(int d:a.d)if(d&&d!=26)reg[d]=z;
   }
   for(auto&t:tapes)t.emit(argv[3]);
}
