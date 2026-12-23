#pragma once
// Perfect choice among payload candidates once parent operands and witnesses are available.
// Same speculative assistance assumptions and fixed labels as cause.cpp.
#include "cause.hh"
struct Item {
   int pc=0,delta=0,loc=0,stride=0,prev=0,same=0,recent=0,known=0,scale=0,linear=0,linear2=0,reverse=0;
};
struct Witnesses {
  Replay& raw;vector<Item> candidates;
  Witnesses(Replay&r,string file,bool affine=false):raw(r),candidates(r.n+1){
     struct Track{int pos[4]{};void add(int i){for(int k=3;k>0;k--)pos[k]=pos[k-1];pos[0]=i;}};
     unordered_map<U,Track> pcs;
     unordered_map<U,int> all,ea;
     vector<U> value(raw.n+1);
     auto seen=[&](int i,U v){
         auto& x=raw.m[i]; auto&r=raw.g.recs[i];auto& z=candidates[i];
         auto& h=pcs[r.pc];auto& l=ea[x.address];auto& a=all[v];
         z.known=1;
         if(l&&raw.m[l].read==x.read&&value[l]==v)z.loc=l;
         if(a)z.same=a;
         for(int k=0;k<4;k++)if(int p=h.pos[k]){
            if(value[p]==v&&!z.pc)z.pc=p;
            if(value[p]-raw.m[p].address==v-x.address&&!z.delta)z.delta=p;
            if(affine){
               U a=x.address,b=raw.m[p].address,w=value[p],dv=v-w;
               if(a-b==-dv&&!z.reverse)z.reverse=p;
               for(int j=1;j<=6&&!z.scale;j++){
                  U up=(a-b)<<j,down=(a>>j)-(b>>j);
                  if(dv==up||dv==-up||dv==down||dv==-down)z.scale=p;
               }
               for(int j=k+1;j<4&&!z.linear;j++)if(int q=h.pos[j]){
                  using S=__int128;
                  S step=S(b)-S(raw.m[q].address),lhs=S(a)-S(b),rhs=S(w)-S(value[q]);
                  auto magnitude=[](S x){return (unsigned __int128)(x<0?-x:x);};
                  S change=S(v)-S(w);
                  bool zero=!lhs||!rhs;
                  bool match=zero?!change:((lhs<0)^(rhs<0))==((step<0)^(change<0))&&
                      magnitude(lhs)*magnitude(rhs)==magnitude(step)*magnitude(change);
                  if(step&&match){z.linear=p;z.linear2=q;}
               }
            }
         }
         int p=h.pos[0],q=h.pos[1];
         if(q&&2*value[p]-value[q]==v){z.stride=p;z.prev=q;}
         z.recent=z.same&&i-z.same<=384?z.same:0;
         value[i]=v;h.add(i);l=i;a=i;
     };
     if(file.ends_with(".gz")){
        Source f(file.c_str());Rec r;
        for(int i=1;i<=raw.n;i++){
            if(!f.read(r))throw runtime_error("short CBP");
            if(r.scalarload()&&r.ea)seen(i,r.v[0].lo);
        }
     }else{
        v2::Stream f(file.c_str());
        for(int i=1;i<=raw.n;i++){
            auto&r=f.next();if(r.address(0)&&r.size(0)<=8&&(r.bytes[10]||r.bytes[11])&&!r.address(4)&&!r.bytes[8])seen(i,r.data(0));
        }
     }
  }
  int operator()(int i,vector<int>&t,int mode) const {
     constexpr int never=1<<29;
     if(!mode)return 0;
     auto& z=candidates[i];if(!z.known)return never;
     if(mode==1)return 0;
     int v=never;
     if(mode&2){
         if(z.pc)v=min(v,t[z.pc]);
         if(z.stride)v=min(v,max(t[z.stride],t[z.prev]));
     }
     if((mode&4)&&z.loc)v=min(v,t[z.loc]);
     if((mode&8)&&z.delta)v=min(v,t[z.delta]);
     if((mode&16)&&z.recent)v=min(v,t[z.recent]);
     if((mode&32)&&z.same)v=min(v,t[z.same]);
     if((mode&64)&&z.reverse)v=min(v,t[z.reverse]);
     if((mode&128)&&z.scale)v=min(v,t[z.scale]);
     if((mode&256)&&z.linear)v=min(v,max(t[z.linear],t[z.linear2]));
     return v;
  }
};
