// Recompute both dense projections from stored hidden states. The only shared
// interfaces are the data formats, deterministic RNG key grammar, and Accelerate.
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <numeric>
#include <vector>
#include <bit>
#include <string>
#include <iostream>
#include <fstream>
#include <cstdint>
#include <sstream>
using namespace std;
using U=uint64_t;using F=vector<float>;using V=vector<double>;using I=vector<int>;
template<class T> T take(ifstream& s){T x;assert(s.read(reinterpret_cast<char*>(&x),sizeof(x)));return x;}
struct Archive{
    int D,N,L,B,K,M;
    F W,X,Y,logit,draft;
    V wn;
    I tokens;
    vector<I> kids,contexts;
    string model;
    ifstream tree,pen;
    double norm(const float*x)const{return sqrt(inner_product(x,x+D,x,0.,plus<double>(),[](float v,float w){return double(v)*w;}));}
    static double u(int key,int s,int i,int k,int draw){
        U a=(U(key)<<56)+(U(s)<<48)+(U(i)<<32)+(U(k)<<24)+draw;
        a+=0x9e3779b97f4a7c15ull;
        a=(a^(a>>30))*0xbf58476d1ce4e5b9ull;a=(a^(a>>27))*0x94d049bb133111ebull;
        return (double((a^(a>>31))>>12)+.5)*0x1p-52;
    }
    void open(string name,string exit,int width){
        model=name;K=width;
        string head="audit/reject_"+model+"_"+exit+"_"+to_string(width);
        tree.open(head+".tree",ios::binary);pen.open(head+".draft",ios::binary);
        assert(take<int>(tree)==16);N=take<int>(tree);D=take<int>(tree);L=take<int>(tree);M=(N-1)/K;
        assert((N==63&&K==2)||(N==85&&K==4));
        string p="frontier/select/";
        ifstream prompt(p+(name=="smol"?"contexts.txt":"qcontexts.txt"));
        int n;string s;while(prompt>>s>>n){I t(n);for(auto&j:t)assert(prompt>>j);contexts.push_back(t);}
        assert(contexts.size()==8);
        long off=0,sz=0;
        ifstream table(p+(name=="smol"?"cache/weights.tsv":"cache/q.weights.tsv"));
        while(table>>s>>off>>sz)if(s=="model.embed_tokens.weight")break;
        assert(sz==long(L)*D&&s=="model.embed_tokens.weight");
        W.resize(sz);wn.resize(L);
        ifstream f(name=="smol"?p+"cache/model.safetensors":"scratch/traces/frontier_select/qwen.safetensors",ios::binary);
        f.seekg(off);vector<uint16_t> row(D);
        for(int j=0;j<L;j++){
            assert(f.read((char*)row.data(),2*D));
            for(int d=0;d<D;d++)W[j*D+d]=bit_cast<float>(uint32_t(row[d])<<16);
            wn[j]=norm(&W[j*D]);
        }
        tokens.resize(N);X.resize(N*D);Y.resize(N*D);logit.resize(N*L);draft.resize(M*L);
    }
    void next(int s){
        assert(take<int>(tree)==s/2&&take<int>(tree)==12+12*(s%2));
        kids.assign(N,I{});
        for(int i=0;i<N;i++){
            int p=take<int>(tree);tokens[i]=take<int>(tree);
            assert(i?p==(i-1)/K:p==-1);
            if(i)kids[p].push_back(i);
            assert(tree.read((char*)&X[i*D],4*D));assert(bool(take<U>(pen))==(i<M));assert(pen.read((char*)&Y[i*D],4*D));
        }
        assert(tokens[0]==contexts[s/2][11+12*(s%2)]);
        auto project=[&](int n,F& a,F& out){
            cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,L,D,1,a.data(),D,W.data(),D,0,out.data(),L);
        };
        project(N,X,logit);project(M,Y,draft);
    }
    V weights(const float* x)const{
        V a(L);double m=*max_element(x,x+L);
        for(int j=0;j<L;j++)a[j]=exp(double(x[j])-m);
        return a;
    }
    static double sum(const V&t){return static_cast<double>(accumulate(t.begin(),t.end(),0.L));}
    static int sample(const V&t,double rnd){
        long double z=accumulate(t.begin(),t.end(),0.L)*rnd;
        for(int j=0;j<int(t.size());j++){z-=t[j];if(z<0)return j;}
        assert(false);return -1;
    }
    struct Att{
        I id;V q,Q,e,lo,hi,denseq;
        int ctx;
    };
    vector<Att> data;
    void prepare(int s){
        data.assign(M,{});
        for(int i=0;i<M;i++){
            auto&a=data[i];a.denseq=weights(&draft[i*L]);V tmp=a.denseq;
            auto put=[&](int j){
                if(find(a.id.begin(),a.id.end(),j)==a.id.end())a.id.push_back(j);
            };
            for(int k=0;k<K;k++){
                int tok=sample(tmp,u(1,s,i,k,0));assert(tok==tokens[kids[i][k]]);
                a.Q.push_back(sum(tmp));tmp[tok]=0;put(tok);
            }
            for(int j=0;j<12+12*(s%2);j++)put(contexts[s/2][j]);
            a.ctx=a.id.size();I ix(L);iota(ix.begin(),ix.end(),0);
            partial_sort(ix.begin(),ix.begin()+32,ix.end(),[&](int j,int k){
                float x=draft[i*L+j],y=draft[i*L+k];return x>y||(x==y&&j<k);
            });
            for(int j=0;j<32;j++)put(ix[j]);
            double eps=(D+2)*0x1p-24,err=2*eps/(1-eps)*norm(&X[i*D])*(1+4e-10),pivot=0;
            for(int j:a.id){
                double z=cblas_sdot(D,&X[i*D],1,&W[j*D],1);
                if(!a.q.size())pivot=z;
                double de=err*wn[j]+1e-12;
                a.q.push_back(a.denseq[j]);a.e.push_back(exp(logit[i*L+j]-pivot));
                a.lo.push_back(exp(z-pivot-de)*(1.-1e-8));a.hi.push_back(exp(z-pivot+de)*(1.+1e-8));
                assert(a.lo.back()<=a.e.back()&&a.e.back()<=a.hi.back()&&a.q.back()>0);
            }
        }
    }
    I reference(int s,int d){
        int i=0;I path;
        while(true){
            path.push_back(i);V p=weights(&logit[i*L]);
            int selected=-1,tok=-1;
            if(i<M){
                auto&a=data[i];V q=a.denseq;
                for(int k=0;k<K;k++){
                    int j=a.id[k];
                    double scale=sum(p)/sum(q);
                    if(p[j]>u(2,s,i,k,d)*(q[j]*scale)){tok=j;selected=kids[i][k];break;}
                    for(int h=0;h<L;h++)p[h]=max(0.,p[h]-scale*q[h]);
                    assert(p[j]==0);q[j]=0;
                }
            }
            if(selected<0)tok=sample(p,u(3,s,i,0,d));
            cout<<s<<','<<d<<','<<path.size()-1<<','<<i<<','<<tok<<','<<(selected<0)<<'\n';
            if(selected<0)break;
            i=selected;
        }
        return path;
    }
    enum Version {PLAIN,COND,SCALAR,JOINT,HOWMANY};
    static double decision(const Att&a,int n,const V&v,int k,double h,double z,double W){
        double prev=0,next=0;
        for(int j=0;j<=k;j++){
            prev=next;double t=max(z,W*prev);
            for(int m=j;m<n;m++)t+=max(prev*a.q[m],v[m]);
            next=t/a.Q[j];
        }
        return prev+h*(next-prev);
    }
    void trial(int s,int d,const I&path,ofstream&stats){
        for(int scope:{0,1,2})for(int guarded:{0,1}){
            vector<I> alive(HOWMANY,I(N,0));for(auto&v:alive)v[0]=1;
            I tests(HOWMANY),dots(HOWMANY);
            int extra=0,retro=0,stricter=0;
            for(int i=0;i<M;i++){
                if(!alive[PLAIN][i]&&!alive[SCALAR][i])continue;
                const Att&a=data[i];
                int n=(scope==0?K:scope==1?a.ctx:int(a.id.size()));
                for(int j=0;j<HOWMANY;j++)if(alive[j][i]){tests[j]++;dots[j]+=n;}
                const V&lo=guarded?a.lo:a.e;
                const V&hi=guarded?a.hi:a.e;
                double W=a.Q[0]-accumulate(a.q.begin(),a.q.begin()+n,0.);
                assert(W>=-1e-11*a.Q[0]);W=max(0.,W);
                double lp=0,lc=0,z=0;
                for(int k=0;k<K;k++){
                    double h=u(2,s,i,k,d),rlo=lo[k]/a.q[k],rhi=hi[k]/a.q[k];
                    double np=lp,nc=lc;
                    for(int t=k;t<n;t++){
                        np+=max(0.,lo[t]-lp*a.q[t])/a.Q[k];
                        nc+=max(0.,lo[t]-lc*a.q[t])/a.Q[k];
                    }
                    constexpr double relax=1-1e-10;
                    double tp=lp+h*(np-lp),tc=lc+h*(nc-lc);
                    double ts=decision(a,n,lo,k,h,z,W);
                    bool p=rhi>=tp*relax,c=rhi>=tc*relax,b=rhi>=ts*relax;
                    assert(!c||p);
                    if(!guarded)assert(!b||c);
                    int child=kids[i][k];
                    bool bit[HOWMANY]={p,c,b,b&&c};
                    for(int j=0;j<HOWMANY;j++)alive[j][child]=alive[j][i]&&bit[j];
                    if(alive[COND][i]){extra+=c&&!b;retro+=b&&!c;stricter+=ts>tc*(1.+1e-9);}
                    lp=np;lc=max(nc,k?rlo:rlo/h);
                    if(k+1==K)continue;
                    // An upper score recurrence and lower candidate ratio ease
                    // rejection. Stay to the left of the root. No prior acceptance
                    // is presumed, only feasibility if that sibling had failed.
                    if(k==0){
                        z=max(0.,a.Q[0]*rlo/h*relax-accumulate(hi.begin(),hi.begin()+n,0.));
                    }else if(decision(a,n,hi,k,h,z,W)<rlo*relax){
                        double upper=a.Q[0]*rlo*(1+1e-9);
                        assert(decision(a,n,hi,k,h,upper,W)>=rlo*relax&&upper>=z);
                        for(int iter=0;iter<48;iter++){
                            double m=(z+upper)*.5;
                            if(decision(a,n,hi,k,h,m,W)<rlo*relax)z=m;else upper=m;
                        }
                    }
                }
            }
            stats<<s<<','<<d<<','<<scope<<','<<guarded<<','<<path.size();
            for(int j=0;j<HOWMANY;j++){
                int kept=accumulate(alive[j].begin(),alive[j].end(),0);
                for(int id:path)assert(alive[j][id]);
                stats<<','<<kept<<','<<tests[j]<<','<<dots[j];
            }
            stats<<','<<extra<<','<<retro<<','<<stricter<<'\n';
        }
    }
};
int main(int argc,char**argv){
    assert(argc==5);Archive x;x.open(argv[1],argv[2],stoi(argv[3]));
    ofstream out(argv[4]);assert(out);
    cout<<"request,draw,ordinal,node,token,bonus\n";
    out<<"sid,draw,scope,guard,needed";
    for(auto p:{"plain","cond","scalar","joint"})out<<','<<p<<','<<p<<"_active,"<<p<<"_dots";
    out<<",extra_frontier,retro,stronger\n";
    for(int s=0;s<16;s++){
        x.next(s);x.prepare(s);
        for(int d=0;d<16;d++)x.trial(s,d,x.reference(s,d),out);
        out.flush();cout.flush();
    }
    assert(x.tree.peek()==EOF&&x.pen.peek()==EOF);
    return 0;
}
