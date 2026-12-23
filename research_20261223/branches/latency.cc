#include "branch_io.h"
// PIP resolve-order demand replay, correct path only. Input all events,
// oldest fetched *reached* conditional gives a lower bound on age.
// Each lane decodes a prefix from one frame in one abstract cycle.
// At most P different frames can be read per cycle. Width, ports,
// stationarity and lookahead are exposed explicitly as controls.
struct Raw{u64 pc;unsigned fetch,execute,macro,flags;};
static_assert(sizeof(Raw)==24);
struct Op{int id,t,exec,fetch,macro;bool bad;int limit=INT_MAX;};
struct Set{
 int d,width,ports,reserved,capacity,look;
 struct Line {int key=-1,due=-1,last=-1;};
 Line a[16];
 int find(int key){
    for(int i=0;i<capacity;i++)if(a[i].key==key)return i;
    return -1;
 }
 bool read(int now,int key,unsigned protect){
    int slot=-1;
    for(int i=0;i<capacity;i++){
       if((protect>>i&1)||a[i].due>now)continue;
       if(slot<0||a[i].last<a[slot].last)slot=i;
    }
    if(slot<0)return false;
    a[slot]={key,now+d,now};return true;
 }
 void trial(const vector<Op>&v,const char*name,int K){
    int n=v.size(),t=0,l=0,r=0,peak=0,peakref=0;
    vector<int> ref(n);
    for(int i=0;i<n;i++)ref[i]=max(v[i].exec,i<width?0:ref[i-width]+1);
    long total=0,reads=0,occup=0,rate=0,delay=0,baseline=0,stale=0,slow=0;
    long wrong=0,wdelay=0,wref=0,wstale=0,wover2=0,wmiss=0,stall=0;
    int rref=0;
    while(l<n){
       if(l==r)t=max(t,v[l].exec);
       while(r<n&&v[r].exec<=t){
          auto&e=v[r];
          if(e.bad&&e.macro>400000){
             int slot=find(e.t/K);
             if(slot<0||a[slot].due>t)wmiss++;
          }
          r++;
       }
       while(rref<r&&ref[rref]<t)rref++;
       peak=max(peak,r-l);peakref=max(peakref,r-rref);
       int nactive=0;unsigned used=0;
       while(l<r&&nactive<width){
          auto&e=v[l];int slot=find(e.t/K);
          if(slot<0||a[slot].due>t)break;
          unsigned bit=1u<<slot;
          if(__builtin_popcount(used|bit)>ports)break;
          used|=bit;a[slot].last=t;
          if(e.macro>400000){
             long wait=t-e.exec,refwait=ref[l]-e.exec;
             assert(wait>=refwait);
             total++;delay+=wait;baseline+=refwait;
             stale+=e.limit<=t;slow+=e.limit<=ref[l];
             occup+=r-l;rate+=r-l>128;
             if(e.bad){
                wrong++;wdelay+=wait;wref+=refwait;
                wstale+=e.limit<=t;wover2+=max(0L,wait-2);
             }
          }
          l++;nactive++;
       }
       // First absent prefix in the oldest up to look pending requests.
       // Resident lines already needed by older requests are protected.
       // At most one read. Accepted frames become visible d cycles later.
       if(l<r&&t%4!=reserved){
          unsigned guard=0;
          for(int i=l;i<min(l+look,r);i++){
             int slot=find(v[i].t/K);
             if(slot>=0){guard|=1u<<slot;continue;}
             if(read(t,v[i].t/K,guard))reads+=v[i].macro>400000;
             break;
          }
       }
       if(nactive==0&&l<n&&v[l].macro>400000)stall++;
       t++;assert(t<200000000);
    }
    printf("%s,%d,%d,%d,%d,%d,%d,%d,%d,%d",name,K,width,ports,capacity,d,reserved,look,peak,peakref);
    for(long x:{total,reads,occup,rate,delay,baseline,stale,slow,wrong,wdelay,wref,wstale,wover2,wmiss,stall})printf(",%ld",x);
    printf("\n");
 }
};
int main(int argc,char**argv){
 assert(argc==4);BranchInput s(argv[1],0,2400000);
 ifstream data(argv[2],ios::binary);Raw x{};
 vector<Op> v;int pos=0;
 for(auto&e:s.ctrl){
    if(e.type==COND){
       assert(data.read((char*)&x,sizeof(x)));
       assert(x.pc==e.pc&&x.macro==e.n+1&&(x.flags&1)==e.taken);
       v.push_back({int(v.size()),pos,int(x.execute),int(x.fetch),int(x.macro),bool((x.flags^(x.flags>>1))&1)});
    }
    pos++;
 }
 assert(data.peek()==EOF);
 int j=0;
 for(auto&e:v){
    while(j<int(v.size())&&v[j].t<e.t+128)j++;
    e.limit=j<int(v.size())?v[j].fetch:INT_MAX;
 }
 sort(v.begin(),v.end(),[](auto&a,auto&b){return a.exec==b.exec?a.id<b.id:a.exec<b.exec;});
 for(int K:{8,16})for(int width:{1,2,4,8})for(int ports:{1,2,4}){
    if(ports>width)continue;
    Set{2,width,ports,0,4,8}.trial(v,argv[3],K);
    if(width==4&&ports==2){
       Set{2,width,ports,-1,4,8}.trial(v,argv[3],K);
       Set{2,width,ports,0,4,4}.trial(v,argv[3],K);
       Set{2,width,ports,0,8,8}.trial(v,argv[3],K);
       Set{4,width,ports,0,8,8}.trial(v,argv[3],K);
    }
 }
}
