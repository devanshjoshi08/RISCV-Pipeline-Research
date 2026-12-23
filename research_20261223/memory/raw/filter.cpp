#include "model.hh"
#include <bitset>
using U=u64;
using N=long long;
static U overlap(const Op&l,const Op&s){
   U top=min(l.ea+l.width,s.ea+s.width),bot=max(l.ea,s.ea);
   if(bot>=top)return 0;
   U cnt=top-bot;
   return (cnt==64?~U(0):((U(1)<<cnt)-1))<<(bot-l.ea);
}
static U mask(const Op&o){return o.width==64?~U(0):((U(1)<<o.width)-1);}
static U mixraw(U x){
  x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;
  x*=0x94d049bb133111ebULL;x^=x>>31;return x;
}
struct Word {
   int a,b;
};
struct Frags{
   int n=0; Word w[64];
   inline void gen(const Op&o,int shift,U needed){
      n=0;
      while(needed){
        int lo=__builtin_ctzll(needed);
        U word=(o.ea+lo)>>shift;
        int upto=int(((word+1)<<shift)-o.ea);
        needed=upto>=64?0:needed&(~U(0)<<upto);
        U h=mixraw(word);
        w[n++]={int(h&65535),int(h>>32&65535)};
      }
   }
};
struct Row{
   int id=0,n=0;
   bool hazard=false,any=false,overflow=false;
   bitset<256> a[3]{},b[3]{};
};
struct Totals {
   static constexpr int CAP=32;
   int shift=3;
   Row tags[128];
   int A[4][1024]{},B[4][1024]{};
   N loads=0,stores=0,used=0,affected=0,issued=0,total=0,peak=0,updates=0,multi=0,fanout=0,writes=0;
   N cap32=0,truePos=0,simple=0,over=0,shadow=0,tail=0,covered=0;
   N Y[4]{},D[3]{},F[3]{},YG[4]{};
   int count=0,live=0;
   void execute(QSample&q,int n,int warm){
      ByStore by(q,n);
      int end=0,start=0,last=0,next=-1,created=0;
      for(auto&o:q.ops){end=max(end,o.retire);if(o.n<=warm)start=max(start,o.retire);}
      tail=end-start;
      for(auto&o:q.ops){
         bool counted=o.n>warm;
         int id=by.ord[o.n],t=o.addr;
         int dt=max(0,t-start)-max(0,last-start);
         total+=N(dt)*count;
         cap32+=dt*(count>=32);
         if(dt)peak=max(peak,N(count));
         last=t;
         if(next!=t){next=t;created=0;}
         Frags f;
         if(o.write){
            stores+=counted;
            Row&r=tags[id%128];
            if(!r.id)continue;
            require(r.id==id,"tag");
            f.gen(o,shift,mask(o));
            bool dd[3]{},yy[4]{};
            for(int k=0;k<f.n;k++){
              auto [a,b]=f.w[k];
              for(int h=0;h<3;h++){
                 int bit=(64<<h)-1;
                 dd[h]|=r.a[h][a&bit]&&r.b[h][b&bit];
              }
              for(int h=0;h<4;h++){
                 int bit=(128<<h)-1;
                 yy[h]|=A[h][a&bit]>=id&&B[h][b&bit]>=id;
              }
            }
            if(counted){
               used++;over+=r.overflow;
               truePos+=r.hazard;simple+=r.any;shadow+=r.any&&!r.hazard;
               for(int h=0;h<4;h++){
                  require(!r.hazard||yy[h],"YLA false negative");
                  Y[h]+=yy[h];
                  YG[h]+=yy[h]&&!dd[min(2,h)];
               }
               for(int h=0;h<3;h++){
                  require(!r.hazard||dd[h],"row false negative");
                  D[h]+=dd[h];
                  F[h]+=dd[h]||r.overflow;
               }
            }
            count--;if(!r.overflow)live--;
            r=Row{};
            continue;
         }
         loads+=counted;
         U needed=mask(o),prev=0;
         int passed=0;
         for(int j=id-1;j>=max(1,id-QSample::SQ);j--){
            auto&p=*by.stores[j];
            if(p.retire<=t)break;
            U cover=overlap(o,p);
            if(p.addr<=t){needed&=~cover;continue;}
            if(!needed){covered+=counted;break;}
            if(prev!=needed){
               f.gen(o,shift,needed);
               prev=needed;
            }
            Row&r=tags[j%128];
            if(!r.id){
              r.id=j;r.overflow=live>=CAP;count++;if(!r.overflow)live++;
              created++;
              if(counted){updates++;multi+=created>2;}
            }
            require(r.id==j,"concurrent");
            if(!passed++ && counted)issued++;
            r.n++;r.hazard|=bool(cover&needed);r.any|=bool(cover);
            if(counted)writes+=f.n;
            for(int k=0;k<f.n;k++){
               auto [a,b]=f.w[k];
               for(int h=0;h<3;h++){
                  int bit=(64<<h)-1;
                  r.a[h].set(a&bit);r.b[h].set(b&bit);
               }
               if(passed==1){
                 for(int h=0;h<4;h++){
                    int bit=(128<<h)-1;
                    A[h][a&bit]=max(A[h][a&bit],j);
                    B[h][b&bit]=max(B[h][b&bit],j);
                 }
               }
            }
         }
         if(counted){
            affected+=passed;fanout+=passed>8;
         }
      }
      require(!live&&!count,"unresolved");
   }
   void print(string name){
     cout<<name;
     for(N x:{loads,stores,issued,affected,fanout,tail,total,peak,cap32,updates,multi,writes,used,over,truePos,simple,shadow,covered})cout<<","<<x;
     for(N x:Y)cout<<","<<x;
     for(N x:D)cout<<","<<x;
     for(N x:F)cout<<","<<x;
     for(N x:YG)cout<<","<<x;
     cout<<endl;
   }
};
int main(int argc,char**argv)try{
   cout<<"trace,loads,stores,issued,relations,fanout8,cycles,volume,peak,cap32,alloc,alloc3,writes,used,overflow,hazard,simple,shadow,covered,Y128,Y256,Y512,Y1024,D64,D128,D256,F64,F128,F256,Y128only,Y256only,Y512only,Y1024only"<<endl;
   int n=stoi(argv[1]),warm=stoi(argv[2]),cfg=stoi(argv[3]);
   for(int i=4;i<argc;i++){
      string name(argv[i]);auto pos=name.find('=');
      QSample q(cfg);ingest(q,name.substr(pos+1),n);
      Totals x;if(getenv("WORD_SHIFT"))x.shift=atoi(getenv("WORD_SHIFT"));
      x.execute(q,n,warm);x.print(name.substr(0,pos));
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
