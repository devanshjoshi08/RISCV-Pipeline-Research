// Verify exact two-block distance reconstruction on the active tensor corpus.
#include "common.hh"
struct Group{int count,bits;array<int,4> axis,radix;};
using Half=array<unsigned char,dim/2>;
struct Split{Half prefix,tail;};
static_assert(sizeof(Split)==dim);
struct Codec{
 array<int,dim> minimum,maximum,width,card;
 vector<Group> groups;
 vector<int> order;
 int bits=0;unsigned minNorm=~0U,maxNorm=0;
 #ifdef FASHION
 static constexpr bool cross=true;
 #else
 static constexpr bool cross=false;
 #endif
 explicit Codec(const vector<Row>& data){
   minimum.fill(255);maximum.fill(0);
   for(auto& row:data){
     unsigned norm=0;
     for(int j=0;j<dim;j++){
        int x=row[j];minimum[j]=min(minimum[j],x);maximum[j]=max(maximum[j],x);norm+=x*x;
     }
     minNorm=min(minNorm,norm);maxNorm=max(maxNorm,norm);
   }
   int need=0;
   for(U lim=cross?U(dim)*225:maxNorm-minNorm;lim;lim>>=1)need++;
   for(int j=0;j<dim;j++){
      if(cross){width[j]=16;minimum[j]=0;card[j]=maximum[j]/16+1;}
      else {width[j]=(maximum[j]-minimum[j])/16+1;card[j]=width[j];}
      order.push_back(j);
   }
   stable_sort(order.begin(),order.end(),[&](int i,int j){return card[i]<card[j];});
   int pos=0;
   while(bits<need&&pos<dim){
      bool placed=false;
      for(int n:{2,4}){
        if(pos+n>dim)continue;
        Group g{n,0,{},{}};unsigned product=1;
        for(int j=0;j<n;j++){
           g.axis[j]=order[pos+j];g.radix[j]=card[g.axis[j]];product*=g.radix[j];
        }
        int used=0;for(auto x=product-1;x;x>>=1)used++;
        int spare=n*4-used;
        if(spare>0){
           g.bits=min(need-bits,spare);
           bits+=g.bits;groups.push_back(g);pos+=n;placed=true;break;
        }
      }
      if(!placed)break;
   }
   cerr<<"dim "<<dim<<" n "<<data.size()<<" minNorm "<<minNorm<<" maxNorm "<<maxNorm<<" need "<<need<<" got "<<bits<<" grouped "<<pos<<" symbols in "<<groups.size()<<" groups\n";
   ensure(bits==need,"insufficient packing capacity");
 }
 Split encode(const Row& x)const{
    Split s{};array<int,dim> hi{},lo{};unsigned side=0;
    for(int j=0;j<dim;j++){
       int y=x[j],v=y-minimum[j];hi[j]=v/width[j];lo[j]=v%width[j];side+=cross?hi[j]*lo[j]:y*y;
       ensure(hi[j]>=0&&hi[j]<16&&lo[j]>=0&&lo[j]<16,"range");
    }
    if(!cross)side-=minNorm;
    for(int j=0;j<dim;j++)(cross?s.tail:s.prefix)[j/2]|=(cross?lo[j]:hi[j])<<((j%2)*4);
    auto& buf=cross?s.prefix:s.tail;auto& sym=cross?hi:lo;int pos=0;
    for(auto& g:groups){
       unsigned v=0;
       for(int j=g.count-1;j>=0;j--)v=v*g.radix[j]+sym[g.axis[j]];
       v|=(side&((1u<<g.bits)-1))<<(4*g.count-g.bits);side>>=g.bits;
       for(int j=0;j<g.count/2;j++){buf[pos/2]=v&255;v>>=8;pos+=2;}
    }
    ensure(!side,"metadata overflow");
    for(;pos<dim;pos++)buf[pos/2]|=sym[order[pos]]<<((pos%2)*4);
    return s;
 }
 template<bool special> unsigned decode(const array<unsigned char,dim/2>& buf,array<int,dim>& sym)const{
    unsigned side=0;int used=0,pos=0;
    if constexpr(special){
       for(auto& g:groups){
          unsigned v=0;
          for(int j=0;j<g.count/2;j++){v|=unsigned(buf[pos/2])<<(8*j);pos+=2;}
          int n=g.count*4-g.bits;
          side|=(v>>n)<<used;used+=g.bits;v&=(1u<<n)-1;
          for(int j=0;j<g.count;j++){sym[g.axis[j]]=v%g.radix[j];v/=g.radix[j];}
          ensure(!v,"decode out of range");
       }
    }
    for(;pos<dim;pos++)sym[special?order[pos]:pos]=(buf[pos/2]>>((pos%2)*4))&15;
    return side;
 }
 struct Partial{int low,offset;};
 Partial coarse(const Row& q,const Half& bytes)const{
    array<int,dim> h{};int side=decode<cross>(bytes,h);
    int low=0,offset=cross?32*side:0;
    for(int j=0;j<dim;j++){
       int x=int(q[j]),a=minimum[j]+h[j]*width[j];
       int top=cross?a+width[j]-1:min(a+width[j]-1,maximum[j]);
       int delta=max({0,a-x,x-top});
       low+=delta*delta;offset+=cross?(x-a)*(x-a):x*x-2*x*a;
    }
    return {low,offset};
 }
 int refine(const Row& q,const Half& bytes,int offset)const{
    array<int,dim> r{};int side=decode<!cross>(bytes,r);
    int d=offset+(cross?0:(int(minNorm)+side));
    for(int j=0;j<dim;j++)d+=(cross?r[j]*r[j]:0)-2*int(q[j])*r[j];
    return d;
 }
};
#ifndef EMBEDDED
int main(int argc,char**argv){
 ensure(argc==3,"n q");auto data=source("base",atoi(argv[1])),query=source("query",atoi(argv[2]));
 Codec model(data);U tests=0,digest=0;
 for(size_t i=0;i<data.size();i++){
    auto& x=data[i];auto bytes=model.encode(x);
    for(unsigned j=0;j<5;j++){
       auto& q=j==4?x:query[(i*317+j)%query.size()];
       int reference=0;
       for(int k=0;k<dim;k++){int d=int(q[k])-int(x[k]);reference+=d*d;}
       auto partial=model.coarse(q,bytes.prefix);
       int exact=model.refine(q,bytes.tail,partial.offset);
       ensure(exact==reference&&partial.low<=exact,"distance mismatch");
       digest=digest*137+unsigned(partial.low)*127+unsigned(exact);tests++;
    }
 }
 cout<<"verified "<<tests<<" digest "<<digest<<"\n";
}
#endif
