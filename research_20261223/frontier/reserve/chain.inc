constexpr int depth=4;
struct ChainEntry{int sid,n,step;Proposal d;int u;};
int main(){
 Tree tr;
 ifstream file(D==576?"../reserve/smol.txt":"../reserve/qwen.txt");
 Context c;vector<Context> all;
 while(file>>c.name>>c.id>>c.n){
    c.ids.resize(c.n);
    for(int& id:c.ids){assert(file>>id);assert(id>=0&&id<V);}
    all.push_back(c);
 }
 assert(all.size()==96);
 cout<<setprecision(12)<<"model,domain,id,len,step,token,matches,occurrences,highest,gap,q,entropy,a,acool,target_entropy,greedy\n";
 for(int lo=0;lo<all.size();lo+=16){
    tr.nodes.clear();
    for(int l=0;l<NL;l++){tr.ks[l].clear();tr.vs[l].clear();}
    vector<ChainEntry> probes;
    for(int r=lo;r<lo+16;r++){
       int p=-1;
       for(int t=1;t<=all[r].n;t++){
          p=tr.add(p,all[r].ids[t-1],r,0,false);
          if(t>=64&&t<192&&t%8==0){
             Context w=all[r];w.ids.resize(t);int parent=p;
             for(int j=0;j<depth;j++){
                Proposal d=lookup(w,t+j);probes.push_back({r,t,j,d,parent});
                if(j+1<depth){parent=tr.add(parent,d.tok,r,0,false);w.ids.push_back(d.tok);}
             }
          }
       }
    }
    F x(tr.nodes.size()*D);
    for(int i=0;i<tr.nodes.size();i++)copy_n(tr.w.begin()+tr.nodes[i].tok*D,D,x.begin()+i*D);
    for(int l=0;l<NL;l++)x=tr.layer(l,0,std::move(x));
    x=tr.norm(x,tr.final);
    for(int i=0;i<probes.size();i+=64){
       F z;for(int j=i;j<i+64;j++){int u=probes[j].u;z.insert(z.end(),x.begin()+u*D,x.begin()+(u+1)*D);}
       auto logits=mul(z,tr.w,64,D,V);
       for(int j=0;j<64;j++){
          auto [r,t,s,d,u]=probes[i+j];auto& in=all[r];
          assert(tr.nodes[u].pos==t+s-1);
          auto target=logits.data()+j*V;Distribution p(target);
          cout<<(D==576?"smol":"qwen")<<','<<in.name<<','<<in.id<<','<<t<<','<<s<<','<<d.tok<<','<<d.m<<','<<d.count<<','<<d.high<<','<<d.gap<<','<<d.q<<','<<d.entropy<<','<<p.probability(target,d.tok)<<','<<p.cool(target,d.tok)<<','<<p.entropy<<','<<(d.tok==p.top)<<'\n';
       }
    }
    cout.flush();
 }
}
