#include "bank.h"
struct Bundle {
  int t=0,n=0,use=0;
  RowAddress x[3]{};
};
struct Screen {
  int loads=0;
  vector<Bundle> bundles;
  void collect(const QSample& q,int skip){
     Bundle b{};
     auto close=[&](){if(b.n>1)bundles.push_back(b);b={};};
     for(auto& o:q.ops)if(!o.write){
        if(o.n>skip)loads++;
        RowAddress a{o.ea,o.width};if(!a.valid)continue;
        if(o.addr!=b.t){close();b.t=o.addr;}
        require(b.n<3,"load cap");
        if(o.n>skip)b.use|=1<<b.n;
        b.x[b.n++]=a;
     }
     close();
  }
  void run(const string& id,int cfg,int mode,int threshold,int seed)const{
     BankMap map(mode,threshold,seed);
     long losses=0,moves=0,moved_banks=0,moves_warm=0;
     for(auto& b:bundles){
        int grant[3]{};
        for(int i=0;i<b.n;i++){
           int lanes=map.index(b.x[i]);
           bool accept=true;
           for(int j=0;j<i;j++)if((grant[j]&lanes)&&b.x[i].set!=b.x[j].set)accept=false;
           grant[i]=accept?lanes:0;
           losses+=!accept&&((b.use>>i)&1);
        }
        int change=map.train(b.x,b.n,b.t,12);
        if(change){
           if(b.use){moves++;moved_banks+=popcount(unsigned(change));}
           else moves_warm++;
        }
     }
     auto pos=id.find(':');
     cout<<id.substr(0,pos)<<","<<id.substr(pos+1)<<","<<cfg<<","<<mode<<","<<threshold<<","<<seed<<","<<loads<<","<<losses<<","<<moves<<","<<moved_banks<<","<<moves_warm<<endl;
  }
};
int main(int argc,char**argv)try{
  require(argc>=4,"v2adapt SKIP CONFIG stage:name=file...");
  int skip=stoi(argv[1]),cfg=stoi(argv[2]);
  BankMap::init();
  cout<<"stage,trace,cfg,mode,threshold,seed,loads,lost,moves,moved_banks,moves_warm"<<endl;
  for(int i=3;i<argc;i++){
     string arg=argv[i],name=arg.substr(0,arg.find('=')),stage=name.substr(0,name.find(':'));
     int end=stage=="v2"?2000000:stage=="phase2"?1800000:2400000;
     QSample q(cfg);q.ingest(arg.substr(arg.find('=')+1),end);
     Screen s;s.collect(q,skip);
     s.run(name,cfg,0,0,1234567);
     for(int m:{0,1,2,4,7})for(int threshold:{8,24,64,128})s.run(name,cfg,m,threshold,1234567);
  }
  return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
