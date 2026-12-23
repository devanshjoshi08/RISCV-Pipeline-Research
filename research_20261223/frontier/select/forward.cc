#include "proj.hh"
static F norm(const F& x,const F& w,int n){
  F y(n*D);
  for(int i=0;i<n;i++){
    float s=0;
    for(int k=0;k<D;k++){float z=x[i*D+k];s+=z*z;}
    float inv=1.f/sqrtf(s/D+1e-5f);
    for(int k=0;k<D;k++)y[i*D+k]=x[i*D+k]*inv*w[k];
  }
  return y;
}
static void rotary(F& x,int d,const Input& q){
  for(int i=0;i<q.n;i++)for(int k=0;k<A/2;k++){
    float t=q.pos[i]*powf(100000.f,-2.f*k/A);
    float c=cosf(t),s=sinf(t);
    for(int j=0;j<d;j+=A){
      float& l=x[i*d+j+k];float& h=x[i*d+j+k+A/2];
      float lo=l*c-h*s,hi=l*s+h*c;
      l=lo;h=hi;
    }
  }
}
static F attend(F q,F k,const F& v,const Input& x){
    rotary(q,D,x);rotary(k,K,x);
    F y(x.n*D),prob(x.n);
    for(int i=0;i<x.n;i++)for(int h=0;h<D/A;h++){
       int j0=i-x.pos[i],hk=h/(D/K);
       float maxv=-INFINITY;
       for(int j=j0;j<=i;j++){
          float p=0;
          for(int l=0;l<A;l++)p+=q[i*D+h*A+l]*k[j*K+hk*A+l];
          prob[j]=p*0.125f;maxv=max(maxv,prob[j]);
       }
       float z=0;
       for(int j=j0;j<=i;j++){prob[j]=expf(prob[j]-maxv);z+=prob[j];}
       for(int j=j0;j<=i;j++){
         float wt=prob[j]/z;
         for(int l=0;l<A;l++)y[i*D+h*A+l]+=wt*v[j*K+hk*A+l];
       }
    }
    return y;
}
int main(){
    Model m; Input in;int n=in.n;
    auto emb=m.read("model.embed_tokens",V*D);
    F x(n*D);
    for(int i=0;i<n;i++)copy_n(emb.begin()+in.ids[i]*D,D,x.begin()+i*D);
    for(int l=0;l<30;l++){
        string tag="model.layers."+to_string(l)+".";
        auto proj=[&](const F& a,const string& name,int din,int dout){
            return mul(a,m.read(tag+name,din*dout),n,din,dout);
        };
        auto z=norm(x,m.read(tag+"input_layernorm",D),n);
        auto a=attend(proj(z,"self_attn.q_proj",D,D),proj(z,"self_attn.k_proj",D,K),proj(z,"self_attn.v_proj",D,K),in);
        auto t=proj(a,"self_attn.o_proj",D,D);
        for(int i=0;i<n*D;i++)x[i]+=t[i];
        auto y=norm(x,m.read(tag+"post_attention_layernorm",D),n);
        auto gate=proj(y,"mlp.gate_proj",D,M);
        auto up=proj(y,"mlp.up_proj",D,M);
        for(int i=0;i<n*M;i++)gate[i]=gate[i]/(1.f+expf(-gate[i]))*up[i];
        t=proj(gate,"mlp.down_proj",M,D);
        for(int i=0;i<n*D;i++)x[i]+=t[i];
    }
    x=norm(x,m.read("model.norm",D),n);
    for(float z:x)assert(isfinite(z));
    ofstream f("cache/hidden.f32",ios::binary);f.write((char*)x.data(),x.size()*4);assert(f);
    auto logits=mul(x,emb,n,D,V);
    cout<<"series,pos,token,next,best,top_probability,correct_probability,H,margin\n";
    for(int i=0;i<n;i++){
        float* y=logits.data()+i*V;
        int best=max_element(y,y+V)-y;
        double second=-INFINITY,z=0,ey=0;
        for(int u=0;u<V;u++){
           if(u!=best)second=max(second,double(y[u]));
           double p=exp(double(y[u])-y[best]);z+=p;ey+=p*(y[best]-y[u]);
        }
        int next=i+1<n&&in.seq[i+1]==in.seq[i]?in.ids[i+1]:-1;
        double pt=next<0?0:exp(double(y[next])-y[best])/z;
        cout<<in.names[in.seq[i]]<<','<<in.pos[i]<<','<<in.ids[i]<<','<<next<<','<<best<<','<<1/z<<','<<pt<<','<<log(z)+ey/z<<','<<y[best]-second<<'\n';
    }
}
