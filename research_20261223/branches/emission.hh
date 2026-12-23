#pragma once
// On each conditional occurrence of a PC, treat the interval since its
// previous visit as one emitted symbol. No EAs or instruction distances.
namespace marks {
enum Expert{STANDARD,SINGLE,SERIAL,STATE,PULSE,MIX,WIDE,SIZE};
const char* label[]={"standard","single","serial","state","pulse","mix","wide"};
constexpr int S=6,W=16,P=8,B=1<<16;
struct Pulse {u64 id=0,mask=0;int count=0;};
struct Phase {
    int pos=0,sum=0,low=256,step=0;
    int last=0,run=0,prior=0;u64 words=0;
    void reset(){*this=Phase{};}
    void update(int d){
       words=(words<<6)|(d&63);sum+=d;pos++;
       if(pos>1)step|=d^low;
       low=min(low,d);
       if(d!=last){prior=run;run=0;}
       last=d;run++;
    }
    int shift()const{return step?min(5,int(countr_zero(unsigned(step)))):0;}
    int size()const{return pos?(sum-pos*low)>>shift():0;}
    int value()const{return pos?(last-low)>>shift():0;}
};
struct Site{
 u64 pc=0,outcomes=0,prevflow=0,sig=0;
 int t=0,run=0,misses=0,freq=0,gap=0,burst=0;
 int timestamps[32]{};
 Phase ep;
 Pulse pulses[S]{};
 int8_t use[SIZE][4]{};
 long gain[SIZE]{},wins[SIZE]{},cost[SIZE]{},n=0,err=0;
};
struct Metrics{
 long raw=0,high=0,changed=0,won=0,lost=0,net=0;
};
struct Record{
 int n=0,prior=0,bucket=0;Site*b=nullptr;
 bool active=false,base=false,y=false,alt[SIZE]{};
 uint16_t ids[P+5*W];
};
inline int16_t weights[SIZE][B];
inline int sizes[SIZE]{};
inline int positions[SIZE][P+5*W];
inline int magnitude(int x){
 int k=abs(x);return (x<0?-1:1)*(k<=12?k:12+int(bit_width(unsigned(k-12))));
}
inline int sum(int i,const Record&x){
 int q=x.prior;
 for(int j=0;j<sizes[i];j++)q+=weights[i][x.ids[positions[i][j]]];
 return q;
}
inline int8_t gradient[SIZE][2049];
struct Trial {
 unordered_map<u64,Site> sites;
 array<Site*,33> recent{};
 deque<Record> q;
 Metrics score[SIZE];int epoch=64,start=0,ord=0;
 long total=0,error=0,enabled=0,hot=0;u64 flow=0,ghr=0;
 void init(int first,int boundary){
    start=first;epoch=boundary;
    for(int m=0;m<SIZE;m++){
       auto add=[&](int p){positions[m][sizes[m]++]=p;};
       for(int i=0;i<P;i++)add(i);
       if(m==WIDE)for(int i=P;i<P+W*5;i++)add(i);
       else if(m==MIX){
          for(int i:{0,4,8,12,16,19,21,27,32,34,37,45,48,51,54,62})add(P+i);
       }else for(int i=0;i<W;i++)add(P+W*m+i);
       for(int z=-1024;z<=1024;z++){
          double p=1./(1.+exp(-z/128.));
          gradient[m][z+1024]=int8_t(round((m==WIDE?2:7)*(1.-p)));
       }
    }
 }
 void retire(int t){
   while(!q.empty()&&q.front().n+64<=t){
      auto&x=q.front();auto&b=*x.b;
      b.misses+=x.base!=x.y;
      if(x.active){
         for(int m=0;m<SIZE;m++){
            int z=clamp(sum(m,x),-1024,1024);
            int delta=x.y?gradient[m][1024+z]:-gradient[m][1024-z];
            if(delta)for(int j=0;j<sizes[m];j++){
               auto&cell=weights[m][x.ids[positions[m][j]]];
               cell=int16_t(clamp(int(cell)+delta,-512,511));
            }
            if(x.alt[m]!=x.base){
               auto&g=b.use[m][x.bucket];
               g=int8_t(clamp(int(g)+(x.base!=x.y?1:-1),-8,15));
            }
         }
      }
      q.pop_front();
   }
 }
 void refresh(Site&b){
    int n=0;
    for(auto*x:recent){
       if(!x||x==&b||x->t<b.t||x->burst<2)continue;
       bool duplicate=false;for(int i=0;i<n;i++)duplicate|=b.pulses[i].count==x->burst;
       if(duplicate)continue;
       b.pulses[n++]={scramble(x->pc),x->outcomes,x->burst};
       if(n==S)break;
    }
    while(n<S)b.pulses[n++]={};
 }
 void vectorize(Record&x,const Site&b,int d,int hit,int conf,bool tage,bool tsc){
    int idx=0;u64 k=scramble(b.pc),last=b.outcomes&1;
    auto add=[&](u64 v){x.ids[idx]=uint16_t(scramble(k^scramble(v)^scramble(idx+971)));idx++;};
    add(0);add(x.base);add(conf*2+x.base);add(hit/4);add(tage*4+tsc*2+x.base);add(b.outcomes&3);add(magnitude(b.run)*2+last);add(b.freq&7);
    for(int j:{1,3,6,10,17,29}){
       add(b.outcomes&((1ull<<j)-1));add(ghr&((1ull<<j)-1));
    }
    for(int j:{8,16,32,48})add(flow&((1ull<<j)-1));
    assert(idx==P+W);
    const auto&s=b.ep;
    add(d);add(magnitude(d));add(b.gap);add(magnitude(d-b.gap));add(d*2+last);add(s.last);
    add(s.run);add(magnitude(s.run));add(s.prior);add(s.pos);add(magnitude(s.pos));
    add(s.sum);add(magnitude(s.sum));add(b.sig&255);add(b.sig&65535);add(s.pos*2+last);
    assert(idx==P+2*W);
    for(int j:{12,18,24,36,48,60}){
       add(s.words&((1ull<<j)-1));add(b.sig&((1ull<<j)-1));
    }
    for(int n:{4,8,16,32})add(ord-b.timestamps[(b.freq-n)&31]);
    assert(idx==P+3*W);
    int excess=s.size(),balance=s.pos-excess,a=s.value();
    for(int v:{s.pos,magnitude(s.pos),s.low,a,excess,balance,s.pos-b.run,s.sum-s.pos*s.low,
                magnitude(balance),magnitude(excess),balance-a,balance+b.run})add(v);
    add(64*balance+s.pos);add(64*excess+a);add(4*excess+int(b.outcomes&3));add(4*balance+int(b.outcomes&3));
    assert(idx==P+4*W);
    for(int i=0;i<S;i++){
       auto&u=b.pulses[i];
       int rel=s.pos-u.count;
       add(u.id^scramble(rel));add(u.id^scramble(rel*2+last));
       if(i<4)add(u.id^scramble(balance-u.count));
    }
    assert(idx==P+5*W);
 }
 void predict(const Control&e,bool base,int hit,int conf,bool tage,bool tsc){
    retire(e.n);ord++;
    auto&b=sites[e.pc];b.pc=e.pc;
    int d=b.t?ord-b.t:0;
    if(!d||d>epoch){b.ep.reset();refresh(b);}else b.ep.update(d);
    b.sig=(b.sig<<6)|((flow^rotl(b.prevflow,(d*5)&63))&63);
    auto&x=q.emplace_back();x.b=&b;x.base=base;x.n=e.n;x.bucket=base*2+(conf>1);
    x.prior=(base?1:-1)*(base==tage?150+65*conf:160);
    x.active=b.misses>=2&&b.freq>=6;
    if(x.active){
       vectorize(x,b,d,hit,conf,tage,tsc);
       for(int m=0;m<SIZE;m++){
           int z=sum(m,x);bool vote=z>=0;x.alt[m]=vote;
           if(e.n<start||vote==base)continue;
           int delta=vote==e.taken?1:-1;auto&v=score[m];v.changed++;v.raw+=delta;v.high+=delta*(abs(z)>=128);
           if(b.use[m][x.bucket]>=3){
              v.net+=delta;v.won+=delta>0;v.lost+=delta<0;
              b.gain[m]+=delta;b.wins[m]+=delta>0;b.cost[m]+=delta<0;
           }
       }
    }
    x.y=e.taken;
    if(e.n>=start){
       total++;error+=base!=e.taken;enabled+=x.active;hot+=x.active&&base!=e.taken;
       b.n++;b.err+=base!=e.taken;
    }
    b.prevflow=flow;b.timestamps[b.freq&31]=ord;b.freq++;
    if(!b.t||e.taken!=(b.outcomes&1))b.run=0;
    b.run++;b.burst=d&&d<=8?b.burst+1:1;b.t=ord;b.gap=d;
    b.outcomes=2*b.outcomes+e.taken;
    ghr=ghr*2+e.taken;flow=rotl(flow,5)^scramble(e.pc*2+e.taken);
    int i=0;while(i<32&&recent[i]!=&b)i++;
    while(i){recent[i]=recent[i-1];i--;}recent[0]=&b;
 }
 void emit(const char*name){
    for(int m=0;m<SIZE;m++){
       auto&v=score[m];u64 best=0;long high=0,positives=0;
       for(auto&[pc,b]:sites){positives+=max(0L,b.gain[m]);if(b.gain[m]>high){high=b.gain[m];best=pc;}}
       printf("MARK,%s,%s,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%llx\n",name,label[m],epoch,total,error,enabled,hot,v.changed,v.raw,v.high,v.won,v.lost,v.net,positives,high,(unsigned long long)best);
    }
    auto*f=fopen(getenv("MARKS_PATH"),"a");assert(f);
    for(auto&[pc,b]:sites)if(b.err>=16){
       fprintf(f,"%s,0x%llx,%d,%ld,%ld",name,(unsigned long long)pc,epoch,b.n,b.err);
       for(int m=0;m<SIZE;m++)fprintf(f,",%ld",b.gain[m]);fprintf(f,"\n");
    }
    fclose(f);
 }
};
inline Trial trial;
}
