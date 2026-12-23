#include "../frontier/music/decoder.hh"
#include "product.hh"
#include <iomanip>
#include <memory>
using pc::Tokens;
constexpr int B=32,T=40;
static_assert(H==pc::B&&V==pc::V);
struct File{
    ifstream f;
    File(string s,int k):f("work/"+s,ios::binary){
        int a[5];get(a,5);
        assert(a[0]==T&&a[1]==B&&a[2]==H&&a[3]==V&&a[4]==k);
    }
    template<class R>void get(R*v,int n){assert(f.read((char*)v,n*sizeof(R)));}
};
void prob(const float*x,double*p,int k){
    float cut=-INFINITY,m=*max_element(x,x+V);
    if(k){array<float,V>a;copy_n(x,V,a.begin());nth_element(a.begin(),a.end()-k,a.end());cut=a[V-k];}
    double total=0.;
    for(int i=0;i<V;i++)total+=(p[i]=x[i]<cut?0:exp(double(x[i])-m));
    for(int i=0;i<V;i++)p[i]/=total;
}
void prepare(pc::Row&r,const float*p,const float*q,const int*y,int k){
    for(int i=0;i<H;i++){
        auto&z=r.heads[i];
        prob(p+V*i,z.q.data(),k);prob(q+V*i,z.p.data(),k); // reversed
        z.x=y[i];assert(z.q[z.x]>0);
        z.logratio=log(z.p[z.x]/z.q[z.x]);double t=0,w=0;
        for(int j=0;j<V;j++){
            z.cdf[j]=(t+=z.p[j]);
            z.plus[j]=(w+=max(0.,z.p[j]-z.q[j]));
        }
    }
    r.finish();
}
Tokens residual(const pc::Row&r,bool tree,pc::RNG&rng){
    assert(r.ell[1]<0);
    Tokens t=r.x;pc::Count c;
    if(tree){
        Tokens w{};
        auto ans=pc::correct<true,false>(r,w,rng,c);
        for(int i=0;i<H;i++)if(ans.mask&(1u<<i))t[i]=w[i];
        assert(t!=r.x&&ans.ratio>0);return t;
    }
    for(;;){
        double ratio=0.;
        for(int i=0;i<H;i++){
            const auto&h=r.heads[i];
            int v=h.sample<true>(false,rng,c);t[i]=v;ratio+=log(h.p[v]/h.q[v]);
        }
        if(ratio>0&&rng()<pc::mass(-ratio)){assert(t!=r.x);return t;}
    }
}
struct Estimate{double independent,joint,se,bc;};
Estimate overlap(const float*p,const float*q,pc::RNG&r,int k,int n){
    double bc=1,ind=1;
    vector<double>ell(n);
    for(int h=0;h<H;h++){
        array<double,V>a,b,c,ratio;
        prob(p+h*V,a.data(),k);prob(q+h*V,b.data(),k);
        double sum=0,common=0;
        for(int j=0;j<V;j++){
            double v=sqrt(a[j]*b[j]);c[j]=(sum+=v);
            common+=min(a[j],b[j]);ratio[j]=v>0?log(a[j]/b[j]):0.;
        }
        if(!sum)return {0,0,0,0};
        ind*=common;bc*=sum;
        for(auto&x:ell){int j=upper_bound(c.begin(),c.end(),r()*sum)-c.begin();assert(j<V);x+=ratio[j];}
    }
    double total=0,sq=0;
    for(double x:ell){double v=bc*exp(-.5*abs(x));total+=v;sq+=v*v;}
    return {ind,total/n,sqrt(max(0.,sq-total*total/n)/(n*(n-1))),bc};
}
int main(int argc,char**argv){
    assert(argc==5);
    int bit=atoi(argv[1]),top=atoi(argv[2]),seed=atoi(argv[3]),n=atoi(argv[4]);
    string panel=top?"k50":"run";
    File ps(panel+".p.logits",top),qs(panel+".w"+to_string(bit)+".logits",top),ys(panel+".ids",top);
    Reader reader;Ends ends(reader);vector<Layer> network;
    network.reserve(L);for(int i=0;i<L;i++)network.emplace_back(reader,i);
    auto pass=[&](const vector<int>&tokens,int t,bool pop){
        Vec x=ends.input(tokens,t);
        for(auto&l:network){
            assert(int(l.k.size())==t*B*D);l.run(x,B);
            if(pop){l.k.resize(t*B*D);l.v.resize(t*B*D);}
        }
        return ends.scores(x);
    };
    pc::RNG pick(seed),test(seed+71);
    const int S=H*V;
    Vec p(B*S),q(B*S),prior;
    vector<int> y(B*H,V),old,alt[2];double weight[B]{};
    auto r=make_unique<pc::Row>();
    cout<<"bits,top,seed,t,lane,policy,weight,mask,hamming,ind,joint,se,bc\n"<<setprecision(12);
    for(int t=0;t<T;t++){
        ps.get(p.data(),p.size());qs.get(q.data(),q.size());
        if(t>=9){
            for(int a=0;a<=2;a++){
                auto scores=a<2?pass(alt[a],t,true):prior;
                for(int b=0;b<B;b++)if(weight[b]>0){
                    auto v=overlap(p.data()+b*S,scores.data()+b*S,test,top,n);
                    unsigned mask=0;
                    if(a<2)for(int j=0;j<H;j++)if(alt[a][H*b+j]!=y[H*b+j])mask|=1u<<j;
                    cout<<bit<<','<<top<<','<<seed<<','<<t-1<<','<<b<<','<<a<<','<<weight[b]<<','<<mask<<','<<__builtin_popcount(mask)<<','<<v.independent<<','<<v.joint<<','<<v.se<<','<<v.bc<<'\n';
                }
            }
        }
        auto truth=pass(y,t,false);
        assert(truth==p);
        ys.get(y.data(),y.size());prior=p;
        if(t<8||t==T-1)continue;
        alt[0]=alt[1]=y;
        for(int b=0;b<B;b++){
            prepare(*r,p.data()+b*S,q.data()+b*S,y.data()+b*H,top);
            weight[b]=r->ell[1]<0?pc::mass(r->ell[1]):0.;
            if(weight[b]>0)for(int a=0;a<2;a++){
                auto x=residual(*r,a==1,pick);
                copy(x.begin(),x.end(),alt[a].begin()+b*H);
            }
        }
        cout.flush();
    }
    assert(ps.f.peek()==EOF&&qs.f.peek()==EOF&&ys.f.peek()==EOF);
}
