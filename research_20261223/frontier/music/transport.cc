#include "transport.hh"
#include <memory>
using namespace transport;
constexpr int B=32,T=40;
string tag="run";
struct Archive {
    ifstream f;
    Archive(string suffix):f("work/"+tag+"."+suffix,ios::binary){
        array<int,5> a,w={T,B,H,V,transport::top};f.read((char*)a.data(),20);assert(f&&a==w);
    }
    void read(int t,float*s){f.seekg(20+4L*t*H*V);f.read((char*)s,4*H*V);assert(f);}
};
struct Case {int id,ctx,arm;Tokens y;double us;};
struct Block {
    int t;
    vector<Case> rows;
    Vec data;
    void init(const Ends&m){
        vector<int> ids;ids.reserve(H*rows.size());
        for(auto&k:rows)ids.insert(ids.end(),k.y.begin(),k.y.end());
        data=m.input(ids,t+1);
    }
    void apply(Layer&l,const Vec&allk,const Vec&allv){
        for(int off=0;off<rows.size();off+=128){
            int n=min(128,int(rows.size())-off);
            l.k.resize(n*(t+1)*D);l.v.resize(n*(t+1)*D);
            for(int j=0;j<=t;j++)for(int i=0;i<n;i++){
                int source=j*B+rows[off+i].ctx%B;
                copy_n(allk.begin()+source*D,D,l.k.begin()+(j*n+i)*D);
                copy_n(allv.begin()+source*D,D,l.v.begin()+(j*n+i)*D);
            }
            auto start=data.begin()+off*D;
            Vec x(start,start+n*D);
            l.run(x,n);copy(x.begin(),x.end(),start);
        }
    }
};
int main(int argc,char**argv){
    int tries=argc>1?atoi(argv[1]):16;
    if(argc>2)tag=argv[2];
    transport::top=tag=="k50"?50:0;
    string control=argc>3?argv[3]:"w6";
    int batch=argc>4?atoi(argv[4]):0;
    vector<int> arms=batch?vector<int>{0,1,2,4,7,9,10}:vector<int>{0,1,2,3,4,5,6,7,8};
    const int methods=arms.size();
    const int group=methods+1;
    Reader reader;Ends m(reader);Axes ax;
    Archive ids("ids"),p("p.logits"),q((control=="lag"?"p":control)+".logits");
    vector<int> all(B*T*H);ids.f.read((char*)all.data(),all.size()*4);assert(ids.f);
    Vec prefix;
    for(int t=0;t<39;t++){
        vector<int>x(B*H,V);
        if(t)copy_n(all.begin()+(t-1)*B*H,B*H,x.begin());
        auto h=m.input(x,t);prefix.insert(prefix.end(),h.begin(),h.end());
    }
    auto c=make_unique<Context>();
    Vec a(H*V),b(H*V);
    vector<Block> blocks;
    int failures=0;
    for(int t0:{8,16,24,32}){
        int t=t0+batch%7;
        Block g;g.t=t;
        for(int i=0;i<B;i++){
            int row=t*B+i;
            Tokens y;copy_n(all.begin()+row*H,H,y.begin());
            g.rows.push_back({-1,row,-2,y,0});
        }
        for(int i=0;i<B;i++){
            int row=t*B+i;
            p.read(row,a.data());q.read(row-(control=="lag"?B:0),b.data());c->init(a.data(),b.data(),ax);
            Sampler base(238123+239723*row+1739237*batch);
            for(int z=0;z<tries;z++){
                Tokens x=base.sample(c->q);
                if(base.coin()*c->q.mass(x)<c->p.mass(x))continue;
                int id=row*1024+z;
                failures++;g.rows.push_back({id,row,-1,x,0});
                for(int arm=0;arm<methods;arm++){
                    auto begin=chrono::steady_clock::now();
                    Tokens y=Residual(m,ax,*c,Mode(arms[arm]),x,991833+uint64_t(id)*8151).draw();
                    double us=chrono::duration<double,micro>(chrono::steady_clock::now()-begin).count();
                    g.rows.push_back({id,row,arm,y,us});
                }
            }
        }
        g.init(m);
        blocks.push_back(std::move(g));
    }
    cerr<<"failures "<<failures<<" of "<<B*4*tries<<endl;
    for(int j=0;j<L;j++){
        Layer l(reader,j);l.run(prefix,B);
        Vec allk=std::move(l.k),allv=std::move(l.v);
        l.k.reserve(128*40*D);l.v.reserve(128*40*D);
        for(auto&g:blocks)g.apply(l,allk,allv);
        if(j%6==5)cerr<<"layer "<<j+1<<endl;
    }
    cout<<"id,lane,t,arm,hamming,mask,energy,ind,joint,se,bc,us\n";
    double maxerr=0;int checked=0;
    for(auto&g:blocks){
        auto z=m.scores(Vec(g.data.begin(),g.data.begin()+B*D));
        for(int row=0;row<B;row++){
            p.read((g.t+1)*B+row,a.data());
            for(int j=0;j<H*V;j++)maxerr=max(maxerr,abs(double(a[j])-z[row*H*V+j]));
            checked+=H*V;
        }
        for(int off=B;off<g.rows.size();off+=group*12){
            int n=min(int(g.rows.size())-off,group*12);
            auto yy=m.scores(Vec(g.data.begin()+off*D,g.data.begin()+(off+n)*D));
            for(int i=0;i<n;i+=group){
                auto&rec=g.rows[off+i];
                Law old;old.set(yy.data()+i*H*V);
                constexpr int MC=192;
                Sampler s(982733+uint64_t(rec.id)*272897);array<Tokens,MC> draws;
                for(auto&x:draws)x=s.sample(old);
                for(int j=1;j<group;j++){
                    auto&sub=g.rows[off+i+j];assert(sub.id==rec.id&&sub.arm==j-1);
                    Law fresh;fresh.set(yy.data()+(i+j)*H*V);
                    double ind=1,bc=1,energy=0.;int mask=0;
                    for(int d=0;d<D;d++){
                        double gap=0;
                        for(int h=0;h<H;h++)gap+=m.emb[h][rec.y[h]*D+d]-m.emb[h][sub.y[h]*D+d];
                        energy+=gap*gap;
                    }
                    for(int h=0;h<H;h++){
                        mask|=(rec.y[h]!=sub.y[h])<<h;double o=0,f=0;
                        for(int d=0;d<V;d++){
                            double p=old(h,d),q=fresh(h,d);
                            o+=min(p,q);f+=sqrt(p*q);
                        }
                        ind*=o;bc*=f;
                    }
                    double a=0,b=0;
                    for(auto&x:draws){double v=min(1.,fresh.mass(x)/old.mass(x));a+=v;b+=v*v;}
                    a/=MC;double se=sqrt(max(0.,b/MC-a*a)/(MC-1));
                    cout<<rec.id<<','<<rec.ctx%B<<','<<g.t<<','<<names[arms[j-1]]<<','<<__builtin_popcount(mask)<<','<<mask<<','<<energy<<','<<ind<<','<<a<<','<<se<<','<<bc<<','<<sub.us<<'\n';
                }
            }
        }
    }
    cerr<<"checked "<<checked<<" unchanged targets max_abs "<<maxerr<<endl;
    assert(maxerr<1e-4);
}
