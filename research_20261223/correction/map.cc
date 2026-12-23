// Input and output are sequences of complete 64-byte architectural v1 records.
// Only slots 10..15 (two destination and four source register IDs) may change.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;
using U=uint64_t;
struct Inst{U ip;B branch,out,dst[2],src[4];U addr[6];};
static_assert(sizeof(Inst)==64);
enum Kind{RAW,BIJECT,FULL,LAST,BYTE,N};
constexpr const char* names[N]={"raw","identity","full","last","byte"};
struct Reg{int root,width,offset;};
Reg mapid[256]{};
void layout(){
    for(int i=0;i<256;i++)mapid[i]={i,8,0};
    for(int i=0;i<4;i++){
        int base=27+3*i;
        mapid[base]={10-i,1,0};mapid[base+1]={10-i,1,1};mapid[base+2]={10-i,2,0};
    }
    // Pin REG numbering, instrumented 64-bit user instruction set.
    for(int i=0;i<4;i++){
        mapid[39+i]={array<int,4>{5,4,3,6}[i],2,0};
        mapid[45+2*i]={3+i,4,0};mapid[46+2*i]={3+i,1,0};
        mapid[53+i]={7+i,4,0};
    }
    for(int i=0;i<8;i++)for(int j=0;j<3;j++)mapid[59+3*i+j]={11+i,1<<j,0};
}
bool gpr(int id){return mapid[id].root>=3&&mapid[id].root<=18;}
B rename_id(int r){
    if(r>=3&&r<=18&&r!=6){
        int rev=21-r;return rev==6?15:rev;
    }
    // The map fixes 6 and 15. Other integer pairs are exchanged.
    return r;
}
struct Status{
    long sources=0,dests=0,cross=0,changed=0,split=0,overflow=0,spalias=0,multiwrite=0;
    bool seen[256]{},written[256]{};
};
int main(int argc,char**argv){
    layout();if(argc==1){
        for(int i=0;i<256;i++)if(gpr(i))cout<<i<<','<<mapid[i].root<<','<<mapid[i].width<<','<<mapid[i].offset<<'\n';
        return 0;
    }
    assert(argc==3);string dir=argv[1],active=argv[2];
    bool perm[256]{};
    for(int i=0;i<256;i++){assert(!perm[rename_id(i)]);perm[rename_id(i)]=true;}
    FILE* outputs[N]{};Status report[N]{};
    for(int i=0;i<N;i++)if(active.find(string(",")+names[i]+",")!=string::npos){
        outputs[i]=fopen((dir+"/"+names[i]+".trace").c_str(),"wb");assert(outputs[i]);
    }
    B word[19]{},byte[19][8]{};
    // Architectural writer index per lane, independent of physical allocator.
    unsigned first[19][8]{},idwriter[256]{};
    Inst in;unsigned n=0;
    while(fread(&in,sizeof(in),1,stdin)){
        n++;
        for(int k=0;k<N;k++)if(outputs[k]){
            auto &t=report[k];Inst o=in;B sources[32]{};int count=0;
            for(B id:in.src)if(id){
                auto r=mapid[id];int len=count;
                if(!gpr(id)||k==RAW)sources[count++]=id;
                else if(k==BIJECT)sources[count++]=rename_id(id);
                else if(k==FULL)sources[count++]=r.root;
                else if(k==LAST)sources[count++]=word[r.root]?word[r.root]:id;
                else{
                    for(int q=r.offset;q<r.offset+r.width;q++){
                        B which=byte[r.root][q];
                        if(!which)continue; // no earlier defining instruction in this slice
                        assert(first[r.root][q]==idwriter[which]);
                        if(find(sources+len,sources+count,which)==sources+count)sources[count++]=which;
                    }
                    if(len==count){assert(!idwriter[id]);sources[count++]=id;}
                    if(count>len+1)t.split++;
                }
                t.cross+=sources[len]!=id;
                t.spalias+=r.root==6&&id!=6;
            }
            if(k==FULL||k==BIJECT){
                for(B &a:o.dst)a=k==FULL?mapid[a].root:rename_id(a);
            }
            if(k!=RAW){
                if(count>4){
                    // Deduplicate only if necessary to fit in the trace format.
                    int used=0;
                    for(int j=0;j<count;j++)if(find(sources,sources+used,sources[j])==sources+used)sources[used++]=sources[j];
                    count=used;
                }
                if(count>4){
                    t.overflow++; // report, fall back to current parent rather than dropping operands
                    count=0;
                    for(auto a:in.src)if(a)sources[count++]=gpr(a)&&word[mapid[a].root]?word[mapid[a].root]:a;
                }
                fill(begin(o.src),end(o.src),0);copy(sources,sources+count,o.src);
            }
            t.changed+=memcmp(o.src,in.src,4)!=0;
            for(auto a:o.dst)if(a)t.seen[a]=true,t.written[a]=true,t.dests++;
            for(auto a:o.src)if(a)t.seen[a]=true,t.sources++;
            for(auto a:in.dst)if(a)t.spalias+=mapid[a].root==6&&a!=6;
            t.multiwrite+=in.dst[0]&&in.dst[1]&&mapid[in.dst[0]].root==mapid[in.dst[1]].root;
            assert(!memcmp(&o,&in,10)&&!memcmp(o.addr,in.addr,48));
            if(k==BYTE||k==LAST)assert(!memcmp(o.dst,in.dst,2));
            assert(fwrite(&o,sizeof(o),1,outputs[k]));
        }
        for(B id:in.dst)if(gpr(id)){
            auto r=mapid[id];word[r.root]=id;idwriter[id]=n;
            for(int q=r.offset;q<r.offset+(r.width>=4?8:r.width);q++){
                byte[r.root][q]=id;first[r.root][q]=n;
            }
        }
    }
    assert(feof(stdin));
    for(int k=0;k<N;k++)if(outputs[k]){
        auto &t=report[k];
        cout<<names[k]<<','<<n<<','<<t.sources<<','<<t.dests<<','<<t.cross<<','<<t.changed<<','<<t.split<<','<<t.overflow<<','<<t.spalias<<','<<t.multiwrite<<','<<count(t.seen,t.seen+256,true)<<','<<count(t.written,t.written+256,true)<<'\n';
        assert(fclose(outputs[k])==0);
    }
}
