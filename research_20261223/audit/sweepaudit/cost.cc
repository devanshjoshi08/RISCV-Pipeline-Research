#include "../../sweeps/model.hh"
using namespace sweep;
using clk=chrono::steady_clock;
int main(int argc,char**argv){
 vector<Tokens> ids(32*40);Vec p(32*40*H*V);
 ifstream truth("work/run.p.logits",ios::binary),tokens("work/run.ids",ios::binary);
 assert(tokens.seekg(20)&&truth.seekg(20));
 assert(tokens.read((char*)ids.data(),ids.size()*sizeof(Tokens))&&truth.read((char*)p.data(),sizeof(float)*p.size()));
 int seed=argc>1?atoi(argv[1]):91731;
 int reps=argc>2?atoi(argv[2]):3;
 mt19937 order(seed);Model net;
 cout<<"seed,batch,base,rep,idx,width,ns,values,changed,flips,max_abs,mean_abs\n";
 for(int b:{1,4,12}){
  auto input=[&](int a,int n){
   vector<Tokens> x(n*b);
   for(int i=0;i<n;i++)for(int j=0;j<b;j++){
    if(i+a>0)x[b*i+j]=ids[32*(a+i-1)+8+j];else x[b*i+j].fill(V);
   }
   return x;
  };
  net.reset(b);
  auto warm=net.execute(input(0,40),40,vector<int>(b,0));
  for(int i=0;i<40*b;i++){
   auto ref=p.data()+((32*(i/b))+8+i%b)*H*V;
   assert(equal(ref,ref+H*V,warm.data()+i*H*V));
  }
  for(int t:{34,23,8}){
   vector<int> first(b,t);
   for(int rep=0;rep<reps;rep++){
    array<int,4> test{1,2,4,6};shuffle(test.begin(),test.end(),order);
    for(int idx=0;idx<4;idx++){
     int w=test[idx];auto x=input(t,w);
     auto start=clk::now();
     auto out=net.execute(x,w,first);
     auto ns=chrono::duration_cast<chrono::nanoseconds>(clk::now()-start).count();
     size_t changed=0,flips=0;double high=0,sum=0;
     for(int i=0;i<w*b;i++){
      auto y=out.data()+i*H*V;
      const float* ref=p.data()+((32*(t+i/b))+8+i%b)*H*V;
      for(int j=0;j<H*V;j++){
       assert(isfinite(y[j]));double d=abs(double(y[j])-ref[j]);
       changed+=d>0;high=max(high,d);sum+=d;
      }
      for(int h=0;h<H;h++)flips+=(max_element(y+h*V,y+(h+1)*V)-y)!=(max_element(ref+h*V,ref+(h+1)*V)-ref);
     }
     cout<<seed<<","<<b<<","<<t<<","<<rep<<","<<idx<<","<<w<<","<<ns<<","<<out.size()<<","<<changed<<","<<flips<<","<<high<<","<<sum/out.size()<<endl;
    }
   }
  }
 }
}
