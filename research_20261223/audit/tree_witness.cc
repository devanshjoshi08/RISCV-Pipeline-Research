#define main no_default_main
#include "out_gate.cc"
#undef main
#include <set>
using Ind=vector<int>;
struct Tree {
    Ind token,parent,depth;
    vector<Ind> next;
    F h,weight,g;
    vector<double> hn,wn;
    int nodes,trees;
    double gamma;
    Tree(char **argv){
        ifstream f(argv[1],ios::binary);
        auto get=[&](){int t;assert(f.read((char*)&t,4));return t;};
        trees=get();nodes=get();D=get();V=get();
        assert(trees==16&&(nodes==31||nodes==63));
        assert((D==576&&V==49152)||(D==896&&V==151936));
        int n=nodes*trees;
        token.resize(n);parent.resize(n);depth.resize(n);next.resize(n);
        h.resize(n*D);hn.resize(n);
        for(int t=0;t<trees;t++){
            int seq=get(),prefix=get();assert(seq==t/2&&prefix==12+12*(t%2));
            for(int j=0;j<nodes;j++){
                int u=t*nodes+j;
                int p=get();token[u]=get();assert(token[u]>=0&&token[u]<V&&p<j);
                assert((p<0)==(j==0));
                parent[u]=p<0?-1:t*nodes+p;
                if(p>=0){next[parent[u]].push_back(u);depth[u]=1+depth[parent[u]];}
                assert(depth[u]<8);
                assert(f.read((char*)(h.data()+u*D),4*D));
                double q=0;
                for(int k=0;k<D;k++){float x=h[u*D+k];assert(x==exact16(x));q+=sq(x);}
                hn[u]=sqrt(q)*(1.+1e-10);
            }
        }
        assert(f.peek()==EOF);
        vector<uint16_t> row(D);
        ifstream w(argv[2],ios::binary);w.seekg(stoull(argv[3]));
        weight.resize(V*D);wn.resize(V);
        for(int k=0;k<V;k++){
            assert(w.read((char*)row.data(),D*2));
            double q=0;
            for(int j=0;j<D;j++){
                float x=bit_cast<float>(uint32_t(row[j])<<16);
                q+=sq(x);weight[k*D+j]=x;
            }
            wn[k]=sqrt(q)*(1.+1e-10);
        }
        g.resize(128*V);
        for(int j=0;j<128*V;j++)g[j]=gumbel(j);
        double u=(D+2)*0x1p-24;
        gamma=2*u/(1-u)*(1.+1e-10);
    }
    double gap(int i,int r)const{return gamma*hn[i]*wn[r]+1e-12;}
    float noise(int i,int r,int temp)const{return temp?g[((i/nodes)*8+depth[i])*V+r]:0.f;}
    F project(const Ind& idx,int chunk){
        F x(idx.size()*D),y(idx.size()*V);
        for(int i=0;i<idx.size();i++)copy_n(h.data()+idx[i]*D,D,x.data()+i*D);
        for(int r=0;r<V;r+=chunk){
            int n=min(V-r,chunk);
            cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,idx.size(),n,D,1,x.data(),D,weight.data()+r*D,D,0,y.data()+r,V);
        }
        return y;
    }
    void run(int b,int chunk,int first){
        int n=b*nodes,start=first*nodes;
        Ind rows(n);iota(rows.begin(),rows.end(),start);
        auto full=project(rows,chunk);
        for(int temp:{0,1}){
            int edges=0,sdiff=0,ldiff=0,parents=0,sdotchoice=0,scalarchoice=0,eligible=0,extra=0,extraAbs=0;
            int critical_s=0,critical_l=0,ambiguous=0,ambigChunks=0,scoreDiff=0,winnerDiff=0;
            int accepted=0,sdotMiss=0;
            double maxDot=0,maxCompact=0,peakGuard=0;
            vector<bool> keep(n),single(n),tight(n);
            Ind winner(n);
            auto beats=[](float x,int i,float y,int j){return x>y||(x==y&&i<j);};
            for(int i=0;i<n;i++){
                int u=start+i;
                if(parent[u]<0)single[i]=keep[i]=tight[i]=true;
                auto bonus=[&](int r){return noise(u,r,temp);};
                int win=0;float top=full[i*V]+bonus(0);
                for(int r=1;r<V;r++){
                    float y=full[i*V+r]+bonus(r);
                    if(y>top){win=r;top=y;}
                }
                winner[i]=win;
                if(next[u].empty())continue;
                ++parents;
                int a=-1,alt=-1,scalar=-1;
                float best=-INFINITY,fast=-INFINITY,slow=-INFINITY;
                vector<float> upper,tupper;
                float th=-INFINITY,tth=-INFINITY;
                for(int v:next[u]){
                    ++edges;
                    auto r=token[v];
                    auto q=h.data()+u*D,w=weight.data()+r*D;
                    float f=full[i*V+r],z=cblas_sdot(D,q,1,w,1),s=0;
                    double norm=0;
                    for(int k=0;k<D;k++){s+=q[k]*w[k];norm+=abs(double(q[k])*w[k]);}
                    double error=gap(u,r),sharp=gamma*norm+1e-12;
                    maxDot=max(maxDot,abs(double(z)-f));peakGuard=max(peakGuard,abs(double(z)-f)/sharp);
                    sdiff+=z!=f;ldiff+=s!=f;
                    assert(abs(double(z)-f)<=sharp&&abs(double(s)-f)<=sharp);
                    float noise=bonus(r);
                    if(a<0||beats(f+noise,r,best,token[a])){a=v;best=f+noise;}
                    if(alt<0||beats(z+noise,r,fast,token[alt])){alt=v;fast=z+noise;}
                    if(scalar<0||beats(s+noise,r,slow,token[scalar])){scalar=v;slow=s+noise;}
                    auto lo=[&](double d){return nextafterf(float(double(z)-d),-INFINITY)+noise;};
                    auto hi=[&](double d){return nextafterf(float(double(z)+d),INFINITY)+noise;};
                    th=max(th,lo(error));upper.push_back(hi(error));
                    tth=max(tth,lo(sharp));tupper.push_back(hi(sharp));
                }
                sdotchoice+=a!=alt;scalarchoice+=a!=scalar;
                if(token[a]==win){eligible++;critical_s+=a!=alt;critical_l+=a!=scalar;}
                if(single[i])single[alt-start]=true;
                int k=0,num=0,tnum=0;
                for(int v:next[u]){
                    if(upper[k]>=th){num++;if(keep[i])keep[v-start]=true;}
                    if(tupper[k]>=tth){tnum++;if(tight[i])tight[v-start]=true;}
                    k++;
                }
                assert((!keep[i]||keep[a-start])&&(!tight[i]||tight[a-start]));
                extra+=num-1;extraAbs+=tnum-1;
            }
            for(int t=0;t<b;t++){
                int u=start+t*nodes;
                while(true){
                    accepted++;assert(keep[u-start]&&tight[u-start]);sdotMiss+=!single[u-start];
                    int v=-1;
                    for(int x:next[u])if(token[x]==winner[u-start]){assert(v<0);v=x;}
                    if(v<0)break;
                    u=v;
                }
            }
            Ind compact;
            for(int i=0;i<n;i++)if(keep[i])compact.push_back(start+i);
            auto small=project(compact,chunk);
            set<int> replay;
            vector<float> ceil(V);
            for(int j=0;j<compact.size();j++){
                int u=compact[j],i=u-start;
                int best=0;float hi=-INFINITY,lo=-INFINITY;
                for(int r=0;r<V;r++){
                    float z=small[j*V+r],f=full[i*V+r],g=noise(u,r,temp);
                    double uncertainty=gap(u,r),diff=abs(double(z)-f);assert(diff<=uncertainty);
                    scoreDiff+=z!=f;maxCompact=max(maxCompact,diff);
                    if(z+g>hi){hi=z+g;best=r;}
                    lo=max(lo,nextafterf(float(double(z)-uncertainty),-INFINITY)+g);
                    ceil[r]=nextafterf(float(double(z)+uncertainty),INFINITY)+g;
                }
                winnerDiff+=winner[i]!=best;
                int survivors=0;
                for(int r=0;r<V;r++)if(ceil[r]>=lo)survivors++;
                if(survivors>1){
                    ambiguous++;
                    for(int r=0;r<V;r++)if(ceil[r]>=lo)replay.insert(r/chunk);
                }
                assert(ceil[winner[i]]>=lo&&ceil[best]>=lo);
            }
            cout<<D<<','<<nodes<<','<<b<<','<<chunk<<','<<first<<','<<temp<<','<<n<<','<<edges<<','<<sdiff<<','<<ldiff<<','<<maxDot<<','<<peakGuard<<','<<parents<<','<<sdotchoice<<','<<scalarchoice<<','<<eligible<<','<<critical_s<<','<<critical_l<<','<<extra<<','<<extraAbs<<','<<accepted<<','<<sdotMiss<<','<<count(single.begin(),single.end(),true)<<','<<compact.size()<<','<<count(tight.begin(),tight.end(),true)<<','<<compact.size()*V<<','<<scoreDiff<<','<<maxCompact<<','<<winnerDiff<<','<<ambiguous<<','<<replay.size()<<','<<((V+chunk-1)/chunk)<<'\n';
            cout.flush();
        }
    }
};

