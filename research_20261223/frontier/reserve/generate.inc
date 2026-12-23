#include <random>
constexpr int steps=64,prefix=96;
static double open_uniform(mt19937_64& rng){return (double(rng()>>12)+.5)*0x1p-52;}
int main(int argc,char**argv){
 Tree tr;
 ifstream file(D==576?"../reserve/smol.txt":"../reserve/qwen.txt");
 Context c;vector<Context> all;
 while(file>>c.name>>c.id>>c.n){
    c.ids.resize(c.n);
    for(int& id:c.ids){assert(file>>id);assert(id>=0&&id<V);}
    c.ids.resize(prefix);all.push_back(c);
 }
 int count=all.size();assert(count==96);
 vector<int> parent(count,-1);
 vector<mt19937_64> rng;
 for(int i=0;i<count;i++){
    rng.emplace_back(39701381+2639*i);
    for(int tok:all[i].ids)parent[i]=tr.add(parent[i],tok,i,0,false);
 }
 int base=0;
 double temp=argc>1?stod(argv[1]):1.;
 cout<<setprecision(17)<<"model,domain,id,len,token,out,matches,occurrences,highest,gap,q,entropy,u,a,accepted\n";
 for(int j=0;j<steps;j++){
    int stop=tr.nodes.size();F x((stop-base)*D);
    for(int i=base;i<stop;i++)copy_n(tr.w.begin()+tr.nodes[i].tok*D,D,x.begin()+(i-base)*D);
    for(int l=0;l<NL;l++)x=tr.layer(l,base,std::move(x));
    F states;
    for(int p:parent)states.insert(states.end(),x.begin()+(p-base)*D,x.begin()+(p-base+1)*D);
    auto z=mul(tr.norm(states,tr.final),tr.w,count,D,V);
    for(int i=0;i<count;i++){
       auto& in=all[i];auto d=lookup(in,prefix+j);
       auto a=z.data()+i*V;
       double u=open_uniform(rng[i]),r=open_uniform(rng[i]);
       double m=*max_element(a,a+V);
       vector<double> q(V);double total=0;
       for(int t=0;t<V;t++){q[t]=exp((double(a[t])-m)/temp);if(t!=d.tok)total+=q[t];}
       double p=q[d.tok]/(total+q[d.tok]);
       int output=d.tok;
       if(u>=p){
          double target=r*total,run=0;
          for(int t=0;t<V;t++)if(t!=d.tok){run+=q[t];if(target<run){output=t;break;}}
          assert(output!=d.tok);
       }
       cout<<(D==576?"smol":"qwen")<<','<<in.name<<','<<in.id<<','<<prefix+j<<','<<d.tok<<','<<output<<','<<d.m<<','<<d.count<<','<<d.high<<','<<d.gap<<','<<d.q<<','<<d.entropy<<','<<u<<','<<p<<','<<(u<p)<<'\n';
       in.ids.push_back(output);parent[i]=tr.add(parent[i],output,i,0,false);
    }
    base=stop;cout.flush();
 }
}
