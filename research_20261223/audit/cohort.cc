#include "tree_helpers.inc"
#include <unordered_set>
using std::move;
struct Support{
    vector<Ind> ctx,neighbors;
    vector<float> h;
    Ind fixed[2];
    Support(Tree& t,const char* prompts,const char* states){
        string label;int len;ifstream x(prompts),hf(states,ios::binary);
        while(x>>label>>len){
            assert(len>=24);auto& ids=ctx.emplace_back(len);
            for(auto&id:ids)assert(x>>id);
            vector<float> a(len*D);assert(hf.read((char*)a.data(),a.size()*4));
            for(int k=D;k<24*D;k++)h.push_back(exact16(a[k]));
        }
        assert(ctx.size()==8&&h.size()==184*D);
        F logits(184*V);
        cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,184,V,D,1,h.data(),D,t.weight.data(),D,0,logits.data(),V);
        Ind count[2]={Ind(V),Ind(V)};
        for(int i=0;i<184;i++){
            Ind ids(V);iota(ids.begin(),ids.end(),0);
            auto p=logits.data()+i*V;
            partial_sort(ids.begin(),ids.begin()+8,ids.end(),[&](int a,int b){return p[a]>p[b]||(p[a]==p[b]&&a<b);});
            ids.resize(8);
            for(int k:ids)count[(i/23)%2][k]++;
            neighbors.push_back(ids);
            double norm=0;for(int j=0;j<D;j++)norm+=sq(h[i*D+j]);
            for(int j=0;j<D;j++)h[i*D+j]/=sqrt(norm);
        }
        for(int f=0;f<2;f++){
            auto n=count[1-f];auto&ids=fixed[f];
            ids.resize(V);iota(ids.begin(),ids.end(),0);
            partial_sort(ids.begin(),ids.begin()+64,ids.end(),[&](int a,int b){return n[a]>n[b]||(n[a]==n[b]&&a<b);});
            ids.resize(64);assert(n[ids.back()]>0);
        }
    }
    const Ind& pick(Tree&t,int u,int fold){
        float best=-INFINITY;int r=-1;
        for(int i=0;i<184;i++)if((i/23)%2!=fold){
            float z=cblas_sdot(D,h.data()+i*D,1,t.h.data()+u*D,1);
            if(z>best){best=z;r=i;}
        }
        assert(r>=0);return neighbors[r];
    }
};
struct Span{float lo,hi;int tok;};
static bool better(float f,int a,float g,int b){return f>g||(f==g&&a<b);}
struct Case{
    Tree&t;Support&s;int tree,off,n,fold,len;F ref;
    Case(Tree&tr,Support&sup,int a):t(tr),s(sup),tree(a),off(a*t.nodes),n(t.nodes),fold((a/2)%2),len(12+12*(a%2)){
        Ind rows(n);iota(rows.begin(),rows.end(),off);ref=t.project(rows,1024);
        assert(t.token[off]==s.ctx[tree/2][len-1]);
    }
    float noise(int u,int token,int mode){return t.noise(u,token,mode!=0);}
    int winner(int u,int mode){
        float *p=ref.data()+(u-off)*V;
        if(mode==0)return max_element(p,p+V)-p;
        int best=-1;float hi=-INFINITY;
        auto offer=[&](int tok){float z=p[tok]+noise(u,tok,mode);if(better(z,tok,hi,best)){best=tok;hi=z;}};
        if(mode==1){for(int k=0;k<V;k++)offer(k);}
        else{
            Ind order(V);iota(order.begin(),order.end(),0);
            partial_sort(order.begin(),order.begin()+50,order.end(),[&](int a,int b){return better(p[a],a,p[b],b);});
            for(int j=0;j<50;j++)offer(order[j]);
        }
        return best;
    }
    void run(int mode){
        Ind chain;int u=off,left=0,other=0,bonus=0;
        while(u>=0){
            chain.push_back(u);int id=winner(u,mode),child=-1;
            for(int v:t.next[u])if(t.token[v]==id)child=v;
            if(child>=0){
                if(child==t.next[u][0])left++;else other++;
            }else if(t.next[u].empty())bonus=1;
            u=child;
        }
        int rounds=0,scans=0,pos=0;
        while(pos<chain.size()){
            int cur=chain[pos];bool hit=true;rounds++;
            for(;;){
                scans++;
                if(hit){assert(chain[pos]==cur);pos++;}
                if(t.next[cur].empty())break;
                cur=t.next[cur][0];
                if(hit&&(pos==chain.size()||chain[pos]!=cur))hit=false;
            }
        }
        assert(scans>=chain.size()&&scans<=n);
        for(int variant=0;variant<6;variant++){
            vector<bool> keep(n);keep[0]=true;
            int active=0,project=0,compared=0,lookup=0,siblings=0,deep=0;
            vector<int> ranks(8);
            for(int i=0;i<n;i++)if(keep[i]){
                int p=off+i;project++;ranks[t.depth[p]]++;
                if(t.next[p].empty())continue;
                active++;deep=max(deep,t.depth[p]+1);
                auto& children=t.next[p];
                vector<Span> cand;vector<bool> alive(children.size(),true);Ind above(children.size());
                unordered_set<int> seen;
                auto eval=[&](int k){
                   float val=cblas_sdot(D,t.h.data()+p*D,1,t.weight.data()+k*D,1);
                   double d=t.gap(p,k);
                   assert(abs(double(val)-ref[i*V+k])<=d);
                   ++compared;
                   return Span{nextafterf(float(double(val)-d),-INFINITY),nextafterf(float(double(val)+d),INFINITY),k};
                };
                for(int child:children){
                    int k=t.token[child];assert(seen.insert(k).second);cand.push_back(eval(k));siblings++;
                }
                int live=cand.size();
                auto compare=[&](Span w){
                    for(int k=0;k<cand.size();k++)if(alive[k]){
                        Span c=cand[k];if(w.tok==c.tok)continue;
                        bool ahead=better(w.lo,w.tok,c.hi,c.tok);above[k]+=ahead;
                        bool pert=better(w.lo+noise(p,w.tok,mode),w.tok,c.hi+noise(p,c.tok,mode),c.tok);
                        if((pert&&(mode!=2||ahead))||(mode==2&&above[k]>=50)){alive[k]=false;live--;}
                    }
                };
                for(auto span:cand)compare(span);
                auto offer=[&](int k){if(live&&seen.insert(k).second)compare(eval(k));};
                if(variant>=1)for(int j=1;j<n&&live;j++)offer(t.token[off+j]);
                if(variant>=2)for(int j=len-1;j>=0&&live;j--)offer(s.ctx[tree/2][j]);
                if(variant==3)for(int a=0;a<16&&live;a++)if(a!=tree&&a%2==tree%2&&(a/2)%2==fold)
                    for(int j=1;j<n&&live;j++)offer(t.token[n*a+j]);
                if(variant==4)for(int k:s.fixed[fold])offer(k);
                if(variant==5&&live){
                    lookup+=92;for(int k:s.pick(t,p,fold))offer(k);
                }
                for(int k=0;k<cand.size();k++)if(alive[k])keep[children[k]-off]=true;
            }
            for(auto v:chain)assert(keep[v-off]);
            cout<<D<<','<<n<<','<<tree<<','<<len<<','<<mode<<','<<variant<<','<<chain.size()<<','<<left<<','<<other<<','<<bonus<<','<<scans<<','<<rounds<<','<<project<<','<<active<<','<<siblings<<','<<compared<<','<<lookup<<','<<deep<<','<<*max_element(ranks.begin(),ranks.end())<<'\n';
        }
    }
};
int main(int argc,char **argv){
    assert(argc==6);Tree t(argv);Support s(t,argv[4],argv[5]);
    cout<<"dim,nodes,tree,len,mode,variant,consumed,first,nonfirst,leaf,firstProjected,firstRounds,projected,activeParents,siblings,dots,lookup,waves,peak\n";
    for(int i=0;i<16;i++){Case a(t,s,i);for(int m=0;m<3;m++)a.run(m);cout.flush();}
}
