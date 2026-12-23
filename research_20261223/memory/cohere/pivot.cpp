#define MID
#include "index.cpp"
template<int k>
__attribute__((noinline)) static U query(const Page* pages,I n,Layout l,const Key* q,I count,int len,int pivot){
 U digest=0;
 I j=0;
 for(I t=0;t<count;t++){
   auto p=pages[j].word;
   Key key=q[t];
   bool left=lt<k>(p+l.key(pivot),key);
   int lo=left?pivot+1:0,hi=left?len-1:pivot;
   while(lo<hi){
      int m=(lo+hi)/2;
      bool small=lt<k==2?2:0>(p+l.key(m),key);
      hi=small?hi:m;
      lo=small?m+1:lo;
   }
   U value=p[l.data(lo)];
   digest=digest*193+value;
   j=I(value)&(n-1);
 }
 return digest;
}
int main(int argc,char**argv){
 I seed=env("SEED",276);mt19937 gen(seed);
 auto work=array{query<0>,query<0>,query<0>,query<2>,query<3>,query<4>};
 vector<int> modes{0,1,2,3,4,5};
 vector<Layout> layouts{{3,3,5,3,0},{4,3,6,3,1},{4,2,4+2*count_per_page,1,2}};
 cout<<"pages,layout,len,root,offset,trial,mode,lookups,cpu,wall,check\n";
 for(int i=1;i<argc;i++){
   I n=stoul(argv[i]);assert(n&&n<=8192&&(n&(n-1))==0);
   auto* pages=new Page[n];
   I count=env("COUNT",12288);vector<Key> q(count);
   vector<int> lengths{155,157,159,161,163,165,167,169};
   for(int t=-1;t<env("REPEAT",7);t++){
     shuffle(layouts.begin(),layouts.end(),gen);
     for(auto l:layouts){
        fill(pages,n,l,seed);
        shuffle(lengths.begin(),lengths.end(),gen);
        for(int len:lengths){
           mt19937 queries(seed+I(t+1)*331+len);
           for(auto& x:q)x=target(queries()%len);
           shuffle(modes.begin(),modes.end(),gen);
           U ref=0;
           for(int mode:modes){
             int root=len/2-(mode==1)+(mode==2);
             U c=now(CLOCK_THREAD_CPUTIME_ID),w=now();
             U value=work[mode](pages,n,l,q.data(),count,len,root);
             w=now()-w;c=now(CLOCK_THREAD_CPUTIME_ID)-c;
             if(!ref)ref=value;assert(value==ref);
             if(t>=0)cout<<n<<","<<l.id<<","<<len<<","<<root<<","<<((l.key(root)&7)*8)<<","<<t<<","<<mode<<","<<count<<","<<c<<","<<w<<","<<value<<"\n";
           }
        }
     }
   }
   delete[]pages;cout.flush();
 }
}
