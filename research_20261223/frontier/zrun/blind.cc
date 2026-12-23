#include "blind.hh"
using namespace blind;
struct Tag {
 Bytes map;
 Tag():map(5121){}
 U get(U i)const{U k=5*i,j=k>>3;return((map[j]+(map[j+1]<<8))>>(k&7))&31;}
 void start(U x){U k=(x>>4)*5,j=k>>3,val=(1+x%16)<<(k&7);map[j]|=val;map[j+1]|=val>>8;}
};
struct Scratch{
 Bytes data;
 Tag tag;
 Encoding bin;
 Summary sum;
 U cost=0,payload=0,used=0,active=0,generated=0;
 Scratch():data(131072,0xe5){}
 void encode(Block b,const Bytes& ref){
  // The reference supplies literal bytes exactly as emitted by the stock
  // entropy decoder. No output length or previous repeat state is used
  // in scheduling any command in this lane.
  Marker prev;
  auto store=[&](U gap){bin.put(data.data()+prev.x,prev,gap);payload+=lenbytes(prev.len);};
  auto literals=[&](U l){if(l)memcpy(data.data()+used,ref.data()+b.start+used,l);used+=l;};
  for(U k=b.first;k<b.last;k++){
   auto [l,m,d,c]=op[k];
   auto v=sum.consume(c,c?0:d);
   literals(l);cost+=1+l/16;
   bool link=prev.len&&prev.x/16==used/16;
   if(prev.len)store(link?used:~0u);
   if(!link){tag.start(used);active++;}
   prev={used,m,v.name()};used+=m;generated++;
  }
  if(prev.len)store(~0u);
  U tail=b.stop-b.start-used;
  literals(tail);cost+=(tail+15)/16;assert(used<=131072);
 }
};
struct Stat{
 U64 total=0,peak=0,peaksum=0,written=0,dot=0,count=0,groups=0,stage=0,output=0,maxlane=0,maxgroup=0,imbalance=0;
 void verify(const Bytes& ref,U width){
  Bytes y(ref.size(),0x7f);
  array<U,3> inherited={1,4,8};
  U position=0;
  for(U i=0;i<blocks.size();i+=width){
   U n=min(U(blocks.size())-i,width);
   vector<Scratch> stripe(n);
   U spent=0,spilled=0;
   for(U m=n;m>0;m--){
    U j=m-1;auto& s=stripe[j];s.encode(blocks[i+j],ref);
    peak=max(peak,U64(s.bin.extra.size()));spilled+=s.bin.extra.size();
    spent=max(spent,s.cost);written+=s.payload;count+=s.generated;groups+=s.active;dot+=s.bin.long_words;
   }
   stage+=spent;peaksum=max(peaksum,U64(spilled));total+=spilled;
   for(U j=0;j<n;j++){
    auto& s=stripe[j];
    U first=position;
    // Copy models mapping each lane's physical memory into a contiguous
    // destination range. No unresolved runs use data from the reference.
    memcpy(y.data()+first,s.data.data(),s.used);
    U recovered=0;
    for(U g=0;g*16<s.used;g++){
     U z=s.tag.get(g);if(!z)continue;
     U x=g*16+z-1;
     U cardinality=0;
     while(x!=~0u){
      assert(x/16==g);
      U next;auto e=s.bin.read(y.data()+first+x,x,next);
      U d=resolve(e.v,inherited);assert(d>0&&d<=x+first&&x+e.len<=s.used);
      for(U h=0;h<e.len;h++)y[first+x+h]=y[first+x+h-d];
      recovered++;x=next;cardinality++;
     }
     maxgroup=max(maxgroup,U64(cardinality));
    }
    assert(recovered==s.generated);
    inherited=s.sum.bind(inherited);
    position+=s.used;assert(!memcmp(y.data()+first,ref.data()+first,s.used));
   }
  }
  assert(y==ref&&position==ref.size()&&count==op.size());
 }
};
int main(int argc,char**argv){
 if(argc==1){
  U64 trials=0;
  for(U v:{0u,win-1,win,win+sym-1,win+sym,win+sym+slots-1,cutoff5-1,cutoff5,UINT32_MAX-1}){
   Encoding e;
   for(U m=3;m<=131072;m++)for(U g=0;g<=13;g++){
    if(g!=13&&m+g>15)continue;
    unsigned char p[16]={};U n=g==13?~0u:m+g,a;
    e.put(p,{0,m,v},n);
    auto r=e.read(p,0,a);
    assert(r.len==m&&r.v==v&&a==n);
    for(U i=lenbytes(m);i<16;i++)assert(p[i]==0);
    trials++;
   }
  }
  cout<<"tests\n"<<trials<<'\n';return 0;
 }
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);Stat s;s.verify(x,8);
 cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<s.groups<<","<<s.maxgroup<<","<<s.written<<","<<s.total<<","<<s.peak<<","<<s.peaksum<<","<<s.dot<<","<<s.stage<<"\n";
}
