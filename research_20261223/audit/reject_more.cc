#include "tree_helpers.inc"
#include "reject_rng.hh"
#include <unordered_set>
using Vec=vector<double>;
struct Draft{
    Tree& t;
    int width,total;
    F state;
    vector<W> hash;
    vector<Ind> prompts;
    Draft(Tree&tr,const char*path,const char*ctx):t(tr),width(t.next[0].size()),total((t.nodes-1)/width){
        ifstream f(path,ios::binary);
        hash.resize(t.nodes*t.trees);state.resize(hash.size()*D);
        for(int i=0;i<hash.size();i++){
            assert(f.read((char*)&hash[i],8));assert(f.read((char*)(state.data()+i*D),4*D));
            assert(t.next[i].size()==(i%t.nodes<total?width:0));
            assert(bool(hash[i])==!t.next[i].empty());
        }
        assert(f.peek()==EOF);
        ifstream in(ctx);string label;int n;
        while(in>>label>>n){auto &v=prompts.emplace_back(n);for(int&x:v)assert(in>>x);}
        assert(prompts.size()==8);
    }
};
struct Entry{
    int id;
    double q,lo,hi;
};
enum Profile{ALL,PRIOR,PLAIN,COND,CTX,RICH,RICHPLAIN,EXACT,PLAINMASS,LOWCOST,INIT,INITPRIOR,GROUP,TOPONLY,TOP8,NP};
const char* modeName[]={"all","prior","plain","cond","context","rich","richplain","rich_exact","firstmass","prior_mass","initial","initial_prior","group","toponly","top8"};
struct Parent{
    Ind ids;
    Vec q,Q,weights;
    vector<Entry> witnesses,exact;
    int context=0,top8=0;vector<Entry> without_context;
};
struct Trial{
    int nonfirst=0,leaf=0,failed=0,reads=0,firstRows=0,passes=0,rejected=0;
    W digest=0;
    double minGap=INFINITY;
    Ind chain,chosen;
};
struct Summary{
    int kept=0,active=0,probe=0,eager=0,max_depth=0,firstImpossible=0,terminal=0;
    vector<bool> retain;
};
struct Replay{
    Draft& d;Tree& t;int sid,n,base,w,parents;
    F full,proposal;
    vector<Parent> p;
    Replay(Draft&df,int tree):d(df),t(df.t),sid(tree),n(t.nodes),base(sid*n),w(df.width),parents(df.total){
        Ind rows(n);iota(rows.begin(),rows.end(),base);
        full=t.project(rows,1024);
        proposal.resize(parents*V);
        cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,parents,V,D,1,d.state.data()+base*D,D,t.weight.data(),D,0,proposal.data(),V);
        p.resize(parents);
        for(int j=0;j<parents;j++){
            int u=base+j;
            auto logits=proposal.data()+j*V;
            assert(rejection::digest(logits,V)==d.hash[u]);
            auto&x=p[j];x.q=rejection::weights(logits,V);
            x.ids=rejection::sample(logits,V,sid,j,w);
            Vec remaining=x.q;
            for(int a=0;a<w;a++){
                assert(x.ids[a]==t.token[t.next[u][a]]&&remaining[x.ids[a]]>0);
                x.Q.push_back(rejection::sum(remaining));remaining[x.ids[a]]=0;
            }
            unordered_set<int> seen;
            double origin=0;
            auto add=[&](int r){
                if(!seen.insert(r).second)return;
                float val=cblas_sdot(D,t.h.data()+u*D,1,t.weight.data()+r*D,1);
                double delta=t.gap(u,r);assert(abs(double(val)-full[j*V+r])<=delta);
                if(seen.size()==1)origin=val;
                double l=exp(double(val)-origin-delta)*(1.-1e-8);
                double h=exp(double(val)-origin+delta)*(1.+1e-8);
                double ref=exp(double(full[j*V+r])-origin);
                assert(l<=ref&&ref<=h&&l>0&&isfinite(h));
                x.witnesses.push_back({r,x.q[r],l,h});
                x.exact.push_back({r,x.q[r],ref,ref});
            };
            for(int id:x.ids)add(id);
            int len=12+12*(sid%2);assert(t.token[base]==d.prompts[sid/2][len-1]);
            for(int i=0;i<len;i++)add(d.prompts[sid/2][i]);
            x.context=x.witnesses.size();
            Ind order(V);iota(order.begin(),order.end(),0);
            partial_sort(order.begin(),order.begin()+32,order.end(),[&](int a,int b){return logits[a]>logits[b]||(logits[a]==logits[b]&&a<b);});
            for(int i=0;i<32;i++){add(order[i]);if(i==7)x.top8=x.witnesses.size();}
            for(int i=0;i<w;i++)x.without_context.push_back(x.witnesses[i]);
            for(int i=0;i<32;i++){
                int id=order[i];
                if(find(x.ids.begin(),x.ids.end(),id)!=x.ids.end())continue;
                auto ptr=find_if(x.witnesses.begin(),x.witnesses.end(),[&](const Entry&e){return e.id==id;});
                assert(ptr!=x.witnesses.end());x.without_context.push_back(*ptr);
            }
        }
    }
    double U(int node,int k,int draw)const{return rejection::uniform(2,sid,node,k,draw);}
    Trial reference(int draw)const{
        Trial tr;int i=0;
        while(true){
            int u=base+i;
            tr.chain.push_back(i);
            Vec e=rejection::weights(full.data()+i*V,V);
            int selected=-1,token=-1;
            if(i>=parents){
                tr.leaf=1;
                token=rejection::choose(e,rejection::uniform(3,sid,i,0,draw));
            }else{
                auto&x=p[i];
                Vec proposal=x.q,pt=e;double lambda=0;
                bool accessed=false;
                for(int k=0;k<w;k++){
                    int r=x.ids[k];
                    double us=U(i,k,draw);
                    double pq=rejection::sum(pt),qq=rejection::sum(proposal);
                    assert(pq>0&&qq==x.Q[k]);
                    double a=pt[r]/pq,b=proposal[r]/qq;
                    bool accept=us*b<a;
                    tr.minGap=min(tr.minGap,abs(us-a/b));
                    // Cross-check, never used for the reference decision.
                    double mass=0;
                    for(int h=0;h<V;h++)if(proposal[h])mass+=max(lambda*proposal[h],e[h]);
                    double next=mass/qq;
                    bool second=e[r]/x.q[r]>(1-us)*lambda+us*next;
                    assert(accept==second);
                    if(accept){
                        tr.nonfirst+=k>0;selected=t.next[u][k]-base;token=r;break;
                    }
                    accessed=true;tr.rejected++;
                    for(int h=0;h<V;h++)pt[h]=max(0.,pt[h]/pq-proposal[h]/qq);
                    assert(pt[r]==0);proposal[r]=0;lambda=next;
                }
                tr.reads+=accessed;
                if(selected<0){
                    tr.failed=1;
                    double v=rejection::uniform(3,sid,i,0,draw);
                    token=rejection::choose(pt,v);
                    Vec residual(V);
                    for(int h=0;h<V;h++)residual[h]=max(0.,e[h]-lambda*x.q[h]);
                    assert(token==rejection::choose(residual,v));
                    assert(find(x.ids.begin(),x.ids.end(),token)==x.ids.end());
                }
            }
            assert(token>=0);tr.chosen.push_back(token);
            tr.digest=rejection::mix(tr.digest^W(token));
            if(selected<0)break;i=selected;
        }
        assert(tr.leaf+tr.failed==1);
        int pos=0;
        while(pos<tr.chain.size()){
            int node=tr.chain[pos];bool live=true;tr.passes++;
            for(;;){
                tr.firstRows++;
                if(live){assert(node==tr.chain[pos]);pos++;}
                if(node>=parents)break;
                node=t.next[base+node][0]-base;
                if(live&&(pos==tr.chain.size()||tr.chain[pos]!=node))live=false;
            }
        }
        assert(tr.firstRows>=tr.chain.size()&&tr.passes==tr.nonfirst+1);
        return tr;
    }
    Summary test(int draw,Profile mode,const Trial&r)const{
        Summary s;s.retain.assign(n,false);s.retain[0]=true;
        for(int node=0;node<n;node++){
            bool active=s.retain[node];
            if(active)s.kept++;
            if(node>=parents)continue;
            auto &a=p[node];
            auto &items=mode==EXACT?a.exact:mode==TOPONLY?a.without_context:a.witnesses;
            int size=mode==ALL?0:mode==CTX?a.context:mode==TOP8?a.top8:(mode==RICH||mode==RICHPLAIN||mode==EXACT||mode>=INIT)?int(items.size()):w;
            s.eager+=size;
            if(!active)continue;
            s.active++;s.probe+=size;s.max_depth=max(s.max_depth,t.depth[base+node]+1);
            bool cond=mode==PRIOR||mode==COND||mode==CTX||mode==RICH||mode==EXACT||mode==LOWCOST||mode>=INITPRIOR;
            double lo=0;
            int count=0;
            for(int k=0;k<w;k++){
                double u=U(node,k,draw),z=lo;
                if(mode!=ALL&&mode!=PRIOR&&(k==0||(mode!=PLAINMASS&&mode!=LOWCOST&&mode!=INIT&&mode!=INITPRIOR))){
                    double extra=0;
                    for(int h=k;h<size;h++)extra+=(mode==GROUP?items[h].lo:max(0.,items[h].lo-lo*items[h].q));
                    z=max(lo,(mode==GROUP?0.:lo)+(extra/a.Q[k])*(1.-1e-10));
                }
                const auto&item=items[k];assert(item.q>0&&item.id==a.ids[k]);
                double cut=((1.-u)*lo+u*z)*(1.-1e-10);
                bool eligible=item.hi/item.q>=cut;
                if(eligible){s.retain[t.next[base+node][k]-base]=true;count++;}
                if(k==0&&!eligible)s.firstImpossible++;
                lo=z;
                if(cond){
                    double bound=(item.lo/item.q)*(1.-1e-10);
                    lo=max(lo,k?bound:bound/u);
                }
            }
            s.terminal+=!count;
        }
        for(int i:r.chain)assert(s.retain[i]);
        return s;
    }
    void metadata(ofstream& o){
        auto save=[&](auto val){o.write((char*)&val,sizeof(val));};
        for(int j=0;j<parents;j++){
            const auto& a=p[j];
            save(int(a.witnesses.size()));save(int(a.context));
            for(auto& x:a.witnesses){save(int(x.id));save(double(x.q));}
            for(auto v:a.Q)save(double(v));
            for(int draw=0;draw<16;draw++)for(int k=0;k<w;k++)save(U(j,k,draw));
        }
        assert(o);
    }
    pair<int,int> replay(const Summary&s,const Trial&tr){
        int pos=0,passes=0,rows=0;
        while(pos<tr.chain.size()){
            int j=tr.chain[pos];bool match=true;passes++;
            for(;;){
                assert(s.retain[j]);rows++;
                if(match){assert(j==tr.chain[pos]);pos++;}
                int next=-1;
                for(int k:t.next[base+j])if(s.retain[k-base]){next=k-base;break;}
                if(next<0)break;
                if(match&&(pos==tr.chain.size()||tr.chain[pos]!=next))match=false;
                j=next;
            }
        }
        assert(rows>=tr.chain.size()&&rows<=s.kept&&passes<=tr.passes);
        return {rows,passes};
    }
    void run(int draw,ofstream& paths){
        auto tr=reference(draw);
        for(int j=0;j<tr.chain.size();j++)paths<<sid<<','<<draw<<','<<j<<','<<tr.chain[j]<<','<<tr.chosen[j]<<','<<(j+1==tr.chain.size())<<'\n';

        vector<Summary> alt;
        for(int m=0;m<NP;m++)alt.push_back(test(draw,Profile(m),tr));
        for(int j=0;j<n;j++){
            auto nested=[&](int a,int b){if(alt[a].retain[j])assert(alt[b].retain[j]);};
            nested(COND,PRIOR);nested(COND,PLAIN);nested(CTX,COND);nested(RICH,CTX);
            nested(RICH,RICHPLAIN);nested(EXACT,RICH);nested(COND,LOWCOST);nested(LOWCOST,PLAINMASS);
            nested(RICH,TOP8);nested(RICH,TOPONLY);nested(RICH,GROUP);nested(GROUP,INITPRIOR);
            nested(RICHPLAIN,INIT);nested(RICH,INITPRIOR);
        }
        for(int m=0;m<NP;m++){
            auto&s=alt[m];auto [charged,passes]=replay(s,tr);
            cout<<sid<<','<<draw<<','<<modeName[m]<<','<<tr.digest<<','<<s.kept<<','<<s.probe<<','<<s.eager<<','<<charged<<','<<passes<<'\n';
        }
    }
};
int main(int argc,char**argv){
    assert(argc==7);
    Tree t(argv);Draft draft(t,argv[4],argv[5]);
    string base=argv[6];
    ofstream o(base+".meta",ios::binary),paths(base+"_paths.csv");assert(o&&paths);
    int32_t fields[]{16,t.nodes,D,V,draft.width,draft.total,16};o.write((char*)fields,sizeof(fields));
    paths<<"request,draw,ordinal,node,token,bonus\n";
    cout<<"sid,draw,mode,digest,kept,probes,eager,predRows,predPasses\n";
    for(int sid=0;sid<t.trees;sid++){
        Replay r(draft,sid);r.metadata(o);
        for(int draw=0;draw<16;draw++)r.run(draw,paths);
        cout.flush();paths.flush();o.flush();
    }
}
