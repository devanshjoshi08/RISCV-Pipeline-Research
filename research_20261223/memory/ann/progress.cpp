#define BOUNDED
#include "lazy.cpp"
static constexpr int blocks=(dim+63)/64;
struct Volume{
 U points=0,first=0,grouped=0,deferred=0,last=0;
 void note(int length,Key lb,const Point& p,Key parent,Key future,Key cutoff){
    first+=length*(lb<p.before);
    grouped+=length*(lb<=parent);
    deferred+=length*(lb<=future);
    last+=length*(lb<=cutoff);
 }
};
struct Layers{
 int bits,order;array<int,dim> axis{};array<int,dim>base{},width{},high{};
 Layers(const Solver& model,int chunk,int permutation):bits(chunk),order(permutation){
    auto&rows=model.ix.data;
    array<double,dim> variance{};
    for(int j=0;j<dim;j++){
       base[j]=model.minV[j];width[j]=(model.maxV[j]-base[j])/16+1;high[j]=model.maxV[j];axis[j]=j;
       if(order){
          double sum=0,sq=0;for(auto&x:rows){double v=x[j];sum+=v;sq+=v*v;}
          variance[j]=sq-sum*sum/rows.size();
       }
    }
    if(order)stable_sort(axis.begin(),axis.end(),[&](int a,int b){return variance[a]>variance[b];});
 }
 void apply(Volume& v,const Row& q,const Row& row,const Point&p,Key after,Key future,Key cut)const{
    unsigned gain[blocks]{};
    for(int j=0;j<dim;j++){
      int axisId=axis[j],a=row[axisId],t=q[axisId];
      int w=width[axisId],m=base[axisId];
      int h=(a-m)/w,r=(a-m)%w;
      unsigned previous=0;
      for(int pass=bits;pass<=8;pass+=bits){
        int block=((pass-bits)*dim+bits*j)/512;
        int lo,hi;
        if(pass<=4){
           int x=1<<(4-pass);
           lo=m+(h&~(x-1))*w;hi=min(high[axisId],lo+x*w-1);
        }else{
           int x=1<<(8-pass);
           lo=m+h*w+(r&~(x-1));
           hi=min({hiLimit(m,h,w),high[axisId],lo+x-1});
        }
        int d=max({0,lo-t,t-hi});unsigned square=d*d;
        gain[block]+=square-previous;previous=square;
      }
    }
    v.points++;
    Key lb{0,p.value.second};
    for(int group=0;group<blocks;group++){
       v.note(1,lb,p,after,future,cut);
       lb.first+=gain[group];
    }
    ensure(lb==p.value,"final distance");
 }
 static int hiLimit(int base,int hi,int width){return base+(hi+1)*width-1;}
};
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);
 vector<Layers> layouts;
 for(int order:{0,1})for(int bits:{1,2,4,8})layouts.emplace_back(model,bits,order);
 cout<<"dim,n,ef,query,order,bits,rows,full,first,group,deferred,terminal\n";
 for(int i=5;i<argc;i++){
    int ef=atoi(argv[i]);int query=0;
    for(auto&q:ix.queries){
      auto t=model.exact(q,ef);
      for(auto& layout:layouts){
         Volume v;Key future=t.stop;
         for(auto it=t.steps.rbegin();it!=t.steps.rend();++it){
            for(auto&p:it->discovered)layout.apply(v,q,ix.data[p.value.second],p,it->after,future,t.stop);
            future=max(future,it->current);
         }
         cout<<dim<<","<<ix.cap<<","<<ef<<","<<query<<","<<layout.order<<","<<layout.bits<<","<<v.points<<","<<blocks*v.points<<","<<v.first<<","<<v.grouped<<","<<v.deferred<<","<<v.last<<"\n";
      }
      query++;
    }
    cout.flush();
 }
}
