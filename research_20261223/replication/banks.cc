// Recheck frozen same-cycle conflicts. No dependency/timing recomputation.
// Bank index is a permutation of 8-byte word positions in a 64-byte L1D row.
// 64 virtual-index sets, 8 banks, loads <=16 bytes and within one cache line.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <random>
#include <vector>
#include <map>
using namespace std;
using U=uint64_t;
using Byte=uint8_t;
using Layout=array<Byte,64>;
struct Event{unsigned n,ready,retire,data,size,wr;U ea,pc;};
static_assert(sizeof(Event)==40);
struct Request{U tag;Byte set,mask;bool roi;};
struct Group{array<Request,3> r{};int n=0;};
enum Config{XOR,ADD,REV,AFFINE,SUB4,N};
const char*names[N]={"xor","add","gray","odd","pair"};
int permute[N][8][256]{};
void fill_masks(){
    for(int c=0;c<N;c++)for(int sel=0;sel<8;sel++)for(int w=0;w<8;w++){
        int out=w;
        if(c==XOR)out=w^sel;
        if(c==ADD)out=(w+sel)&7;
        if(c==REV){int b=(w^(w>>1));out=(b+sel)&7;}
        if(c==AFFINE)out=((2*sel+1)*w+sel)&7;
        if(c==SUB4)out=w^((sel>>((w/2)%3))&1);
        for(int m=1;m<256;++m)if(m&(1<<w))permute[c][sel][m]|=1<<out;
    }
    for(int c=0;c<N;c++)for(int sel=0;sel<8;sel++)assert(permute[c][sel][255]==255);
}
struct Graph{
    int pairs[64][64][8][8]{};
    void add(Request a, Request b,int c){
        if(a.set==b.set)return;
        for(int i=0;i<8;i++)for(int j=0;j<8;j++)if(permute[c][i][a.mask]&permute[c][j][b.mask]){
            pairs[a.set][b.set][i][j]++;pairs[b.set][a.set][j][i]++;
        }
    }
    long cost(const Layout&l){
        long n=0;for(int x=0;x<64;x++)for(int y=x+1;y<64;y++)n+=pairs[x][y][l[x]][l[y]];
        return n;
    }
    Layout tune(Layout fixed){
        mt19937 prng(99911);
        Layout winner=fixed;long best=cost(winner);
        for(int a=0;a<12;a++){
            Layout p{};
            if(a==1)p=fixed;
            if(a>=2)for(auto&b:p)b=prng()%8;
            array<int,64>ord{};for(int i=0;i<64;i++)ord[i]=i;
            for(int epoch=0;epoch<24;epoch++){
                shuffle(ord.begin(),ord.end(),prng);
                bool any=false;
                for(int x:ord){
                    int pick=p[x],minloss=1<<30;
                    for(int a=0;a<8;a++){
                        int sel=(p[x]+a)&7,loss=0;
                        for(int y=0;y<64;y++)loss+=pairs[x][y][sel][p[y]];
                        if(loss<minloss)minloss=loss,pick=sel;
                    }
                    if(pick!=p[x])p[x]=pick,any=true;
                }
                if(!any)break;
            }
            long loss=cost(p);if(loss<best)best=loss,winner=p;
        }
        return winner;
    }
};
static Graph train;
int main(int argc,char**argv){
    assert(argc==5);fill_masks();
    vector<Group> groups;
    Event e;unsigned prior=0;Group g;
    long loads=0,eligible=0,issued=0,mixed=0;
    auto close=[&](){
        if(g.n>=2){
            int x=0;for(int j=0;j<g.n;j++)x+=g.r[j].roi;
            mixed+=x>0&&x<g.n;groups.push_back(g);issued+=x;
        }
        g={};
    };
    while(fread(&e,1,sizeof(e),stdin)==sizeof(e)){
        if(e.wr)continue;
        bool roi=e.n>400000;loads+=roi;
        if(e.size>16||(e.ea+e.size-1)/64!=e.ea/64)continue;
        if(e.ready!=prior){close();prior=e.ready;}
        eligible+=roi;assert(g.n<3);
        Byte mask=0;
        for(unsigned j=0;j<e.size;j++)mask|=1u<<(((e.ea+j)/8)%8);
        g.r[g.n++]={e.ea/64,Byte(e.ea/64%64),mask,roi};
    }
    close();
    vector<pair<string,Layout>> supplied;
    auto parse=[&](string s){Layout l{};assert(s.size()==64);for(int j=0;j<64;j++){assert(s[j]>='0'&&s[j]<='7');l[j]=s[j]-'0';}return l;};
    supplied.emplace_back("mod",Layout{});
    supplied.emplace_back("warm_linear",parse(argv[3]));
    supplied.emplace_back("warm_skew",parse(argv[4]));
    auto score=[&](const Layout&map,int c,string label){
        long set_loss=0,line_loss=0,no_fanout=0,fanout=0,train_loss=0;
        for(auto&q:groups){
            int grants[3][8]{};U actual[3][8]{};
            for(int j=0;j<q.n;j++){
                auto&a=q.r[j];int mask=permute[c][map[a.set]][a.mask];
                for(int t=0;t<3;t++){
                    bool ok=true,used=false;
                    for(int b=0;b<8;b++)if((mask>>b)&1){
                        if(grants[t][b]){
                            used=true;ok&=t==0?grants[t][b]==1+a.set:t==1?actual[t][b]==a.tag:false;
                        }
                    }
                    if(ok){
                        for(int b=0;b<8;b++)if((mask>>b)&1)grants[t][b]=1+a.set,actual[t][b]=a.tag;
                        fanout+=t==0&&used&&a.roi;
                    }else if(a.roi)(t==0?set_loss:t==1?line_loss:no_fanout)++;
                    else train_loss+=t==0;
                }
            }
        }
        cout<<argv[1]<<','<<argv[2]<<','<<label<<','<<loads<<','<<eligible<<','<<issued<<','<<mixed<<','<<set_loss<<','<<line_loss<<','<<no_fanout<<','<<fanout<<','<<train_loss<<',';
        for(auto a:map)cout<<int(a);
        cout<<'\n';
    };
    for(auto&[tag,l]:supplied)score(l,XOR,tag);
    for(int c=0;c<N;c++){
        train=Graph{};
        for(auto&q:groups){
            bool any=false;
            for(int j=0;j<q.n;j++)any|=q.r[j].roi;
            if(any)continue; // exclude mixed windows entirely from fitting
            for(int j=1;j<q.n;j++)for(int k=0;k<j;k++)train.add(q.r[j],q.r[k],c);
        }
        auto m=train.tune(Layout{});
        score(m,c,names[c]);
    }
}