int main(int argc,char **argv){
    assert(argc==4);Tree t(argv);assert(t.nodes==63);
    cout.precision(12);
    cout<<"dim,tree,first,second,biasSecond,refFirst,refSecond,sdotFirst,sdotSecond,bestFull,bestSDOT,denseGap,sparseGap,guard\n";
    for(int tree=0;tree<t.trees;tree++){
        int root=tree*t.nodes;
        Ind rows(t.nodes);iota(rows.begin(),rows.end(),root);
        F ref=t.project(rows,1024);
        int a=t.token[t.next[root][0]],b=t.token[t.next[root][1]];
        int full=max_element(ref.begin(),ref.begin()+V)-ref.begin();
        if(full==b)swap(a,b);
        if(full!=a)continue;
        auto fast=[&](int r){return cblas_sdot(D,t.h.data()+root*D,1,t.weight.data()+r*D,1);};
        float u=fast(a),v=fast(b);
        float bias=float(.5*((double(ref[a])-ref[b])+(double(u)-v)));
        if(bias<0||bias>36)continue;
        auto winner=[&](float x,float y){return x>y||(x==y&&a<b)?a:b;};
        int good=winner(ref[a],ref[b]+bias),bad=winner(u,v+bias);
        if(good==bad)continue;
        float low=max(nextafterf(float(u-t.gap(root,a)),-INFINITY),nextafterf(float(v-t.gap(root,b)),-INFINITY)+bias);
        bool keep1=nextafterf(float(u+t.gap(root,a)),INFINITY)>=low,keep2=nextafterf(float(v+t.gap(root,b)),INFINITY)+bias>=low;
        assert(keep1&&keep2);
        cout<<D<<','<<tree<<','<<a<<','<<b<<','<<bias<<','<<ref[a]<<','<<ref[b]<<','<<u<<','<<v<<','<<good<<','<<bad<<','<<(ref[a]-(ref[b]+bias))<<','<<(u-(v+bias))<<','<<t.gap(root,a)+t.gap(root,b)<<'\n';
        return 0;
    }
    return 1;
}
