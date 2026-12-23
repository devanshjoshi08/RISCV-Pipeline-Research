#include "model.hh"
#include "../sweeps/policy.hh"
using namespace sweep;
template<class T>void save(ofstream&f,const vector<T>&x){assert(f.write((const char*)x.data(),x.size()*sizeof(T)));}
int main(int argc,char**argv){
    assert(argc==4);int b=atoi(argv[1]),T=atoi(argv[2]),top=atoi(argv[3]);
    Model m;vector<int>id(b),base(b);
    for(int j=0;j<b;j++)id[j]=j;
    assert(b>=2&&b<=24&&T>=16&&T<=120&&(top==0||top==50));
    string tag=to_string(top);
    ofstream out("reference-"+tag+".bin",ios::binary),file("history-"+tag+".bin",ios::binary);
    save(out,vector<int>{b,T,H,V});save(file,vector<int>{b,T,H,V});
    m.reset(id);
    Tokens pad;pad.fill(BOS);
    vector<Tokens>x(b,pad);
    vector<RNG>rng;for(int j=0;j<b;j++)rng.emplace_back(112809+11993777*j);
    Dist dist;
    for(int t=0;t<T;t++){
        fill(base.begin(),base.end(),t);
        auto a=m.execute(x,1,base);save(out,x);save(out,a);
        vector<uint64_t> sig(b);
        double entropy=0;
        for(int j=0;j<b;j++){
            auto y=a.data()+j*H*V;sig[j]=digest(y);probs(y,dist,top);
            x[j]=draw(dist,rng[j],Fresh,0);
            for(int h=t+1;h<H;h++)x[j][h]=BOS;
            for(double p:dist)if(p>0)entropy-=p*log2(p);
        }
        save(file,x);save(file,sig);
        cout<<t<<','<<entropy/b/H<<','<<x[0][0]<<','<<sig[0]<<endl;
    }
}
