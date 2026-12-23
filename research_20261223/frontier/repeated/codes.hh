struct Pair {string name;int a,b,n;};
static vector<Pair> panel;
static void roundBF(F& x){for(float &v:x)v=narrow(v);}
static void observe(int,string,const F&,int){}
static int wbits,abits;
static string prefix(){return string("../repeated/work/")+(D==576?"smol":"qwen");}
static int signedDigits(int x){
  int n=0;x=abs(x);
  while(x){if(x&1){n++;x+=((x&3)==3)?1:-1;}x>>=1;}
  return n;
}
static F code(F& x,int width,int bits){
   int n=x.size()/width,lim=(1<<(bits-1))-1;
   F scale(n);
   for(int i=0;i<n;i++){
      float mx=0;for(int k=0;k<width;k++)mx=max(mx,abs(x[i*width+k]));
      float a=narrow(mx/lim);scale[i]=a;
      for(int k=0;k<width;k++)x[i*width+k]=a?clamp(roundf(x[i*width+k]/a),float(-lim),float(lim)):0;
   }
   return scale;
}
struct Work {
 long nonzero=0,ones=0,digits=0,pairs=0,quads=0,octs=0,blocks=0;
 Work& operator+=(const Work& b){
    nonzero+=b.nonzero;ones+=b.ones;digits+=b.digits;
    pairs+=b.pairs;quads+=b.quads;octs+=b.octs;blocks+=b.blocks;return *this;
 }
 void add(int v,int k,unsigned& bits){
    nonzero+=v!=0;ones+=abs(v)==1;digits+=signedDigits(v);bits=(bits<<1)|(v!=0);
    if(k%2==1)pairs+=bool(bits&3);
    if(k%4==3)quads+=bool(bits&15);
    if(k%8==7)octs+=bool(bits&255);
    if(k%32==31)blocks+=bool(bits);
 }
 void print(){cout<<','<<nonzero<<','<<ones<<','<<digits<<','<<pairs<<','<<quads<<','<<octs<<','<<blocks;}
};
static void cost(int l,const F& a,int width,int out,string op){
 for(auto& [kind,j,k,n]:panel){
    Work first,second,delta;long same=0;
    for(int t=0;t<n;t++){
       unsigned x=0,y=0,z=0;int matches=0;
       for(int i=0;i<width;i++){
          int u=a[(t+j)*width+i],v=a[(t+k)*width+i];matches+=u==v;
          first.add(u,i,x);second.add(v,i,y);delta.add(v-u,i,z);
       }
       same+=matches==width;
    }
    if(kind=="same")assert(same==n);
    cout<<D<<','<<wbits<<','<<abits<<','<<kind<<','<<l<<','<<op<<','<<n<<','<<width<<','<<out<<','<<same;
    first.print();second.print();delta.print();cout<<'\n';
 }
}
static F imul(int l,F x,F w,int n,int width,int out,string op){
   if(!abits)return mul(x,w,n,width,out);
   auto ax=code(x,width,abits);auto aw=code(w,width,wbits);cost(l,x,width,out,op);
   // Each FP32 partial is an exact integer. Sum partials in INT32.
   int bound=((1<<(wbits-1))-1)*((1<<(abits-1))-1);
   int tile=bound*width<(1<<24)?width:1024;
   assert(bound*width<INT_MAX&&bound*tile<(1<<24));
   F y(n*out);vector<int32_t> sum(n*out);
   for(int j=0;j<width;j+=tile){
      cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,out,min(tile,width-j),1,x.data()+j,width,w.data()+j,width,0,y.data(),out);
      for(int k=0;k<n*out;k++)sum[k]+=int32_t(y[k]);
   }
   for(int i=0;i<n;i++)for(int k=0;k<out;k++)y[i*out+k]=float(sum[i*out+k])*ax[i]*aw[k];
   return y;
}
