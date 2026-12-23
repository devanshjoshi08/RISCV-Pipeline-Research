#include "cert.hh"
static void measure(Filter& a){
  auto& t=a.t;auto& x=t.x;
  for(int sampling=0;sampling<=1;sampling++){
    vector<vector<uint8_t>> action(x.n,vector<uint8_t>(V));
    for(int i=0;i<x.n;i++){
      if(x.seq[i]%2!=a.fold||!x.pos[i])continue;
      double guess=-INFINITY,exact=-INFINITY;
      int first=-1,winner=-1;
      auto bonus=[&](int k){return sampling?double(t.g[i*V+k]):0.;};
      for(int k=0;k<V;k++){
        int p=i*V+k;double z=bonus(k);
        assert(abs(double(t.ref[p])-a.coarse[p])<=a.uncertainty(i,k));
        if(a.cascade)assert(abs(double(t.ref[p])-a.high[p])<=a.uncertainty(i,k,true));
        if(a.coarse[p]+z>guess){guess=a.coarse[p]+z;first=k;}
        if(t.ref[p]+z>exact){exact=t.ref[p]+z;winner=k;}
      }
      double inc=t.ref[i*V+first]+bonus(first);
      for(int k=0;k<V;k++){
        int p=i*V+k;
        if(k==first)action[i][k]=2;
        else if(a.coarse[p]+bonus(k)+a.uncertainty(i,k)>=inc){
           if(a.cascade)action[i][k]|=1;
           if(!a.cascade||a.high[p]+bonus(k)+a.uncertainty(i,k,true)>=inc)action[i][k]|=2;
        }
      }
      assert(action[i][winner]&2);
      int verify=-1;
      for(int k=0;k<V;k++)if(action[i][k]&2)
         if(verify<0||t.ref[i*V+k]+bonus(k)>t.ref[i*V+verify]+bonus(verify))verify=k;
      assert(winner==verify);
    }
    for(int batch:{1,4,16})for(int i=0;i<x.n;i++){
       if(x.seq[i]%2!=a.fold||!x.pos[i]||(x.pos[i]-1)%batch)continue;
       if(i+batch>x.n||x.seq[i]!=x.seq[i+batch-1])continue;
       vector<uint8_t> mask(V);
       for(int k=i;k<i+batch;k++)for(int r=0;r<V;r++)mask[r]|=action[k][r];
       for(int tile:{1,16}){
         int tails=0,rows=0;
         for(int k=0;k<V;k+=tile){
           int v=0;for(int r=k;r<k+tile;r++)v|=mask[r];
           if(v&1)tails+=tile;if(v&2)rows+=tile;
         }
         double bpw=(a.firstBytes()+double(tails)*a.lowerBytes()/V+double(rows)*D*2/V)*8/D;
         cout<<x.names[x.seq[i]]<<','<<x.pos[i]<<','<<a.name<<','<<sampling<<','<<batch<<','<<tile<<','<<a.firstBytes()<<','<<a.lowerBytes()<<','<<tails<<','<<rows<<','<<bpw<<'\n';
       }
    }
  }
}
int main(){
 Eval t;
 cout<<"series,pos,scheme,T,batch,tile,base,extra,nextra,nexact,bpw\n";
 for(int f:{0,1}){
   auto go=[&](int n,int g,int b,bool staged=false,bool peak=false){
      Filter a(t,f,n,g,b,staged,peak);measure(a);
   };
   go(0,D,8);go(0,D,6);go(0,64,4,true);
   go(16,64,4);go(16,64,5);go(16,64,4,true);go(16,64,4,true,true);
   go(32,D,4,true);go(32,64,4,true);
 }
}
