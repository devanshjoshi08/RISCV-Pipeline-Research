#include "format.hh"
using namespace packed;
#ifdef PACKET_SIM
#include "packets.hh"
#endif
struct Directory{
 Bytes a;
 Directory(U length):a((((length+15)/16)*5+7)/8+1){}
 U get(U i)const{U j=5*i,k=j>>3;return ((a[k]+(a[k+1]<<8))>>(j&7))&31;}
 void set(U i,U t){
  U j=5*i,k=j>>3,b=j&7;U v=(a[k]+(a[k+1]<<8));
  v=(v&~(31u<<b))|(t<<b);
  a[k]=v;a[k+1]=v>>8;
 }
 bool intersects(U x,U end)const{
  for(U i=x/16;i<(end+15)/16;i++)if(get(i))return true;
  return false;
 }
};
void materialize(Bytes& y,U x,U d,U m){
 assert(d>0&&d<=x&&x+m<=y.size());
 if(d>=m)memcpy(y.data()+x,y.data()+x-d,m);
 else for(U j=0;j<m;j++)y[x+j]=y[x+j-d];
}
struct Lane{
 Block b;
 Directory map;
 Rotate regs;
 U first=0,repair=0,n=0,dirty=0;
 Lane(Block x):b(x),map(b.stop-b.start){}
};
struct Measure {
 U64 tags=0,written=0,matches=0,delayed_bytes=0,symbol=0,past=0,smallpast=0,mixed=0,base=0,stage=0,fix=0,onefix=0,full=0,active=0;
 U max_length=0,maxpending=0;
 void replay(const Bytes& raw,U lanes,U mode){
  Bytes out(raw.size(),0xda);
  Reg regs={1,4,8};
  for(U a=0;a<blocks.size();a+=lanes){
   vector<Lane> ws;U head=blocks[a].start;
   for(U j=a;j<min(a+lanes,U(blocks.size()));j++){
    auto b=blocks[j];
    mixed+=j+1<blocks.size()&&b.stop-b.start!=131072;
    max_length=max(max_length,b.stop-b.start);
    ws.emplace_back(b);auto& w=ws.back();
    auto& s=w.regs;auto& d=w.map;
    tags+=d.a.size();
    Bytes exact(mode==2?b.stop-b.start:0);
    if(j==a)for(U k=0;k<3;k++)s.v[k].offset=regs[k];
    U pos=b.start;
    Entry prev;
    auto group=[&](U z){return (z-b.start)/16;};
    auto literals=[&](U n){if(n)memcpy(out.data()+pos,raw.data()+pos,n);pos+=n;};
    for(U k=b.first;k<b.last;k++){
     auto [l,m,explicit_d,c]=op[k];
     literals(l);
     U z=s.consume(c,c==0?explicit_d:0);
     bool unknown=s.v[0].offset==0;
     bool wait=unknown;
     U distance=s.v[0].offset;
     if(!unknown){
      assert(z==distance-1&&distance<=pos);
      U src=pos-distance,end=src+min(m,distance);
      past+=distance>span;smallpast+=distance>span&&m<=4;
      if(!mode)wait=distance<=span&&j!=a;
      if(mode&&src<b.start&&end>head&&j!=a)wait=true;
      if(!wait&&mode&&end>b.start){
       U from=max(b.start,src)-b.start,to=end-b.start;
       wait=mode==1?d.intersects(from,to):any_of(exact.begin()+from,exact.begin()+to,[](auto v){return v;});
      }
     }
     U ticks=1+l/16+(m-1)/16;
     base+=ticks;
     if(wait){
      assert(z<codes);symbol+=unknown;matches++;delayed_bytes+=m;
      U g=group(pos);
      bool link=prev.m&&group(prev.x)==g;
      if(prev.m)encode(out.data()+prev.x,prev,link?pos:~0u);
      if(!link)d.set(g,(pos-b.start)%16+1);
      for(U t=g+1;t<=group(pos+m-1);t++)d.set(t,1);
      if(mode==2)fill_n(exact.begin()+pos-b.start,m,1);
      prev={pos,m,z};written+=packed::size(prev);
      w.first+=1+l/16;
      w.repair+=(m+15)/16;w.n++;
     }else{
      materialize(out,pos,distance,m);w.first+=ticks;
     }
     pos+=m;
    }
    if(prev.m)encode(out.data()+prev.x,prev,~0u);
    U tail=b.stop-pos;
    literals(tail);base+=(tail+15)/16;w.first+=(tail+15)/16;
    maxpending=max(maxpending,w.n);
   }
   U first=0,repair=0,overlap=0;
   #ifdef PACKET_SIM
   Window window(head,ws.back().b.stop);
#endif
   for(auto& w:ws){
    auto b=w.b;
    auto& d=w.map;
    Reg saved=regs;
    U last=b.start,count=0;
    for(U g=0;g*16<b.stop-b.start;g++){
     U value=d.get(g);
     if(!value)continue;
     U x=b.start+g*16+value-1;
     if(x<last){assert(value==1);continue;}
     w.dirty++;
     while(x!=~0u){
      assert((x-b.start)/16==g&&x>=last&&x+3<=b.stop);
      U next;auto e=decode(out.data()+x,x,next);
      U off=packed::bind(e.word,saved);
      #ifdef PACKET_SIM
      window.note(x,e.m,off);
#endif
      materialize(out,x,off,e.m);count++;last=x+e.m;
      x=next;
     }
    }
    assert(count==w.n&&last<=b.stop);
    assert(!memcmp(out.data()+b.start,raw.data()+b.start,b.stop-b.start));
    regs=w.regs.result(saved);
    first=max(first,w.first);repair+=w.repair;overlap=max(overlap,w.first)+w.repair;
    active+=w.dirty;
   }
   #ifdef PACKET_SIM
   stripe_log.emplace_back(std::move(window));
#endif
   stage+=first;fix+=repair;onefix+=overlap;full+=first+repair;
  }
  assert(out==raw);
 }
};
#ifndef PACKET_SIM
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U k:{4,8})for(U mode:{0,1,2}){
  Measure m;m.replay(x,k,mode);
  cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<k<<","<<mode<<","<<m.mixed<<","<<m.max_length<<","<<m.past<<","<<m.smallpast<<","<<m.tags<<","<<m.written<<","<<m.matches<<","<<m.delayed_bytes<<","<<m.symbol<<","<<m.maxpending<<","<<m.active<<","<<m.base<<","<<m.stage<<","<<m.fix<<","<<m.onefix<<","<<double(m.base)/m.full<<","<<double(m.base)/m.onefix<<"\n";
 }
}
#endif
