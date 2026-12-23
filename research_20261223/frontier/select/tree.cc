#include "proj.hh"
constexpr int NL=D==576?30:24,EXIT=D==576?25:19;
static float narrow(float x){uint32_t u=bit_cast<uint32_t>(x);return bit_cast<float>((u+32767+((u>>16)&1))&0xffff0000u);}
struct Node {
 int parent,tok,pos,owner,local;
 double draft;
};
struct Tree {
 Model m; Input prompts;
 F w=m.read("model.embed_tokens",V*D),final=m.read("model.norm",D);
 vector<Node> nodes;
 array<F,NL> ks,vs;
 F mid;
 vector<vector<int>> ids;
 int add(int p,int tok,int tree,double cumulative,bool edge){
    int i=nodes.size();
    Node a{p,tok,p<0?0:nodes[p].pos+1,tree,edge?int(ids[tree].size()):-1,cumulative};
    nodes.push_back(a);if(edge)ids[tree].push_back(i);return i;
 }
 F norm(const F& x,const F& weight){
    F y=x;
    for(int p=0;p<x.size();p+=D){
       float v=0;for(int j=0;j<D;j++)v+=x[p+j]*x[p+j];
       float a=1.f/sqrtf(v/D+(D==576?1e-5f:1e-6f));
       for(int j=0;j<D;j++)y[p+j]=x[p+j]*a*weight[j];
    }
    return y;
 }
 void rotate(F& a,int base,int d){
    for(int i=0;i<a.size()/d;i++)for(int k=0;k<A/2;k++){
       float theta=nodes[base+i].pos*powf(D==576?1e5f:1e6f,-2.f*k/A);
       float c=cosf(theta),s=sinf(theta);
       for(int h=0;h<d;h+=A){
           float& x=a[i*d+h+k];float& y=a[i*d+h+k+A/2];float l=x*c-y*s,r=x*s+y*c;x=l;y=r;
       }
    }
 }
 F layer(int l,int base,F x){
    int n=x.size()/D;
    string pre="model.layers."+to_string(l)+".";
    auto project=[&](const F& a,string op,int din,int dout){
       F b=mul(a,m.read(pre+op,din*dout),n,din,dout);
       if(D==896&&(op=="self_attn.q_proj"||op=="self_attn.k_proj"||op=="self_attn.v_proj")){
           auto bias=m.read(pre+op+".bias",dout);
           for(int i=0;i<n;i++)for(int k=0;k<dout;k++)b[i*dout+k]+=bias[k];
       }
       return b;
    };
    auto z=norm(x,m.read(pre+"input_layernorm",D));
    auto q=project(z,"self_attn.q_proj",D,D),k=project(z,"self_attn.k_proj",D,K),v=project(z,"self_attn.v_proj",D,K);
    rotate(q,base,D);rotate(k,base,K);
    assert(ks[l].size()==base*K&&vs[l].size()==base*K);
    ks[l].insert(ks[l].end(),k.begin(),k.end());vs[l].insert(vs[l].end(),v.begin(),v.end());
    F out(n*D);
    for(int i=0;i<n;i++){
      vector<int> chain;
      for(int j=i+base;j>=0;j=nodes[j].parent)chain.push_back(j);
      reverse(chain.begin(),chain.end());
      assert(chain.size()==nodes[i+base].pos+1);
      F score(chain.size());
      for(int h=0;h<D/A;h++){
         int kh=h/(D/K);
         float mx=-INFINITY;
         for(int r=0;r<chain.size();r++){
            int a=chain[r];float p=0;
            for(int j=0;j<A;j++)p+=q[i*D+h*A+j]*ks[l][a*K+kh*A+j];
            score[r]=p*.125f;mx=max(mx,score[r]);
         }
         float norm=0;for(float& t:score){t=expf(t-mx);norm+=t;}
         for(int r=0;r<chain.size();r++){
            int a=chain[r];float wt=score[r]/norm;
            for(int j=0;j<A;j++)out[i*D+h*A+j]+=wt*vs[l][a*K+kh*A+j];
         }
      }
    }
    auto o=project(out,"self_attn.o_proj",D,D);
    for(int j=0;j<n*D;j++)x[j]+=o[j];
    z=norm(x,m.read(pre+"post_attention_layernorm",D));
    auto g=project(z,"mlp.gate_proj",D,M),u=project(z,"mlp.up_proj",D,M);
    for(int j=0;j<n*M;j++)g[j]=g[j]/(1.f+expf(-g[j]))*u[j];
    auto down=project(g,"mlp.down_proj",M,D);
    for(int j=0;j<n*D;j++)x[j]+=down[j];
    return x;
 }
 void partial(){
    int base=mid.size()/D,n=nodes.size()-base;
    F h(n*D);
    for(int i=0;i<n;i++)copy_n(w.begin()+nodes[base+i].tok*D,D,h.begin()+i*D);
    for(int l=0;l<EXIT;l++)h=layer(l,base,move(h));
    mid.insert(mid.end(),h.begin(),h.end());
 }
 void run(bool beam){
    vector<pair<int,int>> ctx;
    vector<vector<int>> wave;
    int offset=0;
    for(int s=0;s<prompts.names.size();s++){
        for(int len:{12,24}){
            int parent=-1,id=ctx.size();
            ctx.push_back({s,len});ids.emplace_back();
            for(int j=0;j<len;j++){
                assert(prompts.seq[offset+j]==s);
                parent=add(parent,prompts.ids[offset+j],id,0,j==len-1);
            }
            wave.push_back({parent});
        }
        while(offset<prompts.n&&prompts.seq[offset]==s)offset++;
    }
    partial();
    vector<int> widths=beam?vector<int>{4,6,6,6,4,2,2}:vector<int>{2,4,8,16,32};
    for(int width:widths){
        F x;
        for(auto& v:wave)for(int i:v)x.insert(x.end(),mid.begin()+i*D,mid.begin()+(i+1)*D);
        auto logits=mul(norm(x,final),w,x.size()/D,D,V);
        int p=0;
        for(int sid=0;sid<ctx.size();sid++){
            vector<tuple<double,int,int>> proposal;
            for(int u:wave[sid]){
                const float* a=logits.data()+p++*V;
                vector<int> order(V);
                iota(order.begin(),order.end(),0);
                int cap=beam?width:2;
                partial_sort(order.begin(),order.begin()+cap,order.end(),[&](int i,int j){return a[i]==a[j]?i<j:a[i]>a[j];});
                double sum=0;for(int j=0;j<V;j++)sum+=exp(double(a[j])-a[order[0]]);
                double logz=log(sum)+a[order[0]];
                for(int j=0;j<cap;j++){
                   int token=order[j];proposal.push_back({logz-a[token]-nodes[u].draft,u,token});
                }
            }
            stable_sort(proposal.begin(),proposal.end());assert(proposal.size()>=width);
            wave[sid].clear();
            for(int j=0;j<width;j++){
               auto [score,par,tok]=proposal[j];
               wave[sid].push_back(add(par,tok,sid,-score,true));
            }
        }
        partial();
    }
    auto h=move(mid);
    for(int l=EXIT;l<NL;l++)h=layer(l,0,move(h));
    h=norm(h,final);
    F reference(prompts.n*D);ifstream src(D==576?"cache/hidden.f32":"cache/q.hidden.f32",ios::binary);
    assert(src.read((char*)reference.data(),reference.size()*4));
    auto path=string("cache/")+(D==576?"smol.":"qwen.")+(beam?"beam":"binary")+".tree";
    ofstream f(path,ios::binary);auto put=[&](int32_t v){f.write((char*)&v,4);};
    put(ctx.size());put(ids[0].size());put(D);put(V);
    for(int i=0;i<ctx.size();i++){
       assert(ids[i].size()==ids[0].size());
       auto [s,len]=ctx[i];put(s);put(len);
       int j=0;while(prompts.seq[j]!=s||prompts.pos[j]!=len-1)j++;
       double diff=0,total=0;
       for(int k=0;k<D;k++){double v=h[ids[i][0]*D+k],d=v-reference[j*D+k];diff+=d*d;total+=v*v;}
       cerr<<path<<" "<<i<<" root relative "<<sqrt(diff/total)<<"\n";
       assert(sqrt(diff/total)<.005);
       for(int u:ids[i]){
          int p=nodes[u].parent;put(nodes[u].local==0?-1:nodes[p].local);put(nodes[u].tok);
          for(int k=0;k<D;k++){float v=narrow(h[u*D+k]);f.write((char*)&v,4);}
       }
    }
    assert(f);
 }
};
int main(int argc,char**argv){
 Tree tr;tr.run(argc>1&&string(argv[1])=="beam");
}
