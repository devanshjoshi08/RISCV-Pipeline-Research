#define PACKET_SIM 1
#include "replay.cc"
struct Piece{U start,end,next,last,lane;};
U simulate(const Window& w,U cap,U lanes,U cutoff,U method,U gate){
 auto& jobs=w.items;
 if(jobs.empty())return 0;
 vector<Piece> q;
 for(U i=0;i<jobs.size();){
  U start=i++;
  if(method==0)while(i<jobs.size()&&jobs[i].to/cutoff==jobs[start].to/cutoff)i++;
  if(method==1)while(i<jobs.size()&&i-start<cutoff)i++;
  if(method==2)while(i<jobs.size()&&jobs[i].to<jobs[start].to+cutoff)i++;
  q.push_back({jobs[start].to,i<jobs.size()?jobs[i].to:cap,start,i,U(q.size())%lanes});
 }
 vector<U> owner(cap);
 for(U j=0;j<q.size();j++)fill(owner.begin()+q[j].start,owner.begin()+q[j].end,j);
 vector<U> at(lanes),wake(lanes);
 for(U j=0;j<lanes;j++)at[j]=j;
 auto visibility=[&](U p){return q[p].next==q[p].last?q[p].end:jobs[q[p].next].to;};
 U t=0,n=0,front=0;
 while(n<jobs.size()){
  for(U l=0;l<lanes;l++)if(wake[l]==t&&t>0){
   U p=at[l];auto& seg=q[p];wake[l]=0;n++;
   assert(seg.next<seg.last);
   if(++seg.next==seg.last)at[l]+=lanes;
  }
  if(n==jobs.size())break;
  while(q[front].next==q[front].last)front++;
  for(U l=0;l<lanes;l++)if(!wake[l]&&at[l]<q.size()){
   U p=at[l];const auto& s=q[p];auto e=jobs[s.next];
   int x=int(e.to)-int(e.d);int upto=x+int(min(e.d,e.run));bool blocked=false;
   if(upto>0&&x<int(s.start)){
    if(gate==0)blocked=min(U(upto),s.start)>visibility(front);
    else for(U j=owner[max(x,0)];j<p&&q[j].start<U(upto);j++){
     if(min(U(upto),q[j].end)>visibility(j)){blocked=true;break;}
    }
   }
   if(!blocked)wake[l]=t+(e.run+15)/16;
  }
  t++;assert(t<2500000);
 }
 return t;
}
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U mode:{0,1}){
  Measure m;stripe_log.clear();m.replay(x,8,mode);
  for(U method:{0,1,2})for(U scale:{1,4,16})for(U gate:{0,1}){
   U duration=0,cutoff=method==1?scale:scale*32;
   for(const auto& w:stripe_log)duration+=simulate(w,w.end-w.head,8,cutoff,method,gate);
   cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<mode<<","<<method<<","<<cutoff<<","<<gate<<","<<m.base<<","<<m.stage<<","<<duration<<","<<double(m.base)/(m.stage+duration)<<"\n";
  }
 }
}
