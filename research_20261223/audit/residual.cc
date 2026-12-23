#include "tree_helpers.inc"
struct Fit{
    int k,fold;
    bool balanced;
    Ind order;
    vector<double> weight;
    F fullnorm,coldnorm;
    Fit(Tree&t,const F&p,int n,int f,bool b):k(n),fold(f),balanced(b),order(D),weight(D,1),fullnorm(V),coldnorm(V){
        vector<double> residual(D),energy(D);
        for(int u=0;u<t.nodes*t.trees;u++)if((u/t.nodes/2)%2!=fold&&!t.next[u].empty()){
            double xy=0,yy=0;
            for(int j=0;j<D;j++){xy+=double(p[u*D+j])*t.h[u*D+j];yy+=sq(p[u*D+j]);}
            for(int j=0;j<D;j++)residual[j]+=sq(double(t.h[u*D+j])-xy/yy*p[u*D+j]);
        }
        iota(order.begin(),order.end(),0);
        stable_sort(order.begin(),order.end(),[&](int a,int b){return residual[a]>residual[b];});
        if(b){
            for(int r=0;r<V;r++)for(int j=0;j<D;j++)energy[j]+=sq(t.weight[r*D+j]);
            double sum=accumulate(energy.begin(),energy.end(),0.),err=accumulate(residual.begin(),residual.end(),0.);
            for(int j=0;j<D;j++)weight[j]=clamp(sqrt((energy[j]/sum+1e-15)/(residual[j]/err+1e-15)),1./256.,256.);
        }
        for(int r=0;r<V;r++){
            double norm=0,cold=0;
            for(int j=0;j<D;j++)norm+=sq(t.weight[r*D+j]);
            for(int a=k;a<D;a++){
                int j=order[a];cold+=sq(t.weight[r*D+j])/weight[j];
            }
            fullnorm[r]=up(sqrt(norm));coldnorm[r]=up(sqrt(cold));
        }
    }
};
struct Query{
    Tree&t;
    F p;
    vector<Fit> fits;
    Query(Tree&tr,char*src):t(tr),p(t.nodes*t.trees*D){
        ifstream input(src,ios::binary);assert(input.read((char*)p.data(),p.size()*4)&&input.peek()==EOF);
        assert(t.nodes==63);
        for(int f:{0,1})for(int n:{0,16,64})for(bool b:{false,true})fits.emplace_back(t,p,n,f,b);
    }
    void run(int tree){
        int first=tree*t.nodes,n=t.nodes,fold=(tree/2)%2;
        Ind rows(n);iota(rows.begin(),rows.end(),first);
        auto ref=t.project(rows,1024);F prev(V*31);
        cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,31,V,D,1,p.data()+first*D,D,t.weight.data(),D,0,prev.data(),V);
        for(int i=0;i<31;i++){
            int u=first+i;assert(t.next[u].size()==2);int a=-1,b=-1;
            auto score=[&](int r){return r<0?-INFINITY:prev[i*V+r];};
            for(int r=0;r<V;r++)if(score(r)>score(a)){b=a;a=r;}else if(score(r)>score(b))b=r;
            assert(a==t.token[t.next[u][0]]&&b==t.token[t.next[u][1]]);
        }
        for(int sampling:{0,1}){
            Ind path,target;
            int leaf=0;
            for(int u=first;u>=0;){
                int i=u-first,win=-1;float best=-INFINITY;
                for(int k=0;k<V;k++){
                    float z=ref[i*V+k]+t.noise(u,k,sampling);
                    if(z>best){best=z;win=k;}
                }
                if(t.next[u].empty()){leaf++;break;}
                path.push_back(u);target.push_back(win);int nxt=-1;
                for(int v:t.next[u])if(t.token[v]==win)nxt=v;
                u=nxt;
            }
            for(auto&fit:fits)if(fit.fold==fold){
                vector<bool> unionMask(V);
                double sumAlpha=0,sumCos=0,sumRel=0,sumUncertainty=0,maxRatio=0;
                int candidates=0,firstWrong=0,reused=0;
                for(int a=0;a<path.size();a++){
                    int u=path[a],i=u-first;
                    const float*x=t.h.data()+u*D,*y=p.data()+u*D;
                    double xy=0,yy=0,full=0,draft=0;
                    for(int j=0;j<D;j++){full+=sq(x[j]);draft+=sq(y[j]);}
                    for(int index=fit.k;index<D;index++){
                        int j=fit.order[index];xy+=fit.weight[j]*double(x[j])*y[j];yy+=fit.weight[j]*sq(y[j]);
                    }
                    double alpha=xy/yy,cold=0,coldX=0;
                    vector<double> dx(D);
                    for(int j=0;j<D;j++)dx[j]=double(x[j])-alpha*y[j];
                    for(int index=fit.k;index<D;index++){
                        int j=fit.order[index];cold+=fit.weight[j]*sq(dx[j]);coldX+=fit.weight[j]*sq(x[j]);
                    }
                    sumAlpha+=alpha;sumRel+=sqrt(cold/coldX);sumCos+=xy/sqrt(coldX*yy);
                    double mu=(D+4)*0x1p-24;
                    double pad=mu/(1.-mu)*(sqrt(full)+abs(alpha)*sqrt(draft));
                    auto score=[&](int r){return ref[i*V+r]+t.noise(u,r,sampling);};
                    F hi(V);float fast=-INFINITY;int key=-1;
                    for(int r=0;r<V;r++){
                        double z=alpha*prev[i*V+r];
                        for(int index=0;index<fit.k;index++){
                            int j=fit.order[index];z+=dx[j]*t.weight[r*D+j];
                        }
                        double bound=(sqrt(cold)*fit.coldnorm[r]+pad*fit.fullnorm[r])*(1+1e-10)+1e-8;
                        sumUncertainty+=bound;
                        double ratio=abs(z-ref[i*V+r])/bound;
                        maxRatio=max(maxRatio,ratio);assert(ratio<=1);
                        float value=float(z)+t.noise(u,r,sampling);
                        if(value>fast){fast=value;key=r;}
                        hi[r]=nextafterf(float(z+bound),INFINITY)+t.noise(u,r,sampling);
                    }
                    assert(key>=0);firstWrong+=key!=target[a];
                    float threshold=score(key);
                    int final=-1;float best=-INFINITY;
                    for(int r=0;r<V;r++)if(hi[r]>=threshold){
                        candidates++;
                        reused+=unionMask[r];unionMask[r]=true;
                        if(score(r)>best){best=score(r);final=r;}
                    }
                    assert(final==target[a]);
                }
                int hits=count(unionMask.begin(),unionMask.end(),true);
                assert(hits+reused==candidates);
                double len=path.size(),rowBytes=2.*D,meta=2*fit.k+4;
                double single=(meta+8)/rowBytes+double(candidates)/(len*V);
                double optimistic=(meta+8*len)/rowBytes+(leaf?1.:double(hits)/V);
                double retained=(meta+4*(31+len))/rowBytes+(leaf?1.:double(hits)/V);
                cout<<D<<','<<tree<<','<<sampling<<','<<fit.k<<','<<fit.balanced<<','<<int(len)<<','<<leaf<<','<<firstWrong<<','<<sumAlpha/len<<','<<sumCos/len<<','<<sumRel/len<<','<<sumUncertainty/(len*V)<<','<<maxRatio<<','<<candidates<<','<<hits<<','<<single<<','<<optimistic<<','<<retained<<'\n';
            }
            cout.flush();
        }
    }
};
int main(int argc,char**argv){
    assert(argc==5);Tree t(argv);Query query(t,argv[4]);cout.precision(9);
    cout<<"D,tree,T,hot,balanced,internal,leaf,wrong,alpha,cosine,relative,meanBound,maxRatio,candidates,hits,single,optimistic,retained\n";
    for(int i=0;i<t.trees;i++)query.run(i);
}
