#pragma once
// Included within namespace archive. Ordinary outgoing taps x[u-L] plus
// incoming x[u] supply all writes. Every method works on pre-update states.
template<int N>struct Bits{
 std::array<u64,(N+63)/64> data{};
 void put(int p,int w,unsigned z){
    assert(0<=p&&p+w<=N&&z<(1u<<w));
    for(int i=0;i<w;i++,p++){
       u64 bit=u64(1)<<(p&63);
       data[p>>6]=(data[p>>6]&~bit)|((z&(1u<<i))?bit:0);
    }
 }
 unsigned at(int p,int w)const{
    assert(0<=p&&p+w<=N);unsigned z=0;
    for(int i=0;i<w;i++,p++)z|=unsigned((data[p>>6]>>(p&63))&1)<<i;
    return z;
 }
};
struct Fills{
 static constexpr int live=R,near=R+1,far=R+2;
 Bits<bits-A*5> longrow[live];Bits<370> recent[near];Bits<45> extra[far];
 static constexpr int source(int a){
    int j=0;while(j<S&&len[j]<a)j++;return j;
 }
 static constexpr int lag(int a){return a-(source(a)?len[source(a)-1]:0);}
 template<class GET>void record(int t,const State&F,GET prior,unsigned token){
    int lane=t%K,g=t/K;
    std::array<unsigned,D+1> tap{};tap[0]=token;
    for(int j=0;j<D;j++)tap[j+1]=prior(len[j]-1);
    auto&row=longrow[g%live];
    if(!lane){
       int p=0;
       for(int j=S;j<D;j++)for(int a=0;a<3;a++){
          row.put(p,width[a],F[j][a]);p+=width[a];
       }
       assert(p==550);
    }
    if(lane<K-1){
       int p=550+step*lane;row.put(p,5,token);p+=5;
       for(int j=S;j<D;j++){row.put(p,5,tap[j+1]);p+=5;}
       assert(p==550+step*(lane+1));
    }
    int n=0,f=0;
    // Static wiring. Age a at future boundary b is x[b-a], obtained
    // now at t=b-lag(a), by sampling tap source(a).
    for(int a=1;a<=A;a++){
       int d=lag(a);assert(1<=d&&d<=13);auto val=tap[source(a)];
       if(d<=K){
          if(d==K-lane)recent[(g+1)%near].put(n,5,val);
          n+=5;
       }else{
          if(d==2*K-lane)extra[(g+2)%far].put(f,5,val);
          f+=5;
       }
    }
    assert(n==370&&f==45);
 }
 State read(int t)const{
    int g=t/K,n=0,f=0;Packed dst;
    for(int a=1;a<=A;a++){
       unsigned x;
       if(lag(a)<=K){x=recent[g%near].at(n,5);n+=5;}
       else{x=extra[g%far].at(f,5);f+=5;}
       dst.write((a-1)*5,5,x);
    }
    for(int i=0;i<bits-A*5;i+=5)dst.write(A*5+i,5,longrow[g%live].at(i,5));
    return dst.recover(t%K);
 }
};
struct Periodic{
 // Optimistic competitor requiring independent access to all required raw
 // taps. The raw ring reaches K-1 events earlier than the oldest rollback.
 Bits<550> anchor[R];
 std::array<unsigned,H+C+K-1> raw{};
 void record(int t,const State&F,unsigned token){
    if(!(t%K)){
       auto&a=anchor[(t/K)%R];int pos=0;
       for(int j=S;j<D;j++)for(int k=0;k<3;k++){
          a.put(pos,width[k],F[j][k]);pos+=width[k];
       }
       assert(pos==550);
    }
    raw[t%raw.size()]=token;
 }
 State read(int t)const{
    const auto&a=anchor[(t/K)%R];int pos=0,d=t%K;State r{};
    auto symbol=[&](int i){return i<0?0:raw[i%raw.size()];};
    for(int j=0;j<D;j++)for(int p=0;p<3;p++){
       auto w=width[p],n=len[j];unsigned f=0;
       if(j<S){
          for(int i=0;i<n;i++)f^=rot(symbol(t-1-i),5*i,w);
       }else{
          f=rot(a.at(pos,w),5*d,w);pos+=w;
          for(int i=0;i<d;i++){
             f^=rot(symbol(t-1-i),5*i,w);
             f^=rot(symbol(t-1-n-i),5*(n+i),w);
          }
       }
       r[j][p]=f;
    }
    return r;
 }
};
