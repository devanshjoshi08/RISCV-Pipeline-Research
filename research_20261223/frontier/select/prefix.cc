#include "cert.hh"
constexpr int Tile=128;
enum Policy{FULL,ALL,GLOBAL,CUT,DELAY,IMMEDIATE,BOUND};
struct Cost {
    long active=0,low=0,exact=0,witness=0,init=0,low16=0,exact16=0;
    long peak=0;
};
struct Request {int j,r;};
static Cost simulate(Filter& f,int start,int b,int temp,Policy policy,const vector<int>& order,int& consumed){
    auto& t=f.t;
    bool full=policy==FULL,proposal=policy!=ALL,cut=policy!=ALL&&policy!=GLOBAL;
    bool offline=policy==ALL||policy==GLOBAL||policy==CUT;
    int tiles=V/Tile;assert(tiles*Tile==V);
    int lag=offline?tiles:policy==DELAY?4:0, latency=offline?0:2;
    bool ask=policy!=FULL&&policy!=BOUND;
    auto bonus=[&](int j,int r)->double{return temp?t.g[(start+j)*V+r]:0;};
    auto truth=[&](int j,int r)->double{return t.ref[(start+j)*V+r]+bonus(j,r);};
    auto estimate=[&](int j,int r)->double{return f.coarse[(start+j)*V+r]+bonus(j,r);};
    auto better=[&](int j,int r,int earlier)->bool{
        return earlier<0||truth(j,r)>truth(j,earlier)||(truth(j,r)==truth(j,earlier)&&r<earlier);
    };
    vector<int> draft(b,-1),winner(b,-1),best(b,-1),seen(b,-1),exact(b,-1);
    vector<double> threshold(b,-INFINITY);
    Cost c;
    for(int j=0;j<b;j++) {
        if(j+1<b)draft[j]=t.x.ids[start+j+1];
        for(int r=0;r<V;r++)if(better(j,r,winner[j]))winner[j]=r;
        if(proposal&&draft[j]>=0){
            seen[j]=exact[j]=draft[j];threshold[j]=truth(j,draft[j]);c.init++;
        }
    }
    consumed=1;while(consumed<b&&winner[consumed-1]==draft[consumed-1])consumed++;
    vector<vector<Request>> req(tiles+latency+1);
    int live=b,pending=0;
    auto witness=[&](int j,int r){
        if(j>=live)return;
        if(better(j,r,seen[j]))seen[j]=r;
        if(better(j,r,exact[j]))exact[j]=r;
        threshold[j]=max(threshold[j],truth(j,r));
        if(cut&&draft[j]>=0&&better(j,r,draft[j]))live=j+1;
    };
    for(int tick=0;tick<tiles+max(lag,latency);tick++){
        if(tick<(int)req.size())for(auto [j,r]:req[tick]){witness(j,r);pending--;}
        if(tick<tiles){
            int before=live;
            c.active+=before*Tile;
            // Simultaneous lane comparisons. Cut only from the following tile.
            int nextlive=live;
            for(int j=0;j<before;j++) {
                int old=best[j];double top=old<0?-INFINITY:estimate(j,old);
                for(int k=0;k<Tile;k++){
                    int r=order[tick]*Tile+k;
                    if(full){
                        if(better(j,r,exact[j]))exact[j]=r;
                        if(draft[j]>=0&&better(j,r,draft[j]))nextlive=min(nextlive,j+1);
                    }else{
                        double y=estimate(j,r);
                        threshold[j]=max(threshold[j],y-f.uncertainty(start+j,r));
                        if(y>top||(y==top&&r<best[j])){best[j]=r;top=y;}
                    }
                }
                if(cut&&draft[j]>=0&&threshold[j]>truth(j,draft[j]))nextlive=min(nextlive,j+1);
                if(ask&&(offline?tick==tiles-1:best[j]!=old)&&best[j]!=seen[j]){
                    int r=best[j];c.witness++;
                    if(!latency)witness(j,r);
                    else{req[tick+latency].push_back({j,r});pending++;}
                }
            }
            live=min(live,nextlive);
        }
        c.peak=max(c.peak,long(pending));
        if(full)continue;
        int retire=tick-lag;
        if(retire>=0&&retire<tiles){
            int lastOne=-1,lastTwo=-1;
            for(int k=0;k<Tile;k++){
                int r=order[retire]*Tile+k;bool a=false,z=false;
                for(int j=0;j<live;j++){
                    if(r==seen[j])continue;
                    if(estimate(j,r)+f.uncertainty(start+j,r)<threshold[j])continue;
                    if(f.cascade){
                        a=true;
                        if(f.high[(start+j)*V+r]+bonus(j,r)+f.uncertainty(start+j,r,true)<threshold[j])continue;
                    }
                    z=true;
                    if(better(j,r,exact[j]))exact[j]=r;
                }
                if(a){c.low++;if(r/16!=lastOne)c.low16+=16;lastOne=r/16;}
                if(z){c.exact++;if(r/16!=lastTwo)c.exact16+=16;lastTwo=r/16;}
            }
        }
    }
    assert(live>=consumed);
    for(int j=0;j<consumed;j++)assert(exact[j]==winner[j]);
    return c;
}
int main(int argc,char**argv){
 Eval t;vector<int> order(V/Tile);iota(order.begin(),order.end(),0);
 cout<<"series,pos,batch,scheme,T,permuted,policy,consumed,mac,low,exact,first,witness,pending,bpw,bpw16\n";
 int lift=argc>1?atoi(argv[1]):16;
 for(int fold:{0,1}) {
    Filter f(t,fold,lift,64,4,true);
    for(int b:{4,16})for(int start=0;start+b<=t.x.n;start++){
        if(t.x.seq[start]%2!=fold||!t.x.pos[start]||(t.x.pos[start]-1)%b||t.x.seq[start]!=t.x.seq[start+b-1])continue;
        for(int temp:{0,1})for(int shuffled:{0,1}){
          iota(order.begin(),order.end(),0);if(shuffled){mt19937 rng(237);shuffle(order.begin(),order.end(),rng);}
          for(auto p:{FULL,ALL,GLOBAL,CUT,DELAY,IMMEDIATE,BOUND}){
            int used=0;
            auto c=simulate(f,start,b,temp,p,order,used);
            double common=(p==FULL?D*2:f.firstBytes())*8./D+16.*(c.init+c.witness)/V;
            double bpw=common+8.*(c.low*f.lowerBytes()+c.exact*D*2)/(V*D);
            double tile=common+8.*(c.low16*f.lowerBytes()+c.exact16*D*2)/(V*D);
            cout<<t.x.names[t.x.seq[start]]<<','<<t.x.pos[start]<<','<<b<<','<<f.name<<','<<temp<<','<<shuffled<<','<<p<<','<<used<<','<<double(c.active)/(V*b)<<','<<c.low<<','<<c.exact<<','<<c.init<<','<<c.witness<<','<<c.peak<<','<<bpw<<','<<tile<<'\n';
          }
        }
    }
 }
}
