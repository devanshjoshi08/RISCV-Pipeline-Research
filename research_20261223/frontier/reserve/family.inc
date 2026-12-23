#include <iomanip>
struct Context{string name;int id,n;vector<int> ids;};
struct Proposal{int tok,m,count,high,gap;double q,entropy;};
Proposal lookup(const Context& c,int t){
 for(int m=min(t-1,16);m>=0;m--){
    map<int,pair<int,int>> bucket;
    int count=0;
    for(int j=m;j<t;j++){
       if(equal(c.ids.begin()+t-m,c.ids.begin()+t,c.ids.begin()+j-m)){
          auto& a=bucket[c.ids[j]];a.first++;a.second=j;count++;
       }
    }
    if(!count)continue;
    pair<int,int> best{0,0};int token=-1;double entropy=0;
    for(auto [x,a]:bucket){
       if(a>best){token=x;best=a;}
       double px=double(a.first)/count;entropy-=px*log(px);
    }
    return{token,m,count,best.first,t-best.second,double(best.first)/count,entropy};
 }
 abort();
}
struct Distribution{
 int top,rank;double entropy,z,sz;
 Distribution(float* scores){
   top=max_element(scores,scores+V)-scores;
   double m=scores[top],e=0;
   z=sz=0;
   for(int j=0;j<V;j++){
      double d=double(scores[j])-m,x=exp(d);z+=x;sz+=exp(d/.7);e+=x*d;
   }
   entropy=log(z)-e/z;
 }
 double probability(float* x,int i){return exp(double(x[i])-x[top])/z;}
 double cool(float* x,int i){return exp((double(x[i])-x[top])/.7)/sz;}
};
int main(){
 Tree tr;
 ifstream file(D==576?"../reserve/smol.txt":"../reserve/qwen.txt");
 Context c; vector<Context> all;
 while(file>>c.name>>c.id>>c.n){
    c.ids.resize(c.n);
    for(int& id:c.ids){assert(file>>id);assert(id>=0&&id<V);}
    all.push_back(c);
 }
 assert(all.size()==96);
 cout<<setprecision(12)<<"model,domain,id,len,source,token,t,true_top,matches,occurrences,highest,gap,q,entropy,a,acool,target_entropy,greedy\n";
 for(int lo=0;lo<all.size();lo+=16){
    tr.nodes.clear();
    for(int l=0;l<NL;l++){tr.ks[l].clear();tr.vs[l].clear();}
    vector<int> probes;
    for(int r=lo;r<lo+16;r++){
       int p=-1;
       for(int t=1;t<=all[r].n;t++){
          p=tr.add(p,all[r].ids[t-1],r,0,false);
          if(t>=64&&t<192&&t%8==0)probes.push_back(p);
       }
    }
    F x(tr.nodes.size()*D);
    for(int i=0;i<tr.nodes.size();i++)copy_n(tr.w.begin()+tr.nodes[i].tok*D,D,x.begin()+i*D);
    vector<F> states;
    for(int l=0;l<NL;l++){
       x=tr.layer(l,0,std::move(x));
       if(l+1==NL||l+1==NL-1||l+1==NL-5){
          F selected;for(int u:probes)selected.insert(selected.end(),x.begin()+u*D,x.begin()+(u+1)*D);
          states.push_back(tr.norm(selected,tr.final));
       }
    }
    for(int i=0;i<probes.size();i+=64){
       vector<F> zz;
       for(auto& s:states){
          F z(s.begin()+i*D,s.begin()+(i+64)*D);
          zz.push_back(mul(z,tr.w,64,D,V));
       }
       for(int j=0;j<64;j++){
          auto& node=tr.nodes[probes[i+j]];auto& in=all[node.owner];int t=node.pos+1;
          auto target=zz[2].data()+j*V;Distribution p(target);
          for(int k=-1;k<2;k++){
             Proposal d;
             if(k<0)d=lookup(in,t);
             else{
                auto logits=zz[k].data()+j*V;Distribution q(logits);
                d={q.top,0,0,0,0,q.probability(logits,q.top),q.entropy};
             }
             cout<<(D==576?"smol":"qwen")<<','<<in.name<<','<<in.id<<','<<t<<','<<(k<0?"lookup":k?"late":"early")<<','<<d.tok<<','<<in.ids[t]<<','<<p.top<<','<<d.m<<','<<d.count<<','<<d.high<<','<<d.gap<<','<<d.q<<','<<d.entropy<<','<<p.probability(target,d.tok)<<','<<p.cool(target,d.tok)<<','<<p.entropy<<','<<(d.tok==p.top)<<'\n';
          }
       }
    }
    cout.flush();
 }
}
