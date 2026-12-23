// Cheap conditional variants. Reuse fixtures and dense code from test.cc.
#define main captured_main
#include "test.cc"
#undef main
struct Fast: Archive{
 enum Strategy{BASE,MASS,GLOBAL,ACTIVE,TWICE,BISECT,VARIANTS};
 static constexpr double R=1-1e-10;
 static double slope(const Att&a,int n,double W,int k,double h,double r,bool sharpen){
     double slope=0;
     // Over the interval to the relaxed crossing, all f_j (j<=k) are at
     // most r. Known terms with hi>=r*q have zero slope in these steps.
     for(int j=0;j<=k;j++){
         double movable=a.Q[j]-W;
         if(sharpen)for(int t=j;t<n;t++)if(a.hi[t]>=(1+1e-12)*r*a.q[t])movable-=a.q[t];
         double next=(1+max(0.,movable)*slope)/a.Q[j];
         assert(next+1e-10>=slope*(1-W/a.Q[j]));
         if(j==k)return (slope+h*(next-slope))*(1+1e-10);
         slope=next;
     }
     assert(false);return 0;
 }
 void fast(int s,int d,const I&path,ofstream& out){
    for(int scope:{0,1,2}){
        vector<I> yes(VARIANTS,I(N,0));for(auto&v:yes)v[0]=1;
        I checked(VARIANTS),cost(VARIANTS),raised(VARIANTS);
        for(int i=0;i<M;i++){
            if(!yes[BASE][i])continue;
            const auto&a=data[i];
            int n=(scope==0?K:scope==1?a.ctx:int(a.id.size()));
            double W=max(0.,a.Q[0]-accumulate(a.q.begin(),a.q.begin()+n,0.));
            for(int mode=0;mode<VARIANTS;mode++)if(yes[mode][i]){
                double L=0,z=0;
                for(int k=0;k<K;k++){
                    double u0=u(2,s,i,k,d);
                    double ratio=a.lo[k]/a.q[k],high=a.hi[k]/a.q[k];
                    double next=L;
                    for(int v=k;v<n;v++)next+=max(0.,a.lo[v]-L*a.q[v])/a.Q[k];
                    if(mode!=BASE)next+=max(0.,z-L*W)/a.Q[k];
                    double value=L+u0*(next-L);
                    if(mode>=GLOBAL&&k>=2)value=max(value,decision(a,n,a.lo,k,u0,z,W));
                    yes[mode][kids[i][k]]=high>=value*R;
                    L=max(next,k?ratio:ratio/u0);
                    if(mode==BASE||k==K-1)continue;
                    if(k==0){
                        z=max(0.,R*ratio*a.Q[0]/u0-accumulate(a.hi.begin(),a.hi.begin()+n,0.));continue;
                    }
                    if(mode==MASS)continue;
                    checked[mode]++;
                    auto evaluate=[&](double v){cost[mode]++;return decision(a,n,a.hi,k,u0,v,W);};
                    double f=evaluate(z);
                    if(f>=ratio*R)continue;
                    raised[mode]++;
                    if(mode==BISECT){
                        double upper=ratio*a.Q[0]*(1+1e-9);assert(evaluate(upper)>=ratio*R&&upper>=z);
                        for(int j=0;j<48;j++){
                            double t=.5*(z+upper);
                            if(evaluate(t)<ratio*R)z=t;else upper=t;
                        }
                    }else{
                        double h=slope(a,n,W,k,u0,ratio,mode>=ACTIVE);
                        z+=(ratio*R-f)/h;
                        if(mode==TWICE)z+=max(0.,ratio*R-evaluate(z))/h;
                        assert(decision(a,n,a.hi,k,u0,z,W)<=ratio*(1+1e-9));
                    }
                }
            }
            for(int j:kids[i])for(int v=1;v<VARIANTS;v++)assert(yes[v][j]<=yes[v-1][j]);
        }
        out<<s<<','<<d<<','<<scope<<','<<path.size();
        for(int j=0;j<VARIANTS;j++){
            for(int k:path)assert(yes[j][k]);
            out<<','<<accumulate(yes[j].begin(),yes[j].end(),0);
        }
        out<<','<<checked[GLOBAL]<<','<<raised[GLOBAL]<<'\n';
    }
 }
};
int main(int argc,char**argv){
    assert(argc==5);Fast x;x.open(argv[1],argv[2],stoi(argv[3]));
    ofstream out(argv[4]);assert(out);
    cout<<"request,draw,ordinal,node,token,bonus\n";
    out<<"sid,draw,scope,needed,base,mass,global,active,twice,bisect,checked,raised\n";
    for(int s=0;s<16;s++){
        x.next(s);x.prepare(s);
        for(int d=0;d<16;d++)x.fast(s,d,x.reference(s,d),out);
        out.flush();cout.flush();
    }
}
