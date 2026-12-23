#define main direct_entry
#include "direct.cc"
#undef main
#include <map>
struct Rival {
  Router<W> r{6,4,53761,32};
  string name;
  int gates=0,depth=0,ports=0;
  explicit Rival(int kind,unsigned seed) {
    vector<int> shifts(16);iota(shifts.begin(),shifts.end(),0);mt19937 rng(seed);
    shuffle(shifts.begin(),shifts.end(),rng);
    auto assign=[&](int tap){
        vector<int> z(512),p(32);for(int i=0;i<32;i++)p[i]=(i+32*tap)%30;
        shuffle(p.begin(),p.end(),rng);
        for(int j=0;j<W;j++)z[j]=32+30*((j/32+shifts[tap%16])%16)+p[j%32];return z;
    };
    auto unit=[](int id){Bits x{};x.set(id);return x;};
    if(kind==0){name="cycle";r=Fold(4,4,128,seed,32,26).solver;gates=384;depth=2;return;}
    if(kind==1||kind==2){
        int d=kind+2;
        name="balanced"+to_string(d);
        for(int j=0;j<6;j++)for(int a=0;a<d;a++){
            auto z=assign(d*j+a);
            for(int i=0;i<W;i++){
                Bits& b=r.mat[j*W+i];if(!a)b=Bits{};
                b.add(unit(z[i]));
            }
        }
        gates=192*(d-1);depth=2;return;
    }
    // Shared degree-d bank with an independent direct bit per output.
    int d=kind==3?3:kind==4?4:kind==5?5:3;
    int banks=kind==3?3:kind==4?2:kind==5?2:5;
    name="shared"+to_string(d)+"x"+to_string(banks);
    int n=banks*(d-1);
    vector<vector<int>> in;for(int j=0;j<n+6;j++)in.push_back(assign(j));
    for(int j=0;j<6;j++) {
        vector<int> order(32);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),rng);
        int h=(j%banks)*(d-1);
        for(int i=0;i<W;i++){
            Bits& b=r.mat[j*W+i]; b=unit(in[n+j][i]);
            int ix=i/32*32+order[i%32];
            for(int a=0;a<d-1;a++)b.add(unit(in[h+a][ix]));
        }
    }
    gates=192+banks*(d-2)*32;depth=d==3?2:3;
  }
  void counts(int& used,int& sources,int& maxfan,int& minUnshared){
    int fan[512]={},touch[16]={};map<pair<int,int>,int> pairs;
    int nom=0;
    for(int i=0;i<32;i++)for(int j=0;j<6;j++){
       Bits x=r.mat[j*W+i];
       vector<int> active;
       for(int p=0;p<W;p++)if(x.has(p)){
         assert(p>=32);fan[p]++;active.push_back(p);touch[(p-32)/30]++;
         for(int g=1;g<16;g++)assert(r.mat[j*W+i+32*g].has(32+(p-32+30*g)%480));
       }
       for(int p:active)for(int q:active)if(p<q)pairs[{p,q}]++;
       nom+=(int)active.size()-1;
    }
    used=count_if(touch,touch+16,[](int x){return x>0;});
    sources=count_if(fan,fan+W,[](int x){return x>0;});
    maxfan=*max_element(fan,fan+W);
    for(auto& x:pairs)nom-=x.second-1;
    minUnshared=nom;
  }
};
int main(int argc,char**argv){
 unsigned seed=argc>1?atoi(argv[1]):53761;
 vector<Rival> arms;
 for(int kind=0;kind<=6;kind++)arms.emplace_back(kind,seed);
 cout<<"sample,arm,seed,n,gates,depth,groups,sources,maxfan,naive_less_repeats,capfit,solve,bpw,raw\n";
 string key;int n;Codes c{4};
 while(cin>>key>>n){
    auto src=loadbytes(key,n*2);vector<uint8_t> e(n);
    for(int i=0;i<n;i++)e[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
    vector<int> ok(arms.size());int packed=0;
    for(int i=0;i<n;i+=W) {
        vector<int>a;bool out=false;
        for(int j=0;j<W;j+=128){
            int b=c.pivot(e.data()+i+j,128);
            if(b<0||b==255){out=true;break;}
            for(int q=j;q<j+128;q++){
                int r=c.rank(e[i+q],b);
                if(r>=3){
                    for(int k=0;k<2;k++)a.push_back(2*(q+k*W)+(min(3,r-3)>>k&1));
                    if(r>=6)for(int k=0;k<4;k++)a.push_back(2*(q+(k+2)*W)+((r-6)>>k&1));
                }
            }
        }
        if(out||a.size()>488)continue;
        packed+=a.size()<=480;
        for(int j=0;j<(int)arms.size();j++){Bits sol;ok[j]+=arms[j].r.solve(a,sol)==1;}
    }
    for(int k=0;k<(int)arms.size();k++){
        int groups,sources,maxfan,bound;
        arms[k].counts(groups,sources,maxfan,bound);
        double fit=double(ok[k])*W/n;
        cout<<key<<','<<arms[k].name<<','<<seed<<','<<n<<','<<arms[k].gates<<','<<arms[k].depth<<','<<groups<<','<<sources<<','<<maxfan<<','<<bound<<','<<double(packed)*W/n<<','<<fit<<','<<11+6*(1-fit)<<','<<(n/W-ok[k])<<'\n';
    }
 }
}
