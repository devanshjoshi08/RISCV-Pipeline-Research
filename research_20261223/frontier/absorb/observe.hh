constexpr int G=D/K, Max=1024;
static_assert(A==64);
struct Stats {
  long terms,lanes,noop,heads,zero,row,cert,fp16,i8,seg16,cert16,seg32,cert32,rows16,certrows16,rows32,certrows32;
};
Stats tally[5][4];
struct Mask {
 uint64_t oracle,cert;
 bool bound,fp16,i8;
};
static Mask keep[Max];
static bool identical(float x,float y){return bit_cast<uint32_t>(x)==bit_cast<uint32_t>(y);}
static bool safe(float x,float y){return identical(x,x+y)&&identical(x,x-y);}
static void measure(int owner,int h,const vector<int>& chain,const F& score,float norm,const F& v,const float* output){
  int n=chain.size();assert(n<=Max);
  if(n<128||n%16)return;
  auto& s=tally[owner][(n-1)/256];
  float x[A]={};
  bool all=true,proven=true;
  for(int r=0;r<n;r++){
    auto& m=keep[r];
    if(h%G==0)m={~0ull,~0ull,true,true,true};
    auto* value=&v[chain[r]*K+(h/G)*A];
    float a=score[r]/norm;
    assert(isfinite(a)&&a>=0);
    s.terms++;s.zero+=a==0;
    m.fp16&=a<=0x1p-25f; m.i8&=(score[r]<=1.f/510.f);
    float maxv=0;
    uint64_t same=0,ok=0;
    for(int t=0;t<A;t+=16){
      float seg=0;
      for(int j=t;j<t+16;j++)seg=max(seg,fabsf(value[j]));
      maxv=max(maxv,seg);
      float bound=a*seg;
      bool cert=true;
      for(int j=t;j<t+16;j++)cert&=safe(x[j],bound);
      if(cert)ok|=0xffffull<<t;
    }
    float cap=a*maxv;
    bool full=true;
    for(int j=0;j<A;j++){
       full&=safe(x[j],cap);
       float y=x[j]+a*value[j];
       if(identical(y,x[j]))same|=1ull<<j;
       x[j]=y;
    }
    assert((ok&~same)==0&&(!full||ok==~0ull));
    m.oracle&=same; m.cert&=ok;m.bound&=full;
    s.lanes+=popcount(same);s.noop+=same==~0ull;
    if(h%G==G-1){
      s.heads++;
      s.row+=m.oracle==~0ull;s.cert+=m.bound;
      s.fp16+=m.fp16;s.i8+=m.i8;
      for(int j=0;j<64;j+=16){s.seg16+=uint16_t(m.oracle>>j)==65535;s.cert16+=uint16_t(m.cert>>j)==65535;}
      for(int j=0;j<64;j+=32){s.seg32+=uint32_t(m.oracle>>j)==~0u;s.cert32+=uint32_t(m.cert>>j)==~0u;}
      all&=m.oracle==~0ull;proven&=m.bound;
      if(r%16==15){
          if(r%32==31){s.rows32+=all;s.certrows32+=proven;all=proven=true;}
          bool a0=true,b0=true;
          for(int k=r-15;k<=r;k++){a0&=keep[k].oracle==~0ull;b0&=keep[k].bound;}
          s.rows16+=a0;s.certrows16+=b0;
      }
    }
  }
  for(int j=0;j<A;j++)assert(identical(x[j],output[j]));
}
