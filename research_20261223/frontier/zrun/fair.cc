#include "source.hh"
struct Item{U x,m,d,b,ordinal,l;};
struct Piece{U start,first,last;};
struct Stripe{
 vector<Item> cmds;
 U first=0,serial=0,traffic=0,stage=0,blocks_n=0,tags=0;
 Stripe(U begin,U end){
  blocks_n=end-begin;
  for(U b=begin;b<end;b++){
   auto& r=blocks[b];U p=r.start,issue=0;
   tags+=(r.stop-r.start+15)/16;
   for(U i=r.first;i<r.last;i++){
    auto [l,m,d,c]=op[i];p+=l;
    serial+=1+l/16+(m-1)/16;issue+=1+l/16;
    traffic+=m<=6?m:m<=20?6:9;
    cmds.push_back({p,m,d,b,i-r.first,l});
    p+=m;
   }
   U trail=(r.stop-p+15)/16;serial+=trail;issue+=trail;first=max(first,issue);
  }
 }
};
struct Sim {U64 cycles=0,checks=0,attempts=0,active=0,cost=0,extra=0,read=0,span=0,peak=0;};
void test(const Stripe& a,U choice,U lanes,U pipeline,Sim& c){
 auto& jobs=a.cmds;
 c.span+=a.first;c.cycles+=a.first;
 if(jobs.empty())return;
 U stride=1;
 if(choice>2){
  U budget=(5120+512)*lanes;
  U n=budget/choice-a.blocks_n;
  stride=(U(jobs.size())+n-1)/n;
 }
 vector<Piece> group;
 for(U i=0;i<jobs.size();){
  U j=i++;auto item=jobs[j];U origin=blocks[item.b].start;
  if(choice==0){
   while(i<jobs.size()&&jobs[i].b==item.b&&(jobs[i].x-origin)/16==(item.x-origin)/16)i++;
  }else while(i<jobs.size()&&jobs[i].b==item.b&&i-j<stride)i++;
  group.push_back({item.x-(choice==2?item.l:0),j,i});
 }
 U aux=choice==0?(a.tags*5+7)/8:choice==1?U(jobs.size())*6:choice==2?0:U(group.size())*choice;
 c.cost+=aux;c.peak=max(c.peak,U64(aux));c.active+=group.size();
 U wall=0,oldest=0,done=0;
 vector<U> next(lanes),end(lanes);
 for(U j=0;j<lanes;j++)next[j]=j;
 while(done<jobs.size()){
  for(U j=0;j<lanes;j++)if(end[j]==wall&&wall>0){
   auto& g=group[next[j]];end[j]=0;done++;
   if(++g.first==g.last)next[j]+=lanes;
  }
  if(done==jobs.size())break;
  while(group[oldest].first==group[oldest].last)oldest++;
  U fence=choice==2?group[oldest].start:jobs[group[oldest].first].x;
  for(U j=0;j<lanes;j++)if(end[j]==0&&next[j]<group.size()){
   auto& g=group[next[j]];auto e=jobs[g.first];c.attempts++;
   U src=e.x-e.d,limit=src+min(e.m,e.d);
   if(src<g.start&&min(g.start,limit)>fence)continue;
   U t=(e.m+15)/16;
   if(choice==2)t=pipeline?t+(e.l+15)/16:(e.l+e.m+15)/16;
   if(choice==0&&pipeline)t+=((e.x&15)+(e.m<=6?e.m:e.m<=20?6:9)>16);
   end[j]=wall+t;c.checks++;
  }
  wall++;assert(wall<5000000);
 }
 c.cycles+=wall;
}
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U k:{8}){
  vector<Stripe> s;U base=0,total=0;
  for(U b=0;b<blocks.size();b+=k){s.emplace_back(b,min(U(blocks.size()),b+k));base+=s.back().serial;total+=s.back().traffic;}
  for(U a:{0,1,2,4,12,20})for(U p=0;p<=(a==0||a==2);p++){
   Sim z;for(auto& r:s)test(r,a,k,p,z);
   cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<a<<","<<p<<","<<z.span<<","<<base<<","<<z.cycles<<","<<z.checks<<","<<z.attempts<<","<<z.active<<","<<z.cost<<","<<z.peak<<","<<total<<","<<double(base)/z.cycles<<"\n";
  }
 }
}
