#define BOUNDED
#include "lazy.cpp"
#include <map>
using I=long long;
using Stats=map<string,array<U,5>>;
using Profile=map<string,unsigned>;
constexpr int den=16;
static unsigned up(I x,I y){
 ensure(y>0,"division");return x<=0?0:unsigned((x+y-1)/y);
}
struct Features{
 array<I,dim> a{},r{},upper{};
 I norm=0,cross=0,res=0;
};
struct Dual{
 vector<Features> data;
 I minN=1ll<<60,maxN=0;
 Dual(Solver&m){
   array<int,dim> card{};
   for(auto& x:m.ix.data){
      auto& f=data.emplace_back();
      for(int j=0;j<dim;j++){
         int offset=dim==784?0:m.minV[j],w=dim==784?16:(m.maxV[j]-offset)/16+1;
         int v=x[j],h=(v-offset)/w;
         I a=f.a[j]=offset+w*h,r=f.r[j]=v-a;
         card[j]=max(card[j],h+1);
         I R=f.upper[j]=dim==784?15:min(w-1,m.maxV[j]-int(a));
         f.norm+=v*v;f.cross+=a*r;f.res+=(2*r-R)*(2*r-R);
      }
      minN=min(minN,f.norm);maxN=max(maxN,f.norm);
   }
   double spare=0;
   for(auto x:card)spare+=4-log2(x);
   cerr<<"dimension "<<dim<<" global norm "<<minN<<" "<<maxN<<" upper nibble radix headroom "<<spare<<" bits\n";
 }
 Profile calc(const Row&q,const Point&p)const{
    auto& f=data[p.value.second];
    Profile ans;
    I base=0,proj=0,neg=0,pos=0;
    for(int j=0;j<dim;j++){
       I a=f.a[j],R=f.upper[j],d=I(q[j])-a;
       I b=clamp(d,I(0),R);
       base+=(d-b)*(d-b);proj+=b*a;
       if(b<R)pos+=a*a;
       if(b>0)neg+=a*a;
    }
    ensure(base==p.bound[dim==784?1:4],"reference");
    I diff=f.cross-proj,available=diff>0?pos:neg;
    ans["base"]=base;
    ans["clip"]=base+(diff?up(diff*diff,available):0);
    auto update=[&](string name,I adjusted){
       ans[name]=max({ans[name],unsigned(base),up(adjusted,den)});
    };
    int sign=diff>0?-1:1;
    for(I scale: {1,2,4,8,12,15,16,24,32,48,64,96,128,192}){
       I t=scale*sign,ph=-t*f.cross,pr=-scale*f.res;
       for(int j=0;j<dim;j++){
          I a=f.a[j],R=f.upper[j],d=I(q[j])-a;
          I c=clamp((2*den*d-t*a+den)/(2*den),I(0),R);
          ph+=den*(d-c)*(d-c)+t*a*c;
          I div=den+4*scale;
          I b=clamp((den*d+2*scale*R+div/2)/div,I(0),R);
          pr+=den*(d-b)*(d-b)+scale*(2*b-R)*(2*b-R);
       }
       update("cross",ph);update("radial",pr);
       if(scale==4||scale==8)update("cross2",ph);
       if(scale==32||scale==64)update("radial2",pr);
    }
    for(I t:{-15,-12,-8,-4,-2,-1,1,2,4,8,16,32}){
      I pn=0,div=den+t;
      for(int j=0;j<dim;j++){
        I a=f.a[j],R=f.upper[j],v=q[j];
        I c=clamp((den*v+div/2)/div,a,a+R);
        pn+=den*(v-c)*(v-c)+t*c*c;
      }
      update("norm",pn-t*f.norm);
      update("publicnorm",pn-t*(t>0?maxN:minN));
    }
    ans["all"]=max({ans["norm"],ans["radial"],ans["cross"],ans["clip"]});
    ans["publicnorm"]=max(ans["publicnorm"],ans["base"]);
    for(auto& [name,s]:ans)ensure(s<=p.value.first,"overestimate");
    return ans;
 }
};
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));Solver model(ix);Dual bound(model);
 cout<<"dim,query,ef,label,rows,group,deferred,exact,totalgap\n";
 for(int e=5;e<argc;e++){
    int ef=atoi(argv[e]);int id=0;
    for(auto&q:ix.queries){
       auto t=model.exact(q,ef);
       Stats stats;Key later=t.stop;
       for(auto it=t.steps.rbegin();it!=t.steps.rend();++it){
          for(auto&p:it->discovered){
             auto score=bound.calc(q,p);
             for(auto& [name,s]:score){
                auto&v=stats[name];Key low{s,p.value.second};
                v[0]++;v[1]+=low<=it->after;v[2]+=low<=later;v[3]+=p.value<=later;v[4]+=p.value.first-s;
             }
          }
          later=max(later,it->current);
       }
       for(auto& [name,v]:stats){
          cout<<dim<<","<<id<<","<<ef<<","<<name;
          for(auto x:v)cout<<","<<x;
          cout<<"\n";
       }
       id++;
    }
    cout.flush();
 }
}
