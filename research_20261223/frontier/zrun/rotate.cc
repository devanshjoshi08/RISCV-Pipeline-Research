#include "blind.hh"
using namespace blind;
U bytes(U value){U n=1;while(value>=128){value>>=7;n++;}return n;}
U extra(U x,U base){return x<base?0:bytes(x-base);}
U cost(U scheme,U l,U m,U z){
 if(scheme==6)return 6+extra(l,255)+extra(m-3,255);
 if(scheme==3&&l<8&&m<19&&z<65536)return 3;
 return 4+extra(l,scheme==3?15:31)+extra(m-3,63)+extra(z,(1<<21)-1);
}
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U kind:{3,4,6}){
  U64 over=0,maxover=0,overcap=0,maxcap=0,written=0,total=0,maxskew=0,guard=0;
  for(auto b:blocks){
   Summary r;
   U occupied=0,y=0,skipped=0;
   for(U i=b.first;i<b.last;i++){
    auto [l,m,d,c]=op[i];U z=r.consume(c,c?0:d).name();
    U width=cost(kind,l,m,z);written+=width;
    occupied+=width+l;y+=l+m;
    if(y>occupied)skipped=max(skipped,y-occupied);
   }
   occupied+=b.stop-b.start-y;y=b.stop-b.start;
   assert(occupied+skipped>=y);
   total+=occupied;U e=occupied+skipped-y;
   over+=e;maxover=max(maxover,U64(e));
   if(occupied+skipped>131072){e=occupied+skipped-131072;overcap+=e;maxcap=max(maxcap,U64(e));}
  }
  cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<kind<<","<<total<<","<<written<<","<<over<<","<<maxover<<","<<overcap<<","<<maxcap<<"\n";
 }
}
