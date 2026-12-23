#include "../memory/hazard.hh"
struct St{
 int id,len,base,all,early;
 U a;
 bool pure;
};
struct Counts{
 long n=0,had=0,both=0,alive=0,delay=0,before=0,full=0,late3=0,near=0,same=0,pure=0,different=0,scalar=0,strict=0,sq=0,reg=0,shortboth=0;
 long fresh=0,kill=0,dual8=0,ex8=0,ex8late=0,ex8ready=0,ex8reg=0;
};
int main(int argc,char**argv){
 assert(argc==3);int n=1800000,warm=600000;
 bool intel=std::string(argv[1]).ends_with(".zstprefix");
 Graph g(n,384,6,10,2);g.read(argv[1],intel,false);
 std::unique_ptr<Replay> raw;std::unique_ptr<Hazard> h;
 if(intel){
  raw=std::make_unique<Replay>(g,warm);raw->ingest(argv[1]);
  h=std::make_unique<Hazard>(g,*raw,argv[1]);
 }
 std::unique_ptr<Source> src;
 if(!intel)src=std::make_unique<Source>(argv[1]);
 int last[256]{};
 Counts stats[2]{};
 struct Info{U a;int size,cls;};std::vector<Info> info(n+1);

 std::deque<St> active;
 for(int i=1;i<=n;i++){
  auto&r=g.recs[i];int ren=g.times[i].ren;
  int issue=ren+2;for(int j=0;j<r.parents;j++)issue=std::max(issue,g.times[r.producer[j]].done);
  int read=0,write=0,base=-1,early=issue;U ld=0,st=0;bool pure=true;
  if(!intel){
   Rec a;assert(src->read(a));assert(a.pc==r.pc);
   if(a.kind==1){ld=a.ea;read=a.size;pure=a.scalarload();}
   if(a.kind==2){
    st=a.ea;write=a.size;
    assert(a.nin>=1+a.offset);early=ren+2;
    for(int k=0;k<=a.offset;k++)early=std::max(early,g.times[last[a.in[k]]].done);
    pure=!a.upd&&!a.offset&&a.nin==2&&a.in[1]<31;
   }
   if((read||write)&&a.nin)base=a.in[0];
   int cls=-1;
    if(a.kind==2&&a.size==8&&a.nin==2+a.offset)cls=a.in[1+a.offset]>=32&&a.in[1+a.offset]<64;
    if(a.kind==1&&a.size==8&&a.nout==1)cls=a.out[0]>=32&&a.out[0]<64;
    info[i]={ld,read,cls};
    for(int k=0;k<a.nout;k++)last[a.out[k]]=i;
  }else{
   auto&m=raw->m[i];read=m.read;write=m.write;ld=m.address;st=m.store_addr;pure=!(read&&write);
   if(write){early=h->slots[i].address[Common];assert(h->slots[i].address[All]==issue);}
  }
  while(!active.empty()&&g.times[active.front().id].ret<ren)active.pop_front();
  if(i>warm&&read){
   const St *newer=nullptr,*older=nullptr,*near=nullptr,*far=nullptr;
   for(auto it=active.rbegin();it!=active.rend();++it){
    if(it->a+it->len<=ld||it->a>=ld+read)continue;
    if(!near)near=&*it;
    else {far=&*it;break;}
    if(it->a>ld||it->a+it->len<ld+read)continue;
    newer=&*it;
   }
   if(newer&&far&&far->a<=ld&&far->a+far->len>=ld+read)older=far;
   for(int k=0;k<2;k++){
    auto&t=stats[k];t.n++;
    if(far&&read==8&&far->len==8&&far->a==ld){
     t.dual8++;
     int gap=(k?near->early:near->all)-issue;
     if(gap>0&&(k?far->early:far->all)<=issue){
      if(!intel&&k==1&&far->all<=issue){
       int intervening=0,before=0,sameclass=0;
       for(int q=far->id+1;q<i;q++){
         auto&ev=info[q];
         if(ev.size&&ev.a<ld+8&&ld<ev.a+ev.size){
           intervening++;before+=q<near->id;sameclass+=q<near->id&&ev.cls==info[i].cls;
         }
       }
       std::cout<<"hit,"<<argv[2]<<','<<std::hex<<g.recs[far->id].pc<<','<<g.recs[near->id].pc<<','<<r.pc<<std::dec;
       for(int z:{i-far->id,i-near->id,gap,info[far->id].cls,info[near->id].cls,info[i].cls,intervening,before,sameclass})std::cout<<','<<z;
       std::cout<<'\n';
     }
     t.ex8++;t.ex8late+=gap>3;t.ex8ready+=gap>3&&far->all<=issue;
      t.ex8reg+=gap>3&&far->all<=issue&&base>=0&&far->base==base;
     }
    }
    if(!newer)continue;
    t.had++;
    bool delay=(k?newer->early:newer->all)>issue;
    t.delay+=delay;
    if(!older)continue;
    t.both++;t.alive+=g.times[older->id].ret>=issue;
    t.shortboth+=i-older->id<=64;
    if(!delay)continue;
    t.before++;
    if((k?older->early:older->all)>issue)continue;
    t.full++;
    int gap=(k?newer->early:newer->all)-issue;
    t.late3+=gap>3;t.near+=i-older->id<=64;
    bool same=older->len==read&&newer->len==read&&newer->a==ld&&older->a==ld;
    bool scalar=same&&read<=8&&read>=4;
    bool reg=base>=0&&base==older->base;
    bool firstReady=older->all<=issue,valid=pure&&older->pure&&newer->pure;
    t.same+=same;t.reg+=reg;t.pure+=valid;
    t.different+=g.recs[newer->id].pc!=g.recs[older->id].pc;
    t.scalar+=scalar;t.strict+=scalar&&valid&&firstReady&&gap>3;
    t.sq+=g.times[older->id].ret>=issue;
    t.fresh+=firstReady;
    t.kill+=scalar&&valid&&firstReady&&gap>3&&reg;
   }
  }
  if(write){
   active.push_back({i,write,base,issue,early,st,pure});
   if(active.size()>114)active.pop_front();
  }
 }
 for(int k=0;k<2;k++){
  auto&t=stats[k];std::cout<<argv[2]<<','<<intel<<','<<k;
  for(auto v:{t.n,t.had,t.both,t.alive,t.delay,t.before,t.full,t.late3,t.near,t.same,t.pure,t.different,t.scalar,t.strict,t.sq,t.reg,t.shortboth,t.fresh,t.kill,t.dual8,t.ex8,t.ex8late,t.ex8ready,t.ex8reg})std::cout<<','<<v;
  std::cout<<'\n';
 }
}
