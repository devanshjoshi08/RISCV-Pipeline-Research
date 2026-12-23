#define COLD
#include <memory>
#include "dot.cpp"

// Spot check immediate first use. Remap fresh address range over existing data.
// Benchmark full kernel WITHOUT aliases warmed by pre-touch.
struct Views{
 Map &m;
 U *own;
 vector<Row> refs;
 Views(Map&a):m(a){
    refs.reserve(a.n);
    if((own=(U*)mmap(nullptr,m.span,PROT_NONE,MAP_PRIVATE|MAP_ANON,-1,0))==MAP_FAILED)abort();
    for(int i=0;i<m.n;i++){
       U *k=own+size_t(i)*(m.p+m.q+m.pad)*2048,*tail=k+size_t(m.p)*2048;
       need(mmap(k,size_t(m.p)*page,PROT_READ,MAP_SHARED|MAP_FIXED,m.fd,0)==k,"coldprefix");
       need(mmap(tail,size_t(m.q)*page,PROT_READ,MAP_SHARED|MAP_FIXED,m.fd,off_t(m.p+i*m.q)*page)==tail,"coldtail");
       refs.push_back({k,tail});
    }
 }
 ~Views(){need(munmap(own,m.span)==0,"uncold");}
};
static void measure(int n,int p,int tail,int pad,mt19937&prng){
 Map m(n,p,tail,pad);
 vector<float> query(n*H*D);
 for(size_t k=0;k<query.size();k++)query[k]=float(int(scramble(k+1000000)&65535)-32768)/32768;
 vector<int> modes{0,1,2};
 for(int count:{1,T}){
    vector<float> out(n*H*(p+tail)*count),ref(out.size());
    auto f=count==T?kernel<T>:kernel<1>;
    f(m,2,1,query.data(),ref.data());
    for(int trial=-1;trial<env("REPEAT",7);trial++){
       shuffle(modes.begin(),modes.end(),prng);
       for(auto mode:modes){
          U t0,t1,t2,t3,t4;
          rusage base{},mapped{},cold{},warm{},done{};
          getrusage(RUSAGE_SELF,&base);t0=stamp();
          {
            unique_ptr<Views> v;
            if(mode!=2){
              v=make_unique<Views>(m);
              swap(v->refs,m.alias);
            }
            t1=stamp();getrusage(RUSAGE_SELF,&mapped);
            auto invoke=[&](){
               if(mode==0)f(m,0,1,query.data(),out.data());
               if(mode==1)f(m,1,1,query.data(),out.data());
               if(mode==2)f(m,2,1,query.data(),out.data());
            };
            U a=stamp();invoke();t2=stamp()-a;getrusage(RUSAGE_SELF,&cold);
            assert(memcmp(out.data(),ref.data(),out.size()*4)==0);
            a=stamp();invoke();t3=stamp()-a;getrusage(RUSAGE_SELF,&warm);
            assert(memcmp(out.data(),ref.data(),out.size()*4)==0);
            t4=stamp();
            if(v)swap(v->refs,m.alias);
          }
          t4=stamp()-t4;getrusage(RUSAGE_SELF,&done);
          if(trial>=0)cout<<n<<","<<p<<","<<tail<<","<<pad<<","<<count<<","<<trial<<","<<mode<<","<<t1-t0<<","<<t2<<","<<t3<<","<<t4<<","<<mapped.ru_minflt-base.ru_minflt<<","<<cold.ru_minflt-mapped.ru_minflt<<","<<warm.ru_minflt-cold.ru_minflt<<","<<done.ru_majflt-base.ru_majflt<<"\n";
       }
    }
 }
}
int main(int argc,char**argv){
 page=getpagesize();assert(page==16384);
 cout<<"batch,prefix,tail,pad,count,trial,mode,prepare,cold,warm,destroy,fmap,fcold,fwarm,fmaj\n";
 mt19937 gen(env("SEED",79));
 for(int i=1;i<argc;i++){int n,p,q,g;assert(sscanf(argv[i],"%d:%d:%d:%d",&n,&p,&q,&g)==4);measure(n,p,q,g,gen);}
}
