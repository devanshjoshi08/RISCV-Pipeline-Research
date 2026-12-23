#include "decoder.hh"
constexpr int T=40,B=32;
int sample(const float*s,mt19937_64&r,int top) {
    float m=*max_element(s,s+V),c=-INFINITY;
    assert(isfinite(m));
    if(top){array<float,V> v;copy(s,s+V,v.begin());nth_element(v.begin(),v.begin()+top-1,v.end(),greater<float>());c=v[top-1];}
    double p[V],den=0;
    for(int i=0;i<V;i++)den+=(p[i]=s[i]>=c?exp(double(s[i])-m):0);
    double u=ldexp(double(r()>>12)+.5,-52)*den;
    for(int i=0;i<V;i++)if((u-=p[i])<=0)return i;
    abort();
}
struct File {
    ofstream f;
    File(string path,int top):f(path,ios::binary){
        int header[]={T,B,H,V,top};
        f.write((char*)header,sizeof(header));assert(f);
    }
    template<class U> void append(const vector<U>&x){f.write((const char*)x.data(),x.size()*sizeof(U));f.flush();assert(f);}
};
int main(int argc,char**argv){
    string tag="work/"+string(argc>1?argv[1]:"run");
    int top=argc>2?atoi(argv[2]):0;
    int seed=argc>3?atoi(argv[3]):48117;
    int drawbits=argc>4?atoi(argv[4]):0;
    vector<int> warm(8*B*H);
    if(drawbits){
        ifstream f("work/run.ids",ios::binary);f.seekg(20);f.read((char*)warm.data(),warm.size()*4);assert(f&&top==0);
    }
    Reader reader; Ends m(reader);
    auto t0=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
    Vec input,late,early,base;
    {
        vector<Layer> net;net.reserve(L);
        for(int j=0;j<L;j++)net.emplace_back(reader,j,drawbits);
        File p(tag+(drawbits?".q.logits":".p.logits"),top), out(tag+".ids",top);
        vector<int> ids(B*H,V);
        vector<mt19937_64> rng;
        for(int i=0;i<B;i++)rng.emplace_back(seed+i*1178189);
        for(int t=0;t<T;t++){
            auto x=m.input(ids,t);
            input.insert(input.end(),x.begin(),x.end());
            for(int j=0;j<L;j++){
                net[j].run(x,B);
                if(j==19)early.insert(early.end(),x.begin(),x.end());
                if(j==22)late.insert(late.end(),x.begin(),x.end());
            }
            auto y=m.scores(x);
            base.insert(base.end(),y.begin(),y.end());
            for(int i=0;i<B*H;i++)ids[i]=t<(i%H)/2?V:sample(y.data()+i*V,rng[i/H],top);
            if(drawbits&&t<8)copy_n(warm.data()+t*B*H,B*H,ids.begin());
            p.append(y);out.append(ids);
            if(t%8==7)cerr<<elapsed()<<" target "<<t+1<<endl;
        }
    }
    if(drawbits){
        Vec x=input;
        for(int j=0;j<L;j++)Layer(reader,j,0).run(x,B);
        File(tag+".p.logits",top).append(m.scores(x));
        cerr<<elapsed()<<" teacher forced p"<<endl;
        return 0;
    }
    File(tag+".late.logits",top).append(m.scores(late));
    File(tag+".early.logits",top).append(m.scores(early));
    cerr<<elapsed()<<" exits"<<endl;
    for(int bits:{4,6,8,0}){
        Vec x=input;
        for(int j=0;j<L;j++)Layer(reader,j,bits).run(x,B);
        auto y=m.scores(x);
        if(bits)File(tag+".w"+to_string(bits)+".logits",top).append(y);
        else{
            double diff=0,sum=0;int flips=0;
            for(int i=0;i<y.size();i++){
                double d=abs(double(y[i])-base[i]);diff=max(diff,d);sum+=d;
                if(i%V==0)flips+=max_element(y.data()+i,y.data()+i+V)-y.data()!=max_element(base.data()+i,base.data()+i+V)-base.data();
            }
            cout<<"max_abs,mean_abs,flips,rows\n"<<diff<<","<<sum/y.size()<<","<<flips<<","<<B*T*H<<endl;
        }
        cerr<<elapsed()<<" w"<<bits<<endl;
    }
}
