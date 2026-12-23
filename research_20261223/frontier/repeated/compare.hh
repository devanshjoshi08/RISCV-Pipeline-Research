// Input rows use one BF16 rounding before each linear operation.
// Matrices accumulate in FP32. Cache equalities compare complete BF16 codes.
struct Pair {string name;int a,b,n;};
static vector<Pair> panel;
static uint16_t raw(float x){return bit_cast<uint32_t>(x)>>16;}
static void roundBF(F& x){for(float &a:x)a=narrow(a);}
static void observe(int layer,string kind,const F& x,int width){
   constexpr int chunk=32;assert(width%chunk==0);
   for(auto& [variant,a,b,n]:panel){
      long rows=0,same=0,blocks[5]={},q8=0,q8s=0,q4=0,q4s=0,all8=0,all4=0;
      double dot=0,left=0,right=0,mse=0;
      for(int t=0;t<n;t++){
         int matches=0,b8=0,b4=0;
         auto u=x.data()+(a+t)*width,v=x.data()+(b+t)*width;
         uint64_t mask=0;
         for(int j=0;j<width;j+=32){
            float ma=0,mb=0;
            for(int k=0;k<32;k++){
               float p=narrow(u[j+k]),r=narrow(v[j+k]);
               bool equal=raw(p)==raw(r);
               matches+=equal;mask=(mask<<1)|equal;
               ma=max(ma,abs(p));mb=max(mb,abs(r));
               dot+=double(p)*r;left+=double(p)*p;right+=double(r)*r;
               mse+=(double(p)-r)*(double(p)-r);
               int w=j+k+1;
               if(!(w%4)){
                 blocks[0]+=(mask&15)==15;
                 if(!(w%8))blocks[1]+=(mask&255)==255;
                 if(!(w%16))blocks[2]+=(mask&65535)==65535;
               }
            }
            blocks[3]+=(mask&UINT32_MAX)==UINT32_MAX;
            if(!((j+32)%64))blocks[4]+=mask==UINT64_MAX;
            auto quant=[&](int lim){
               float scaleA=narrow(ma/lim),scaleB=narrow(mb/lim);
               bool ok=true;
               for(int t=0;t<32&&ok;t++){
                  int p=scaleA?clamp<int>(int(roundf(narrow(u[j+t])/scaleA)),-lim,lim):0;
                  int q=scaleB?clamp<int>(int(roundf(narrow(v[j+t])/scaleB)),-lim,lim):0;
                  ok=p==q;
               }
               return pair<bool,bool>{ok,ok&&scaleA==scaleB};
            };
            auto [e8,s8]=quant(127);auto [e4,s4]=quant(7);
            q8+=e8;q8s+=s8;q4+=e4;q4s+=s4;b8+=s8;b4+=s4;
         }
         same+=matches;rows+=matches==width;all8+=b8==width/32;all4+=b4==width/32;
      }
      cout<<D<<','<<variant<<','<<layer<<','<<kind<<','<<n<<','<<width<<','<<rows<<','<<same;
      for(auto block:blocks)cout<<','<<block;
      cout<<','<<q8<<','<<q8s<<','<<q4<<','<<q4s<<','<<all8<<','<<all4<<','<<dot/sqrt(left*right)<<','<<sqrt(mse/left)<<'\n';
      if(variant=="same")assert(rows==n&&q4s==width*n/32&&q8s==q4s);
   }
}
