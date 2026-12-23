// Serial graph demand experiment. Each load result and predictor feedback is
// consumed in edge order. This is not a model of OoO execution.
#include "../champ.hh"
#include "cbp2016_tage_sc_l.h"
#include <zlib.h>
using namespace std;
using W=uint32_t;
U hash64(U x){
    x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;
    return x^(x>>31);
}
struct Graph{
    vector<W> row,edge;
    W n,start=0;
    Graph(const char*path){
        gzFile file=gzopen(path,"rb");assert(file);gzbuffer(file,1<<18);
        vector<U> pairs;pairs.reserve(string(path).find("pokec")!=string::npos?31000000:2500000);
        char buf[128];vector<W> ids(20000000,0);
        while(gzgets(file,buf,sizeof(buf))){
            if(buf[0]=='#'||buf[0]=='\n')continue;
            char* end;W a=strtoul(buf,&end,10),b=strtoul(end,&end,10);
            assert(a<ids.size()&&b<ids.size());if(a==b)continue;
            ids[a]=ids[b]=1;
            pairs.push_back((U(a)<<32)|b);
        }
        assert(gzeof(file)&&gzclose(file)==Z_OK);
        n=0;for(auto&x:ids)if(x)x=n++;
        edge.resize(pairs.size());row.resize(n+1);
        for(U x:pairs)row[ids[x>>32]+1]++;
        for(W v=0;v<n;v++)row[v+1]+=row[v];
        assert(row[n]==edge.size());auto next=row;
        for(U x:pairs)edge[next[ids[x>>32]]++]=ids[W(x)];
        for(W v=0;v<n;v++)if(row[v+1]-row[v]>row[start+1]-row[start])start=v;
    }
};
struct Memory{
    Cache<1024,8> small;
    Cache<8192,8> large;
    Cache<65536,8> llc;
    unsigned access(U address){
        U line=address>>6;
        return (!small.access(line))+2*(!large.access(line))+4*(!llc.access(line));
    }
};
constexpr U Hbase=1ull<<36,Ebase=2ull<<36,Rbase=3ull<<36;
struct Frontier{
    Memory&m;
    bool heap;
    vector<U> v;
    W index=0;
    bool size()const{return index<v.size();}
    U read(W i){m.access(Hbase+U(i)*8);return v[i];}
    void write(W i,U e){m.access(Hbase+U(i)*8);v[i]=e;}
    void add(W node,W dist){
        U e=(U(dist)<<32)|node;W i=v.size();v.push_back(0);
        if(heap)while(i){
            W up=(i-1)/2;U y=read(up);
            if(y<=e)break;
            write(i,y);i=up;
        }
        write(i,e);
    }
    U take(){
        if(!heap)return read(index++);
        U x=read(0),e=read(v.size()-1);v.pop_back();
        if(v.empty())return x;
        W i=0,k=1;
        while(k<v.size()){
            U y=read(k);
            if(k+1<v.size()){
                U z=read(k+1);if(z<y){k++;y=z;}
            }
            if(e<=y)break;
            write(i,y);i=k;k=k*2+1;
        }
        write(i,e);return x;
    }
};
static bool adapt=false;
struct Decision{int n=0,miss=0;
    void update(bool b){if(adapt&&n>=64){n/=2;miss/=2;}n++;miss+=b;}
    bool flip()const{return n>=8&&miss*3>=n*2;}
};
struct Totals{W n=0,err=0,pos=0,cold=0,never=0,first=0,oracle=0;
    W fix[7]={},bad[7]={};
    void add(bool p,bool t,bool fresh,bool empty,const bool*flip){
        n++;err+=p!=t;pos+=t;cold+=empty;never+=fresh;first+=fresh&&t;oracle+=p==t;
        for(int j=0;j<7;j++)if(flip[j]){fix[j]+=p!=t;bad[j]+=p==t;}
    }
};
void run(const Graph&g,const char*name,bool heap,int width,bool preinit,W max_edges){
    Memory cache;auto&bp=cbp2016_tage_sc_l;bp.setup();
    vector<W>d(g.n,UINT32_MAX);vector<int8_t> last(g.n,-1);
    vector<W> tags(2048,UINT32_MAX);vector<bool>bloom(131072);
    auto dist=[&](W v){return cache.access(U(v)*width);};
    if(preinit)for(W i=0;i<g.n;i+=64/width)dist(i);
    W root=g.start;d[root]=0;dist(root);Frontier work{cache,heap,{}};work.add(root,0);
    Decision counts[3][5][2][32]={};
    Totals score[3][2];
    W events=0;U hist=0;
    while(work.size()&&events<max_edges){
        U x=work.take();W u=x,k=x>>32;
        dist(u);if(k!=d[u])continue;
        cache.access(Rbase+u*4);cache.access(Rbase+(u+1)*4);
        for(W j=g.row[u];j<g.row[u+1]&&events<max_edges;j++){
            cache.access(Ebase+U(j)*(heap?8:4));
            W v=g.edge[j],candidate=k+(heap?1+hash64((U(u)<<32)|v)%255:1);
            unsigned state=dist(v);
            bool update=candidate<d[v],empty=d[v]==UINT32_MAX;
            bool old=last[v]!=-1;
            U h=hash64(v);W tx=h&2047,ix=h&65535,iy=(h>>32&65535)+65536;
            bool tagged=tags[tx]==v,maybe=bloom[ix]&&bloom[iy];
            W pc=0x10004;bool pred=bp.predict(events,0,pc);
            int ctx=(hist&15)*2+pred;
            for(int l=0;l<3;l++){
                int miss=(state>>l)&1;
                int groups[]={0,miss,old,tagged,maybe};
                bool flip[7];
                for(int m=0;m<5;m++){
                    auto&q=counts[l][m][groups[m]][ctx];
                    flip[m]=q.flip();
                    q.update(pred!=update);
                }
                flip[5]=old&&bool(last[v])!=pred;
                flip[6]=!pred; // unconditional update at this miss level
                if(events>=20000)score[l][miss].add(pred,update,!old,empty,flip);
            }
            tags[tx]=v;bloom[ix]=bloom[iy]=true;last[v]=update;
            bp.history_update(events,0,pc,1,pred,update,update?pc+24:pc+4);
            bp.update(events,0,pc,update,pred,update?pc+24:pc+4);hist=(hist<<1)|update;
            if(update){
                assert(v!=root);d[v]=candidate;dist(v);work.add(v,candidate);
            }
            events++;
        }
    }
    cout<<"name,algo,width,init,root,n,edges,limit,events,cache,miss,queries,errors,updates,empty,first,first_update";
    for(auto l:{"plain","delay","seen","tags","bloom","abc","update"})cout<<","<<l<<"_fix,"<<l<<"_break";
    cout<<"\n";
    for(int l=0;l<3;l++)for(int m=0;m<2;m++){
        auto&s=score[l][m];cout<<name<<","<<(heap?"sssp":"bfs")<<","<<width<<","<<preinit<<","<<root<<","<<g.n<<","<<g.edge.size()<<","<<max_edges<<","<<events<<","<<(512<<(3*l))<<","<<m<<","<<s.n<<","<<s.err<<","<<s.pos<<","<<s.cold<<","<<s.never<<","<<s.first;
        for(int k=0;k<7;k++)cout<<","<<s.fix[k]<<","<<s.bad[k];
        cout<<"\n";
    }
}
int main(int argc,char**argv){
    assert(argc==7);Graph g(argv[1]);adapt=getenv("ADAPT");
    if(auto*r=getenv("ROOT_INDEX")){g.start=atoi(r);assert(g.start<g.n);}
    run(g,argv[2],atoi(argv[3]),atoi(argv[4]),atoi(argv[5]),atoi(argv[6]));
}
