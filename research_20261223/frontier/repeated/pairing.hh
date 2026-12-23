struct Form {int a,b;};
static const Form rows[]={{1,0},{0,1},{1,-1},{1,1},{2,-1},{1,-2},{2,1},{1,2},{3,1},{1,3},{3,-1},{1,-3},{3,2},{2,3},{3,-2},{2,-3}};
constexpr int NC=sizeof(rows)/sizeof(Form),NP=6;
struct Bits {
   int width=0,naf=0,maxn=0,any=0,total=0;
   static Bits coding(int x){
      Bits q;q.width=x?1+int(bit_width(unsigned(x>=0?x:~x))):0;
      int b=abs(x),i=0;
      if(b)q.any=1;
      while(b){
         if(b&1){q.naf|=1<<i;q.maxn++;q.total++;b+=(b&3)==3?1:-1;}
         i++;b>>=1;
      }
      return q;
   }
};
struct Packed {int c[NP]={};};
static const char* names[NP]={"bits","nibbles","terms","planes","scalar","g4"};
static Packed estimate(const float* a,const float* b,int n,Form v,int g){
   static vector<Bits> table=[]{
     vector<Bits> t;for(int j=-768;j<=768;j++)t.push_back(Bits::coding(j));return t;
   }();
   Packed r;
   for(int q=0;q<n;q+=g){
      int width=0,terms=0,plane=0,active=0;
      for(int k=q;k<q+g;k++){
         int p=v.a*int(a[k])+v.b*int(b[k]);auto x=table[p+768];
         width=max(width,x.width);terms=max(terms,x.maxn);plane|=x.naf;
         r.c[4]+=x.total;active|=x.any;
         if(k%4==3){r.c[5]+=active;active=0;}
      }
      r.c[0]+=width;r.c[1]+=(width+3)/4;r.c[2]+=terms;r.c[3]+=popcount(unsigned(plane));
   }
   return r;
}
static void cost(int l,const F& x,int n,int out,string op){
    if(op=="self_attn.k_proj"||op=="self_attn.v_proj"||op=="mlp.up_proj")return;
    if(op=="self_attn.q_proj")out=D+2*K;
    if(op=="mlp.gate_proj")out=M*2;
    for(auto& [name,off,alt,N]:panel)if(name!="same")for(int g:{16,64}){
        long direct[NP]={},diff[NP]={},best[NP]={},any[NP]={},used[NP]={};
        int count=0;
        for(int t=(l*3)%8;t<N;t+=8){
           count++;
           Packed a[NC];
           for(int i=0;i<NC;i++)a[i]=estimate(x.data()+(off+t)*n,x.data()+(alt+t)*n,n,rows[i],g);
           for(int h=0;h<NP;h++){
              int base=a[0].c[h]+a[1].c[h],d=a[0].c[h]+a[2].c[h];
              int fast=min(base,min(a[0].c[h],a[1].c[h])+min(a[2].c[h],a[3].c[h])),b=fast;
              for(int i=0;i<NC;i++)for(int j=0;j<i;j++){
                 int det=abs(rows[i].a*rows[j].b-rows[j].a*rows[i].b);
                 if(det==1||det==2||det==4)b=min(b,a[i].c[h]+a[j].c[h]);
              }
              direct[h]+=base;diff[h]+=d;best[h]+=fast;any[h]+=b;used[h]+=b<fast;
           }
        }
        for(int h=0;h<NP;h++)cout<<D<<','<<l<<','<<op<<','<<name<<','<<n<<','<<out<<','<<count<<','<<g<<','<<names[h]<<','<<direct[h]<<','<<diff[h]<<','<<best[h]<<','<<any[h]<<','<<used[h]<<'\n';
    }
}
