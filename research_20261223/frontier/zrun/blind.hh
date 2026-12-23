#pragma once
#include "source.hh"
namespace blind {
constexpr U win=1u<<20,dec=43691,sym=3*dec,slots=4096,V=win+sym+slots;
constexpr U T=14*V;
static_assert(T+3*65536<=(1u<<24));
constexpr U cutoff5=(1u<<28)-slots,escape=(1u<<28)-slots;
struct Expr{
 U concrete=0,slot=0,k=0;
 U eval(const array<U,3>& a)const{
  if(concrete)return concrete;
  assert(slot<3&&a[slot]>k);return a[slot]-k;
 }
 U name()const{
  if(concrete){assert(concrete<=UINT32_MAX-sym);return concrete<=win?concrete-1:concrete-1+sym;}
  assert(slot<3&&k<dec);
  return win+slot*dec+k;
 }
};
struct Summary {
 array<Expr,3> reg={Expr{0,0},Expr{0,1},Expr{0,2}};
 Expr consume(U c,U d){
  Expr r=c?reg[c==4?0:c-1]:Expr{d};
  if(c==4){
   if(r.concrete){assert(r.concrete>1);r.concrete--;}
   else{r.k++;assert(r.k<dec);}
  }
  if(c!=1)reg={r,reg[0],reg[c==2?2:1]};
  return r;
 }
 array<U,3> bind(const array<U,3>& a)const{return{reg[0].eval(a),reg[1].eval(a),reg[2].eval(a)};}
};
struct Marker{U x=0,len=0,v=0;};
U lenbytes(U m){return m<=6?m:m<=20?6:9;}
struct Encoding{
 vector<U> extra;
 U long_words=0;
 void put(unsigned char* p,Marker b,U next){
  U g=next==~0u?13:next-b.x-b.len;
  U x=b.v,m=b.len;assert(m>=3&&m<=131072&&g<=13&&(g<13||next==~0u));
  if((m<=4&&x>=win+sym)||(m==5&&x>=cutoff5)){
   assert(extra.size()<slots);extra.push_back(x);
   x=(m==5?escape:win+sym)+U(extra.size())-1;
  }
  U code=14*x+g;
  if(m==3){
   assert(x<V&&code<T);
   p[0]=code;p[1]=code>>8;p[2]=code>>16;
  }else{
   U64 full=m==4?code:m==5?(U64(g)<<28)|x:(U64(min(m-6,15u)*14+g)<<32)|x;
   U low=T+(min(m,6u)-4)*65536+(full&65535);
   p[0]=low;p[1]=low>>8;p[2]=low>>16;
   for(U j=3;j<min(m,6u);j++)p[j]=full>>(8*j-8);
   if(m>=21){m-=21;p[6]=m;p[7]=m>>8;p[8]=m>>16;long_words++;}
  }
 }
 Marker read(const unsigned char* p,U x,U& next)const{
  U low=U(p[0])+(U(p[1])<<8)+(U(p[2])<<16);
  U m=3,z,g;
  if(low<T){z=low/14;g=low%14;}
  else{
   low-=T;m=4+(low>>16);assert(m<=6);
   U64 full=low&65535;
   for(U j=3;j<m;j++)full|=U64(p[j])<<(8*j-8);
   if(m==4){z=U(full)/14;g=U(full)%14;}
   else if(m==5){z=U(full)&((1u<<28)-1);g=U(full)>>28;}
   else{z=U(full);g=U(full>>32)%14;m+=U(full>>32)/14;if(m==21)m+=U(p[6])+(U(p[7])<<8)+(U(p[8])<<16);}
  }
  if((m<=4&&z>=win+sym)||(m==5&&z>=cutoff5))z=extra.at(z-(m==5?escape:win+sym));
  next=g==13?~0u:x+m+g;
  return{x,m,z};
 }
};
U resolve(U z,const array<U,3>& in){
 if(z<win)return z+1;
 if(z>=win+sym)return z+1-sym;
 U k=(z-win)%dec,t=(z-win)/dec;assert(t<3&&in[t]>k);return in[t]-k;
}
}
