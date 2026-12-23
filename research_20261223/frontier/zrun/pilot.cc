#include "source.hh"
struct Est {
 U64 direct=0,chain=0,symbols=0,duration=0,work=0,minspan=0,slack=0,delayed=0,latebytes=0,maximum=0;
 void estimate(U width,U depth){
  vector<U> stamp(width*(1<<17)),recent(depth);
  for(U i=0;i<blocks.size();i+=width){
   U head=blocks[i].start;
   U end=0,ideal=0;
   for(U j=i;j<min(U(blocks.size()),i+width);j++){
    auto b=blocks[j];U x=b.start;
    U now=0,done=0,total=0;
    fill(recent.begin(),recent.end(),0);
    for(U k=b.first;k<b.last;k++){
     auto [l,m,d,c]=op[k];
     U& prev=recent[(k-b.first)%depth];
     now=max(now,prev);
     U dur=1+l/16+(m-1)/16;
     total+=dur;now+=dur;
     U src=x+l-d,xm=x+l,required=0;
     fill_n(stamp.data()+x-head,l,now);
     if(src<b.start&&src+min(m,d)>head)direct++;
     if(src+min(m,d)>head){
      U begin=max(src,head)-head;
      U limit=src+min(m,d)-head;
      for(U z=begin;z<limit;z++)required=max(required,stamp[z]);
     }
     if(required>now){delayed++;latebytes+=m;chain+=src>=b.start;}
     prev=max(now,required+1);
     maximum=max(maximum,U64(prev-now));
     fill_n(stamp.data()+xm-head,m,prev);
     done=max(done,prev);
     x=xm+m;
    }
    U tail=(b.stop-x+15)/16;
    now+=tail;total+=tail;
    fill_n(stamp.data()+x-head,b.stop-x,now);
    done=max(now,done);
    work+=total;end=max(end,done);ideal=max(ideal,total);
   }
   duration+=end;minspan+=ideal;
  }
 }
};
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U k:{4,8})for(U d:{1,64,512,4096,65536}){
  Est a;a.estimate(k,d);
  cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<c.literal<<","<<c.matched<<","<<c.external<<","<<c.back<<","<<c.self<<","<<c.rep<<","<<c.minus1<<","<<c.patches<<","<<c.exits<<","<<c.maxindex<<","<<k<<","<<d<<","<<a.direct<<","<<a.chain<<","<<a.delayed<<","<<a.latebytes<<","<<a.maximum<<","<<a.duration<<","<<a.work<<","<<a.minspan<<","<<double(a.work)/a.duration<<","<<double(a.work)/a.minspan<<"\n";
 }
}
