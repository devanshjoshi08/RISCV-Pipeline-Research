#include "reject_support.inc"
#include <chrono>
#include <iomanip>
using Clock=chrono::steady_clock;
using U64=uint64_t;
static double elapsed(Clock::time_point at){return chrono::duration<double,micro>(Clock::now()-at).count();}
enum Method {DENSE,CHAIN,MASS,BOUND,COMPACT,GROUPED,MODES};
const char* labels[]={"dense","chain","mass","conditional","compact","group"};
struct ParentInfo{
    vector<int> id;
    Vec coeff,Q,q;
    vector<Vec> uri;
};
struct Measurement{
    int wave=0,dummy=0,dots=0,rows=0,touched=0,loads=0;
    double prep=0,gemm=0,verify=0,total=0;
    W signature=0;
};
struct Bench{
    Tree&t;Draft&d;
    int n,K,P,batch;
    vector<ParentInfo> parent;
    vector<vector<pair<int,int>>> answer;
    F out,compact;
    vector<W> dig;
    Vec residual,q;
    vector<double> lower,upper;
    int draw;
    Bench(Tree&tree,Draft&draft,const string&stem,int draw_):t(tree),d(draft),n(t.nodes),K(d.width),P(d.total),batch(4),draw(draw_){
        ifstream in(stem+".meta",ios::binary);
        auto read=[&](auto&v){assert(in.read((char*)&v,sizeof(v)));};
        int dims[]{16,n,D,V,K,P,16};for(int v:dims){int f;read(f);assert(f==v);}
        parent.resize(16*n);
        F qlog(P*V);
        for(int a=0;a<16;a++){
            cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,P,V,D,1,d.state.data()+a*n*D,D,t.weight.data(),D,0,qlog.data(),V);
            for(int j=0;j<P;j++){
                auto i=a*n+j;auto&x=parent[i];auto f=qlog.data()+j*V;
                assert(d.hash[i]==rejection::digest(f,V));
                x.q=rejection::weights(f,V);
                int N,ctx;read(N);read(ctx);assert(ctx>=K&&N>=ctx);
                x.id.resize(N);x.coeff.resize(N);
                for(int k=0;k<N;k++){
                    read(x.id[k]);read(x.coeff[k]);assert(x.coeff[k]==x.q[x.id[k]]);
                    if(k<K)assert(x.id[k]==t.token[t.next[i][k]]);
                }
                x.Q.resize(K);for(auto&v:x.Q)read(v);
                for(int h=0;h<16;h++){
                    auto&r=x.uri.emplace_back(K);
                    for(auto&v:r)read(v);
                }
            }
        }
        assert(in.peek()==EOF);
        ifstream keys(stem+"_paths.csv");string first;getline(keys,first);
        answer.resize(16);int a,r,k,u,v,b;char comma;
        while(keys>>a>>comma>>r>>comma>>k>>comma>>u>>comma>>v>>comma>>b)if(r==draw){
            assert(k==answer[a].size());answer[a].emplace_back(a*n+u,v);
        }
        for(auto&row:answer)assert(row.size());
        out.resize(4*n*V);compact.resize(4*n*D);dig.resize(16*n);
        residual.resize(V);q.resize(V);lower.resize(64);upper.resize(64);
    }
    int predict(int u,int mode,Measurement&cost) {
        if(t.next[u].empty())return 0;
        if(mode==CHAIN)return 1;
        if(mode==DENSE)return (1<<K)-1;
        const auto&x=parent[u];int m=x.id.size();assert(m<=64);
        double hn=0;for(int j=0;j<D;j++)hn+=sq(t.h[u*D+j]);hn=sqrt(hn)*(1+1e-10);
        cost.dots+=m;
        double origin=0;
        for(int a=0;a<m;a++){
            int r=x.id[a];
            float v=cblas_sdot(D,t.h.data()+u*D,1,t.weight.data()+r*D,1);
            double d=t.gamma*hn*t.wn[r]+1e-12;
            if(!a)origin=v;
            lower[a]=exp(v-origin-d)*(1.-1e-8);upper[a]=exp(v-origin+d)*(1.+1e-8);
        }
        double z=0;int mask=0;
        for(int k=0;k<K;k++){
            double a=x.uri[draw][k],extra=0;
            for(int j=k;j<m;j++)extra+=mode==GROUPED?lower[j]:max(0.,lower[j]-z*x.coeff[j]);
            double next=max(z,(mode==GROUPED?0.:z)+extra/x.Q[k]*(1-1e-10));
            if(upper[k]/x.coeff[k]>=((1-a)*z+a*next)*(1-1e-10)){
                mask|=1<<k;
                if(mode==COMPACT)return mask;
            }
            if(mode!=MASS)next=max(next,(lower[k]/x.coeff[k])*(1.-1e-10)/(k?1.:a));
            z=next;
        }
        return mask;
    }
    int decide(int u,const float* logits,int&token,Measurement&cost){
        int sid=u/n,node=u%n;cost.touched++;
        double mx=*max_element(logits,logits+V);
        for(int j=0;j<V;j++)residual[j]=exp(double(logits[j])-mx);
        if(node<P){
            auto&x=parent[u];
            for(int k=0;k<K;k++){
                double total=rejection::sum(residual),mass=x.Q[k];
                int id=x.id[k];double prob=residual[id]/total;
                if(x.uri[draw][k]*(x.coeff[k]/mass)<prob){
                    token=id;return t.next[u][k];
                }
                if(!k){copy(x.q.begin(),x.q.end(),q.begin());cost.loads++;}
                for(int j=0;j<V;j++)residual[j]=max(0.,residual[j]/total-q[j]/mass);
                q[id]=0;
            }
        }
        token=rejection::choose(residual,rejection::uniform(3,sid,node,0,draw));
        return -1;
    }
    Measurement run(const Ind&requests,int method,bool verify){
        Measurement st;auto started=Clock::now();
        Ind pending,ready,seen(16),row(16*n,-1);
        for(int sid:requests)pending.push_back(sid*n);
        ready.reserve(requests.size()*n);
        auto prep=started;
        while(pending.size()){
            st.wave++;ready.clear();fill(row.begin(),row.end(),-1);
            auto plan=[&](auto&& self,int u)->void{
                int m=ready.size();ready.push_back(u);row[u]=m;
                copy_n(t.h.data()+u*D,D,compact.data()+m*D);
                int mask=predict(u,method,st);
                while(mask){int k=__builtin_ctz(mask);mask&=mask-1;self(self,t.next[u][k]);}
            };
            for(int u:pending)plan(plan,u);
            int rows=ready.size();st.rows+=rows;
            if(rows==1){copy_n(compact.data(),D,compact.data()+D);st.dummy++;}
            int actual=max(rows,2);
            st.prep+=elapsed(prep);
            auto start=Clock::now();
            for(int k=0;k<V;k+=8192){
                int size=min(8192,V-k);
                cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,actual,size,D,1,compact.data(),D,t.weight.data()+k*D,D,0,out.data()+k,V);
            }
            st.gemm+=elapsed(start);start=Clock::now();
            if(verify)for(int j=0;j<rows;j++){
                W d=rejection::digest(out.data()+j*V,V);W& saved=dig[ready[j]];
                assert(saved&&saved==d);
            }
            Ind next;
            for(int first:pending){
                int u=first,sid=first/n;
                while(u>=0){
                    int j=row[u];
                    if(j<0){assert(method==CHAIN||method==COMPACT);next.push_back(u);break;}
                    int id=-1;int child=decide(u,out.data()+j*V,id,st);
                    auto pos=seen[sid]++;
                    assert(pos<answer[sid].size()&&answer[sid][pos]==make_pair(u,id));
                    st.signature=rejection::mix(st.signature^W(id));u=child;
                }
            }
            st.verify+=elapsed(start);prep=Clock::now();
            pending=std::move(next);
        }
        for(int sid:requests)assert(seen[sid]==answer[sid].size());
        st.total=elapsed(started);
        return st;
    }
    void test(int repetitions){
        cout<<"dim,width,batch,draw,group,rep,mode,waves,rows,dummy,dots,needed,qloads,prep,gemm,verify,total\n";
        for(int i=0;i<16;i++){
            Ind ordered(n);iota(ordered.begin(),ordered.end(),n*i);
            auto score=t.project(ordered,1024);
            for(int k=0;k<n;k++)dig[n*i+k]=rejection::digest(score.data()+k*V,V);
        }
        for(int b:{1,4}){
            int ng=16/b;
            for(int rep=-1;rep<repetitions;rep++){
                for(int index=0;index<ng;index++){
                    int group=rep==1?ng-1-index:index;
                    Ind requests;
                    for(int h=0;h<b;h++)requests.push_back(b==1?group:8*(group/2)+(group%2)+2*h);
                    for(int step=0;step<MODES;step++){
                        int offset=(step+group)%MODES;
                        int mode=rep<0?step:(rep==1?MODES-1-offset:offset);
                        auto a=run(requests,mode,rep<0);
                        if(rep>=0)cout<<D<<','<<K<<','<<b<<','<<draw<<','<<group<<','<<rep<<','<<labels[mode]<<','<<a.wave<<','<<a.rows<<','<<a.dummy<<','<<a.dots<<','<<a.touched<<','<<a.loads<<','<<a.prep<<','<<a.gemm<<','<<a.verify<<','<<a.total<<'\n';
                    }
                    cout.flush();
                }
            }
        }
    }
};
int main(int argc,char**argv){
    assert(argc==9);Tree t(argv);Draft d(t,argv[4],argv[5]);
    Bench b(t,d,argv[6],atoi(argv[7]));b.test(atoi(argv[8]));
}
