#include "../select/proj.hh"
#include <memory>
#include <iomanip>
constexpr int R=256, Width=32, H=1536;
struct Source {
 int d,v,n,l;
 string key;
 F hidden[3],w;
 Source(string tag):key(tag){
   ifstream f("work/"+key+".h",ios::binary);
   auto get=[&](){int32_t x;assert(f.read((char*)&x,4));return x;};
   d=get();v=get();n=get();l=get();assert(n==H);
   for(auto& x:hidden)x.resize(d*n);
   for(int i=0;i<n;i+=256)for(auto& x:hidden)assert(f.read((char*)&x[i*d],4*256*d));
   assert(f.peek()==EOF);
   bool q=tag=="qwen",large=tag=="smol360";
   ifstream tsv(q?"../select/cache/q.weights.tsv":large?"work/360.tsv":"../select/cache/weights.tsv");
   ifstream g(q?"../../scratch/traces/frontier_select/qwen.safetensors":large?"../../scratch/traces/frontier_select/smol360.safetensors":"../select/cache/model.safetensors",ios::binary);
   string k;long a,count;
   while(tsv>>k>>a>>count)if(k=="model.embed_tokens.weight"){
      assert(count==d*v);
      vector<uint16_t> words(count);
      g.seekg(a);assert(g.read((char*)words.data(),count*2));w.resize(count);
      for(int j=0;j<count;j++)w[j]=bit_cast<float>(uint32_t(words[j])<<16);
      break;
   }
   assert(!w.empty());
 }
 F project(int start,int idx){
   const float* begin=hidden[idx].data()+start*d;
   return mul(F(begin,begin+d*Width),w,Width,d,v);
 }
};
struct Scores{
 vector<double> p,cdf;
 double entropy=0;
 Scores(float* a,int n,double t):p(n),cdf(n){
   double mx=*max_element(a,a+n),sum=0;
   for(int i=0;i<n;i++){
      double x=(a[i]-mx)/t;p[i]=exp(x);sum+=p[i];entropy-=x*p[i];cdf[i]=sum;
   }
   entropy=log(sum)+entropy/sum;
   for(auto& x:p)x/=sum;
 }
 int sample(double u){return min(int(cdf.size())-1,int(upper_bound(cdf.begin(),cdf.end(),u*cdf.back())-cdf.begin()));}
};
int main(int argc,char**argv){
 string family=argv[1],mode=argv[2];long seed=stol(argv[3]);
 bool direct=mode=="direct";string name=family+"_"+mode;
 Source target(family);unique_ptr<Source> draft;
 if(direct)draft=make_unique<Source>("smol");
 if(draft)assert(draft->v==target.v);
 int size=target.v;
 ofstream table(name+".csv"),ratios("work/"+name+".ratios",ios::binary);
 ofstream raw("work/"+name+".logits",ios::binary);
 auto put=[&](int32_t x){raw.write((char*)&x,4);};put(48);put(size);
 table<<setprecision(15)<<"row,domain,id,len,T,Qentropy,Pentropy,accept,klpq,klqp,bc";
 for(int k=0;k<4;k++)table<<",x"<<k<<",p"<<k<<",q"<<k;
 table<<'\n';
 for(int i=0;i<H;i+=Width){
   auto pp=target.project(i,2),qq=direct?draft->project(i,2):target.project(i,mode=="late"?1:0);
   for(int j=0;j<Width;j++){
     int idx=i+j,id=idx/16%32,len=64+idx%16*8;
     string domain=array<string,3>{"cpp","json","text"}[idx/512];
     float* a=pp.data()+j*size;float* b=qq.data()+j*size;
     if(len==96&&id<16){put(idx);raw.write((char*)a,size*4);raw.write((char*)b,size*4);}
     for(double t:{1.,.7}){
       Scores p(a,size,t),q(b,size,t);double accept=0,klpq=0,klqp=0,bc=0;
       for(int k=0;k<size;k++){
          double px=p.p[k],qx=q.p[k];
          assert(px>0&&qx>0);
          accept+=min(px,qx);double gap=log(px/qx);klpq+=px*gap;klqp-=qx*gap;bc+=sqrt(px*qx);
       }
       table<<idx<<','<<domain<<','<<id<<','<<len<<','<<t<<','<<q.entropy<<','<<p.entropy<<','<<accept<<','<<klpq<<','<<klqp<<','<<bc;
       mt19937_64 rng(seed*10000000L+idx);
       double logs[R];
       for(int k=0;k<R;k++){
          double u=(double(rng()>>12)+.5)*0x1p-52;
          int x=q.sample(u);logs[k]=log(p.p[x]/q.p[x]);
          if(k<4)table<<','<<x<<','<<p.p[x]<<','<<q.p[x];
       }
       ratios.write((char*)logs,sizeof(logs));
       table<<'\n';
     }
   }
   table.flush();
 }
 assert(table&&ratios&&raw);
}
