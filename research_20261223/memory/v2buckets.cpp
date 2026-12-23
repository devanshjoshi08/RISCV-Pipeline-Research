// Screen active store-address collisions, including younger stores whose addresses
// resolve early. A fragment touches one aligned 8-byte or 16-byte region.
#include "qsample.h"
struct BucketStat {
#define QFIELDS(F) F(loads) F(stores) F(pieces) F(stpieces) F(active) F(active_older) F(active_high) F(max_active) F(candidates) F(older) F(younger) F(any) F(older_present) F(one) F(only_newer) F(actual) F(full) F(partial) F(misaligned) F(multimore) F(one_bad) F(one_count_bad) F(two_bad) F(two_count_bad) F(three_count_bad) F(four_count_bad) F(newer_cause) F(alias_cause) F(partial_cause) F(danger) F(extraprobe) F(one_ld_bad) F(two_ld_bad) F(three_ld_bad) F(peak1) F(peak2) F(peak3) F(raw100) F(raw200) F(slow2_uop) F(slow3_uop)
#define D(x) long long x=0;
    QFIELDS(D)
    static void header(){
        cout<<"trace,config,fragment,hashed,tail";
#define H(x) cout<<"," #x;
        QFIELDS(H)
        cout<<"\n";
    }
    void report(const string& id,int cfg,int frag,int hash,int tail)const{
        cout<<id<<","<<cfg<<","<<frag<<","<<hash<<","<<tail;
#define R(x) cout<<","<<x;
        QFIELDS(R)
        cout<<endl;
    }
};
struct BucketMonitor {
    int fragment,hashed,tail;
    int first=0;
    BucketStat stat;
    struct Extent {
        Op s;
        int lo=0,hi=0;
    };
    vector<Extent> index[512];
    vector<const Op*> live;
    BucketMonitor(int frag,int h,int t):fragment(frag),hashed(h),tail(t){}
    int key(u64 ea)const{
       u64 tag=ea/fragment;
       return (hashed?mix(tag):tag)&((4096/fragment)-1);
    }
    void run(const QSample& sample,int skip){
       auto& z=stat;
       for(auto& o:sample.ops){
          bool collect=o.n>skip;
          int q=o.addr;
          for(auto it=live.begin();it!=live.end();){
             if((*it)->retire+tail>=q){++it;continue;}
             auto& old=**it;
             for(u64 ea=old.ea;ea<old.ea+old.width;ea=(ea/fragment+1)*fragment){
                auto& b=index[key(ea)];
                auto prev=b.size();
                b.erase(remove_if(b.begin(),b.end(),[&](auto& x){return x.s.n==old.n && x.lo==int(ea-old.ea);}),b.end());
                require(prev==b.size()+1,"missing retire");
             }
             it=live.erase(it);
          }
          if(o.write) {
             live.push_back(&o);
             if(collect)z.stores++;
             for(u64 ea=o.ea;ea<o.ea+o.width;ea=(ea/fragment+1)*fragment){
                auto& b=index[key(ea)];
                Extent x{o,int(ea-o.ea),int(min(o.ea+o.width,(ea/fragment+1)*fragment)-o.ea)};
                auto it=lower_bound(b.begin(),b.end(),o.n,[](auto& y,int n){return y.s.n>n;});
                b.insert(it,x);if(collect)z.stpieces++;
             }
             continue;
          }
          if(!collect)continue;
          z.loads++;
          z.active+=live.size();
          z.active_older+=count_if(live.begin(),live.end(),[&](auto s){return s->n<o.n;});
          z.active_high+=live.size()>=48;
          z.max_active=max(z.max_active,(long long)live.size());
          bool slow[5]{},primary=false;
          int count=0;
          for(u64 ea=o.ea;ea<o.ea+o.width;ea=(ea/fragment+1)*fragment){
             u64 end=min(o.ea+o.width,(ea/fragment+1)*fragment);
             auto& b=index[key(ea)];int size=int(b.size());
             int older=0,actual=0,full=0,newer=0,prior=0;
             bool alias=false,first_overlap=false;
             for(int i=0;i<size;i++){
                auto& x=b[i];
                if(x.s.n>=o.n){newer++;continue;}
                older++;
                auto lo=x.s.ea+x.lo,hi=x.s.ea+x.hi;
                if(hi<=ea||lo>=end){alias=true;continue;}
                if(!actual){
                   actual=i+1;
                   if(lo<=ea&&hi>=end)full=actual;
                   first_overlap=actual==1;
                }
                prior++;
             }
             z.pieces++;count++;
             z.candidates+=size;z.older+=older;z.younger+=newer;
             z.any+=!!size;z.older_present+=!!older;z.one+=size==1;z.only_newer+=size&&!older;
             z.actual+=!!actual;z.full+=!!full;z.partial+=actual&&!full;
             z.misaligned+=(ea%fragment!=0||end-ea<static_cast<u64>(fragment));
             z.multimore+=prior>1;
             z.one_bad+=size&&full!=1;
             z.two_bad+=size&&(!full||full>2);
             for(int k=1;k<=4;k++){
                bool fail=(!full||full>k)&&(size>k||actual);
                if(fail)slow[k]=true;
                if(k==1)z.one_count_bad+=fail;
                if(k==2)z.two_count_bad+=fail;
                if(k==3)z.three_count_bad+=fail;
                if(k==4)z.four_count_bad+=fail;
             }
             bool fail=(!full||full>2)&&(size>2||actual);
             if(fail){
                if(actual&&!full)z.partial_cause++;
                else if(newer)z.newer_cause++;
                else if(alias)z.alias_cause++;
             }
             z.danger+=actual&&(!full||full>2);
             z.extraprobe+=size>1&&!first_overlap;
             primary|=!!actual;
          }
          z.one_ld_bad+=slow[1];z.two_ld_bad+=slow[2];z.three_ld_bad+=slow[3];
          z.slow2_uop+=slow[2]||count>1;
          z.slow3_uop+=slow[3]||count>1;
          z.raw100+=primary;z.raw200+=count>1;
       }
    }
};
int main(int argc,char**argv)try{
    require(argc>=6,"v2buckets SKIP END SETUP OPTIONS id=trace ...");
    int skip=stoi(argv[1]),end=stoi(argv[2]),setup=stoi(argv[3]),options=stoi(argv[4]);
    BucketStat::header();
    for(int i=5;i<argc;i++){
       string arg=argv[i];size_t pos=arg.find('=');string file=arg.substr(pos+1);
       QSample sample(setup);sample.ingest(file,end);
       for(int m=0;m<8;m++)if(options&(1<<m)){
          BucketMonitor bm(m&1?16:8,!!(m&2),m&4?16:0);
          bm.run(sample,skip);bm.stat.report(arg.substr(0,pos),setup,bm.fragment,bm.hashed,bm.tail);
       }
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
