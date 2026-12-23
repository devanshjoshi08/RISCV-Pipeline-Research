#include "trace.hh"
#include <bit>
#include <tuple>
using Stat = array<long,9>;
map<tuple<int,int,int,string>,Stat> report;
// Splittable replicated work. Parallel primary-to-secondary arcs represent one
// divisible quantity per group of experts with identical legal placements.
struct Moves {
  int R,cap[16][16]={},load[16]={};
  explicit Moves(int r):R(r){}
  int peak(){return *max_element(load,load+R);}
  bool lower(int mx){
     int from[16];int q[16],n=0;
     fill_n(from,R,-1);
     for(int i=0;i<R;i++)if(load[i]>mx){from[i]=i;q[n++]=i;}
     for(int p=0;p<n;p++){
        int i=q[p];
        for(int j=0;j<R;j++)if(cap[i][j]&&from[j]<0){
           q[n++]=j;from[j]=i;
           if(load[j]<mx){
             int k=j,u=mx-load[j];
             while(from[k]!=k){u=min(u,cap[from[k]][k]);k=from[k];}
             u=min(u,load[k]-mx);
             load[k]-=u;load[j]+=u;
             for(k=j;from[k]!=k;k=from[k]){cap[from[k]][k]-=u;cap[k][from[k]]+=u;}
             return true;
           }
        }
     }
     return false;
  }
  int solve(){int m=peak();while(m){while(lower(m-1)){}if(peak()==m)return m;m--;}return m;}
};
struct Roles {
  vector<int> order;
  int home[256],alt[256];
  Roles(const vector<Sample*>& train,int L,int E,int l,int R){
     order.resize(E);iota(order.begin(),order.end(),0);
     long freq[256]={};
     for(auto p:train)for(int k=0;k<p->n;k++)for(int e:p->rows[k*L+l])freq[e]++;
     stable_sort(order.begin(),order.end(),[&](int i,int j){return freq[i]>freq[j];});
     mt19937 rng(l+307);
     int load[16]={},extra[16]={};
     for(int x=0;x<E;x+=R){
       vector<int> perm(R);
       iota(perm.begin(),perm.end(),0);
       stable_sort(perm.begin(),perm.end(),[&](int i,int j){return load[i]<load[j];});
       for(int j=0;j<R;j++){int e=order[x+j];home[e]=perm[j];load[home[e]]+=freq[e];}
       int rot=0;long best=-1;
       for(int u=1;u<R;u++){
          long cost=0;for(int j=0;j<R;j++){long z=extra[perm[(j+u)%R]]+freq[order[x+j]];cost+=z*z;}
          if(best<0||cost<best){best=cost;rot=u;}
       }
       for(int j=0;j<R;j++){int e=order[x+j];alt[e]=perm[(j+rot)%R];extra[alt[e]]+=freq[e];assert(alt[e]!=home[e]);}
     }
  }
};
void wave(int R,int E,const Roles& p,const vector<Path>& batch){
  int use[256]={},shared[256],dest[32]={};
  int B=batch.size();
  fill_n(shared,E,(1<<R)-1);
  int counts[16]={},msg[16]={};
  for(int i=0;i<B;i++){
     for(auto e:batch[i]){use[e]++;dest[i]|=1<<p.home[e];}
     for(auto e:batch[i])shared[e]&=dest[i];
     for(int r=0;r<R;r++)if(dest[i]>>r&1)msg[r]++;
  }
  int X=0;for(auto e:p.order)if(use[e])counts[p.home[e]]++,X++;
  int fan=accumulate(msg,msg+R,0),peak=*max_element(msg,msg+R),base=*max_element(counts,counts+R);
  auto append=[&](string key,int rep,int work,int dests,int receivers,int coverage=0,int flexible=0){
    auto& s=report[{R,B,rep,key}];
    auto a=Stat{1,X,base,work,dests,receivers,coverage,flexible,((16*X+R-1)/R)};
    for(int i=0;i<9;i++)s[i]+=a[i];
  };
  append("ep",0,base*16,fan,peak);
  for(int d=2;d<=R;d*=2){
     int group[16]={},traffic[16]={};
     for(int e:p.order)if(use[e])group[p.home[e]/d]++;
     for(auto r:batch){
       int mask=0;for(auto e:r)mask|=1<<(p.home[e]/d);
       for(int j=0;j<R/d;j++)traffic[j]+=mask>>j&1;
     }
     append("tp"+to_string(d),0,*max_element(group,group+R/d)*(16/d),accumulate(traffic,traffic+R/d,0)*d,*max_element(traffic,traffic+R/d));
  }
  for(int amt:{1,2,4})for(int form=0;form<5;form++){
     // form0 whole hot copies, form1 hot copies split into eighths,
     // form2 partial eighths of all, form3 contiguous quarter stripes,
     // form4 whole hot copies + assignment without the no-extra-send restriction.
     int width=(form==0||form==4)?1:8;
     Moves mv(R);int n=0,flex=0,rank=0;
     for(int e:p.order){
        int j=rank++;if(!use[e])continue;
        int u=p.home[e],v=p.alt[e];mv.load[u]+=width;
        int amount=form==2?amt:form==3?min(8,2*amt):width;
        if(j>=E*amt*width/amount/8)continue;
        n++;
        if(form==4||shared[e]>>v&1){mv.cap[u][v]+=amount;flex++;}
     }
     string key=array<string,5>{"whole","slice","spread","half","open"}[form];
     append(key,amt,mv.solve()*(16/width),form==4?0:fan,form==4?0:peak,n,flex);
  }
}
int main(int argc,char**argv){
  Data data(argv[1]);int L=data.L,E=data.E;
  vector<Sample*> fold[2];map<string,int> n;
  for(auto& p:data.cases)fold[n[p.task]++&1].push_back(&p);
  mt19937 rng(3721);
  for(int test=0;test<2;test++)for(int R:{4,8,16}){
     vector<Roles> roles;
     for(int l=0;l<L;l++)roles.emplace_back(fold[!test],L,E,l,R);
     for(int B:{1,4,16,32}){
       auto q=fold[test];
       for(int z=0;z<512;z++){
         shuffle(q.begin(),q.end(),rng);
         int l=rng()%L;
         vector<Path> row;
         for(int i=0;i<B;i++){
            auto& p=*q[i];int lo=min(32,p.n/4);
            int t=lo+rng()%(p.n-lo);
            row.push_back(p.rows[t*L+l]);
         }
         wave(R,E,roles[l],row);
       }
     }
  }
  cout<<"R,B,eighths,method,cases,active,baseline,units,sends,maxrecv,candidates,flexible,ideal\n";
  for(auto& [k,a]:report){
    auto [R,B,h,m]=k;cout<<R<<','<<B<<','<<h<<','<<m;
    for(auto v:a)cout<<','<<v;
    cout<<'\n';
  }
}
