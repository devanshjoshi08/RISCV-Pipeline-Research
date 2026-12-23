// Matched one-step diagnostic on MusicGen tensor rows only. No audio.
#include "repair_prelude.tmp"
constexpr int M=8;
struct Mix {
    array<double,4> a{},single{},head{};
    double closest=0,fresh=0;
};
Mix compute(const float*goal,const float*fresh,const array<const float*,M>&old, int n,int top,pc::RNG&r,int closest){
    constexpr int S=H*V;
    vector<double> p(S),cdf(S),newp(S),parts(M*S);
    for(int h=0;h<H;h++){
        int off=h*V;
        prob(goal+off,p.data()+off,top);prob(fresh+off,newp.data()+off,top);
        partial_sum(p.begin()+off,p.begin()+off+V,cdf.begin()+off);cdf[off+V-1]=1.;
        for(int i=0;i<M;i++)prob(old[i]+off,parts.data()+i*S+off,top);
    }
    Mix out;
    for(int j=0;j<n;j++){
        double pr=1.,qq=1.;
        double qi[M],qh[4];fill_n(qi,M,1.);fill_n(qh,4,1.);
        for(int h=0;h<H;h++){
            int o=h*V;
            int v=upper_bound(cdf.begin()+o,cdf.begin()+o+V,r())-cdf.begin();
            assert(v<o+V&&p[v]>0);
            pr*=p[v];qq*=newp[v];
            double s=0;
            for(int i=0;i<M;i++){
                double g=parts[i*S+v];s+=g;qi[i]*=g;
                if((i&(i+1))==0)qh[__builtin_ctz(i+1)]*=s/(i+1);
            }
        }
        assert(pr>0);
        out.closest+=min(1.,qi[closest]/pr)/n;out.fresh+=min(1.,qq/pr)/n;
        double s=0,sa=0;
        for(int i=0;i<M;i++){
            s+=qi[i];sa+=min(1.,qi[i]/pr);
            if((i&(i+1))==0){
                int a=__builtin_ctz(i+1);
                double mi=min(1.,s/((i+1)*pr)),avg=sa/(i+1);
                assert(mi+1.e-12>=avg);
                out.a[a]+=mi/n;out.single[a]+=avg/n;out.head[a]+=min(1.,qh[a]/pr)/n;
            }
        }
    }
    return out;
}
int main(int argc,char**argv){
    assert(argc==6);
    int bit=atoi(argv[1]),top=atoi(argv[2]),seed=atoi(argv[3]),n=atoi(argv[4]),step=atoi(argv[5]);
    string panel=top?"k50":"run";
    File ps(panel+".p.logits",top),qs(panel+".w"+to_string(bit)+".logits",top),ys(panel+".ids",top);
    Reader reader;Ends ends(reader);vector<Layer> net;
    net.reserve(L);for(int i=0;i<L;i++)net.emplace_back(reader,i);
    auto pass=[&](const vector<int>&tokens,int t,bool pop){
        Vec x=ends.input(tokens,t);
        for(auto&l:net){
            assert(int(l.k.size())==t*B*D);l.run(x,B);
            if(pop){l.k.resize(t*B*D);l.v.resize(t*B*D);}
        }
        return ends.scores(x);
    };
    constexpr int S=H*V;
    pc::RNG pick(seed),test(seed+7);
    Vec p(B*S),q(B*S);
    vector<int> y(B*H,V),alts[2][M];
    double weights[B]{};
    auto row=make_unique<pc::Row>();
    cout<<"bits,top,seed,t,lane,policy,weight,m,single,mixture,avghead,nearest8,fresh\n"<<setprecision(12);
    for(int t=0;t<T;t++){
        ps.get(p.data(),p.size());qs.get(q.data(),q.size());
        if(t>=9&&(t-9)%step==0){
            for(int a=0;a<2;a++){
                Vec scores[M];for(int i=0;i<M;i++)scores[i]=pass(alts[a][i],t,true);
                for(int b=0;b<B;b++)if(weights[b]>0){
                    array<const float*,M> ptr{};
                    int best=-1,cost=H+1;
                    for(int i=0;i<M;i++){
                        ptr[i]=scores[i].data()+b*S;
                        int d=0;for(int h=0;h<H;h++)d+=alts[a][i][H*b+h]!=y[H*b+h];
                        if(d<cost){cost=d;best=i;}
                    }
                    auto v=compute(p.data()+b*S,q.data()+b*S,ptr,n,top,test,best);
                    for(int j=0;j<4;j++)
                        cout<<bit<<','<<top<<','<<seed<<','<<t-1<<','<<b<<','<<a<<','<<weights[b]<<','<<(1<<j)<<','<<v.single[j]<<','<<v.a[j]<<','<<v.head[j]<<','<<v.closest<<','<<v.fresh<<'\n';
                }
            }
            cout.flush();
        }
        Vec truth=pass(y,t,false);assert(truth==p);
        ys.get(y.data(),y.size());
        if(t<8||t==T-1||(t-8)%step)continue;
        for(auto&pol:alts)for(auto&sample:pol)sample=y;
        for(int b=0;b<B;b++){
            prepare(*row,p.data()+b*S,q.data()+b*S,y.data()+b*H,top);
            weights[b]=row->ell[1]<0?pc::mass(row->ell[1]):0.;
            if(weights[b])for(int a=0;a<2;a++)for(int i=0;i<M;i++){
                auto x=residual(*row,a==1,pick);
                copy(x.begin(),x.end(),alts[a][i].begin()+b*H);
            }
        }
    }
}
