#include "common.hh"
template<int bits,int ways>
struct Cache{
 vector<array<U,ways>> sets;
 Cache():sets(1<<bits){}
 bool hit(U line)const{auto &s=sets[line&((1<<bits)-1)];return find(s.begin(),s.end(),line+1)!=s.end();}
 bool access(U line){
   auto& s=sets[line&((1<<bits)-1)];U t=line+1;
   for(auto &x:s){swap(x,t);if(t==line+1)return true;if(!t)return false;}
   return false;
 }
};
struct Mark{
 int first=-1,latest=-1;
 void add(int c){if(first<0)first=c;latest=c;}
 bool lead(int c,int gap)const{return first>=0&&c-first>=gap;}
};
struct State{bool seen=false,accepted=false;Mark admit,stock,pop;};
struct Count{
 U high=0,pops=0,admitted=0,vectors=0,edges=0,dups=0,dm64=0,dm256=0;
 U warmV1=0,warmV2=0,dupCold1=0,dupCold2=0,all1=0,all2=0,meta1=0,meta2=0,new1=0,new2=0;
 U stock=0,uniqueS=0,extras=0,uniqueP=0,coldlist1=0,coldlist2=0;
 U s8=0,sp8=0,a8=0,s24=0,sp24=0,a24=0,a1=0,a96=0,distEarly=0,distSkipped=0,bytes=0,distBound=0;
 void emit(size_t e,const Index&ix,int q,int shift)const{
   cout<<ix.cap<<","<<ix.degree<<","<<ix.build<<","<<q<<","<<e<<","<<shift;
   for(auto x:{high,pops,admitted,vectors,edges,dups,dm64,dm256,warmV1,warmV2,dupCold1,dupCold2,all1,all2,meta1,meta2,new1,new2,stock,uniqueS,extras,uniqueP,coldlist1,coldlist2,s8,sp8,a8,s24,sp24,a24,a1,a96,distEarly,distSkipped,bytes,distBound})cout<<","<<x;
   cout<<"\n";
 }
};
struct Study{
 const Index& ix;
 int shift;Count c{};
 Cache<6,12> l1;
 Cache<11,8> l2;
 Study(const Index& x,int off):ix(x),shift(off){}
 U block(Id id)const{return U(id)*ix.g.size_data_per_element_+shift;}
 U word(Id id)const{return block(id)+ix.g.offsetData_;}
 U tag(Id id)const{return (1ULL<<38)+id*2;}
 bool touch(U a){
   if(l1.access(a>>6))return false;
   return !l2.access(a>>6);
 }
 void visit(Id id,bool dup){
   U a=tag(id);bool m1=!l1.hit(a>>6);bool m2=touch(a);
   c.meta1+=m1;c.meta2+=m2;
   U v=word(id)>>6;bool absent=!l1.hit(v);bool low=absent&&!l2.hit(v);
   if(dup){c.dupCold1+=absent;c.dupCold2+=low;c.warmV1+=!m1;c.warmV2+=!m2;}
   else{c.new1+=absent;c.new2+=low;}
 }
 void feature(Id id,bool base){
   for(U line=word(id)>>6;line<=(word(id)+sizeof(Row)-1)>>6;line++){
     bool m1=!l1.hit(line),m2=touch(line<<6);
     if(base){c.all1+=m1;c.all2+=m2;}
   }
 }
 void activate(Id v,int neighbors,State&s,int scored){
    c.pops++;
    U a=block(v);
    bool miss1=!l1.hit(a>>6),miss2=touch(a);
    for(U l=(a>>6)+1;l<=(a+4*(neighbors+1)-1)>>6;l++)touch(l<<6);
    c.coldlist1+=miss1;c.coldlist2+=miss2;
    if(!miss2)return;
    c.s8+=s.stock.lead(scored,8);
    c.sp8+=s.stock.lead(scored,8)||s.pop.lead(scored,8);
    c.a8+=s.admit.lead(scored,8);
    c.s24+=s.stock.lead(scored,24);
    c.sp24+=s.stock.lead(scored,24)||s.pop.lead(scored,24);
    c.a24+=s.admit.lead(scored,24);
    c.a1+=s.admit.lead(scored,1);
    c.a96+=s.admit.lead(scored,96);
 }
 void bound(const Row& q,Id v,float threshold,float score){
   // Oracle nonnegative rejection by 16-coordinate chunks. Integer-valued floats, no roundoff here.
   c.bytes+=sizeof(Row);
   if(score<threshold)return;
   float partial=0;
   for(int i=0;i<dim;i+=16){
      for(int j=i;j<i+16;j++){
        float d=q[j]-ix.data[v][j];
        partial+=d*d;
      }
      if(partial>=threshold){
         c.distEarly+=(i<dim-16);
         c.distSkipped+=(dim-i-16)*sizeof(float);break;
      }
   }
   // Optimistic block-norm metadata for free, 8 exact norms known before reading v.
   double lower=0;
   for(int i=0;i<dim;i+=16){
     double a=0,b=0;
     for(int j=i;j<i+16;j++){a+=q[j]*q[j];b+=ix.data[v][j]*ix.data[v][j];}
     double d=sqrt(a)-sqrt(b);lower+=d*d;
   }
   c.distBound+=lower>=threshold;
 }
 Heap search(const Row& q,size_t ef){
   vector<State>s(ix.cap);array<Id,64> d64;array<Id,256> d256;
   d64.fill(~0U);d256.fill(~0U);
   Id root=ix.seed(q,[&](Id v){c.high++;feature(v,false);});
   float d=ix.dist(root,q);Heap pending,keepbest;
   pending.emplace(-d,root);keepbest.emplace(d,root);
   s[root].seen=true;s[root].accepted=true;
   d64[root%64]=d256[root%256]=root;
   touch(tag(root));feature(root,false);
   int count=0;
   while(!pending.empty()){
     auto top=pending.top();
     if(-top.first>keepbest.top().first)break;
     pending.pop();Id origin=top.second;
     auto ptr=ix.g.get_linklist0(origin);
     int n=ix.g.getListCount(ptr);
     activate(origin,n,s[origin],count);
     if(!pending.empty()&&-pending.top().first<=keepbest.top().first){
        auto& w=s[pending.top().second];
        c.extras++;c.uniqueP+=(w.pop.first<0&&w.stock.first<0);w.pop.add(count);
     }
     for(int j=1;j<=n;j++){
        Id id=ptr[j];ensure(id<s.size(),"neighbor range");
        auto& w=s[id];c.edges++;
        visit(id,w.seen);
        c.dm64+=id==d64[id%64];c.dm256+=id==d256[id%256];d64[id%64]=d256[id%256]=id;
        if(w.seen){c.dups++;continue;}
        w.seen=true;feature(id,true);
        float value=ix.dist(id,q);++count;c.vectors++;
        if(keepbest.size()==ef)bound(q,id,keepbest.top().first,value);
        if(keepbest.size()<ef||value<keepbest.top().first){
          w.accepted=true;w.admit.add(count);c.admitted++;
          pending.emplace(-value,id);keepbest.emplace(value,id);
          if(keepbest.size()>ef)keepbest.pop();
          auto& hit=s[pending.top().second].stock;
          c.stock++;c.uniqueS+=hit.first<0;hit.add(count);
        }
     }
   }
   return keepbest;
 }
};
int main(int argc,char**argv){
 ensure(argc>=6,"N queries M efBuild efSearch...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 cout<<"n,m,build,query,ef,shift,high,pops,admitted,vectors,edges,dups,dm64,dm256,warmV1,warmV2,dupCold1,dupCold2,all1,all2,meta1,meta2,new1,new2,stock,uniqueS,extras,uniqueP,coldlist1,coldlist2,s8,sp8,a8,s24,sp24,a24,a1,a96,distEarly,distSkipped,bytes,distBound\n";
 for(int k=5;k<argc;k++){
   int ef=atoi(argv[k]);ensure(ef>=keep,"ef");
   Study state(ix,param("SHIFT",0));int j=0;
   for(auto&q:ix.queries){
      state.c={};auto found=state.search(q,ef);ix.check(q,found,ef);
      state.c.emit(ef,ix,j++,state.shift);
   }
   cout.flush();
 }
}
