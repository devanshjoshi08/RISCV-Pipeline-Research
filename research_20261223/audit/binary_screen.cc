#include "tree_helpers.inc"
#include "reject_rng.hh"
enum Variant{PAIR,PAIR_GUARD,RICH,RICH_GUARD,COUNT};
const char* titles[]={"pair_exact","pair_guarded","rich_exact","rich_guarded"};
int main(int argc,char**argv){
    assert(argc==5);
    Tree t(argv);assert(t.nodes==63);
    string file=argv[4];
    ifstream meta(file+".meta",ios::binary);
    auto read=[&](auto&v){assert(meta.read((char*)&v,sizeof(v)));};
    int header[]={16,63,D,V,2,31,16};
    for(int a:header){int b;read(b);assert(a==b);}
    ifstream check(file+"_paths.csv");string first;getline(check,first);
    int a,b,k,l,j,x;char comma;
    vector<Ind> observed(256);
    while(check>>a>>comma>>b>>comma>>k>>comma>>l>>comma>>j>>comma>>x){
        assert(observed[16*a+b].size()==k);observed[16*a+b].push_back(l);
    }
    cout<<"D,sid,draw,mode,needed,kept,active,queries,macRows,both,neither\n";
    for(int sid=0;sid<16;sid++){
        int base=sid*63;
        Ind order(63);iota(order.begin(),order.end(),base);auto ref=t.project(order,1024);
        int mask[16][COUNT][31]{},cost[31]{};
        for(int i=0;i<31;i++){
            int m,len;read(m);read(len);cost[i]=m;
            int u=base+i;
            Ind ids(m);vector<double> e(m),lo(m),hi(m),q(m);double Q[2],uniform[16][2];
            for(int k=0;k<m;k++){read(ids[k]);read(q[k]);}
            for(auto&v:Q)read(v);
            for(auto&row:uniform)for(auto&v:row)read(v);
            int left=ids[0],right=ids[1];
            assert(left==t.token[t.next[u][0]]&&right==t.token[t.next[u][1]]);
            // Accumulate one signed contrast without materializing a ratio or either target probability.
            float delta=0;
            for(int r=0;r<D;r++)delta+=(t.weight[right*D+r]-t.weight[left*D+r])*t.h[u*D+r];
            double truth=double(ref[i*V+right])-ref[i*V+left];
            double uncertainty=t.gap(u,right)+t.gap(u,left)+1e-8;
            assert(abs(delta-truth)<uncertainty);
            double origin=0,S=0,Slo=0;
            for(int j=0;j<m;j++){
                int id=ids[j];float z=cblas_sdot(D,t.h.data()+u*D,1,t.weight.data()+id*D,1);
                if(!j)origin=z;
                double gap=t.gap(u,id)+1e-8;
                lo[j]=exp(z-origin-gap);hi[j]=exp(z-origin+gap);e[j]=exp(ref[i*V+id]-origin);
                assert(lo[j]<=e[j]&&hi[j]>=e[j]);
                S+=e[j];Slo+=lo[j];
            }
            for(int draw=0;draw<16;draw++){
                double u0=uniform[draw][0],u1=uniform[draw][1];
                auto&plan=mask[draw];
                // Precomputable on the proposal side. Do not form 1-q0/Q0 by subtraction.
                double t0=log(Q[1]+q[0]*(1-u0))-log(u0*q[0]);
                double t1=log(q[1])-log(u0*q[0])+log1p(u1*q[0]*(1-u0)/Q[1]);
                assert(t1<t0);
                plan[PAIR][i]=(truth<t0)+2*(truth>t1);
                plan[PAIR_GUARD][i]=(delta-uncertainty<t0)+2*(delta+uncertainty>t1);
                for(int g=0;g<2;g++){
                    const vector<double>&low=g?lo:e;
                    const vector<double>&high=g?hi:e;
                    double firstThreshold=(g?Slo:S)/Q[0];
                    double L=max(firstThreshold,low[0]/(u0*q[0]));
                    double X=0,Y=0;
                    for(int a=0;a<m;a++){
                        if(a)X+=max(0.,low[a]-L*q[a]);
                        Y+=max(0.,L*q[a]-high[a]);
                    }
                    double r0=high[0]/q[0],r1=high[1]/q[1];
                    double t=L+u1*max(X,Y)/Q[1];
                    double safety=g?1.-1e-8:1.;
                    plan[g?RICH_GUARD:RICH][i]=(r0>u0*firstThreshold*safety)+2*(r1>t*safety);
                }
                assert(!(plan[PAIR][i]&~plan[PAIR_GUARD][i]));
                assert(!(plan[RICH][i]&~plan[RICH_GUARD][i]));
                assert(!(plan[RICH][i]&~plan[PAIR][i]));
            }
        }
        for(int draw=0;draw<16;draw++)for(int mode=0;mode<COUNT;mode++){
            int kept=0,active=0,queries=0,both=0,neither=0;
            bool live[63]{true};
            for(int i=0;i<63;i++)if(live[i]){
                ++kept;if(i>=31)continue;
                ++active;int take=mask[draw][mode][i];both+=take==3;neither+=!take;
                queries+=mode<=PAIR_GUARD?2:cost[i];
                for(int k=0;k<2;k++)if(take&(1<<k))live[t.next[base+i][k]-base]=true;
            }
            auto &path=observed[16*sid+draw];assert(!path.empty());for(int x:path)assert(live[x]);
            cout<<D<<','<<sid<<','<<draw<<','<<titles[mode]<<','<<path.size()<<','<<kept<<','<<active<<','<<queries<<','<<(mode<=PAIR_GUARD?active:queries)<<','<<both<<','<<neither<<'\n';
        }
    }
}
