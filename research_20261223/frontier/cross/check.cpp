#include "v2.hh"
#include <unordered_map>
#include <algorithm>
#include <iostream>
using namespace v2;
using namespace std;
struct Block{
    Word valid=0,store=0;
    Byte values[64]{};
};
int main(int argc,char**argv){
    assert(argc==4);
    int n=atoi(argv[3]);Stream stream(argv[1]);
    unordered_map<Word,Block> memory;
    long long reads=0,writes=0,known=0,stores=0,mis=0,smis=0,none=0,invalid=0,noGpr=0,flags=0,linear=0;
    for(int i=0;i<n;i++){
        auto&r=stream.next();
        for(int j=0;j<6;j++){
            if(r.size(j)>64 || (!r.address(j)&&r.size(j))){invalid++;continue;}
            if(r.address(j)&&!r.size(j)){none++;continue;}
            if(!r.size(j))continue;
            if(j<4)reads++;else writes++;
            if(j<4&&r.size(j)<=8){
                noGpr+=!(r.bytes[10]||r.bytes[11]);
                flags+=(r.bytes[10]==25||r.bytes[11]==25);
                linear+=r.bytes[119]==0;
            }
            for(int b=0;b<r.size(j);b++){
                Word a=r.address(j)+b;
                auto&block=memory[a>>6];Word bit=1ULL<<(a&63);
                if(j<4&&(block.valid&bit)){
                    bool wrong=block.values[a&63]!=r.byte(j,b);
                    ++known;mis+=wrong;
                    if(block.store&bit){stores++;smis+=wrong;}
                }
                block.valid|=bit;
                if(j>=4)block.store|=bit;else block.store&=~bit;
                block.values[a&63]=r.byte(j,b);
            }
        }
    }
    cout<<argv[2]<<','<<n<<','<<reads<<','<<writes<<','<<known<<','<<mis<<','<<stores<<','<<smis<<','<<none<<','<<invalid<<','<<noGpr<<','<<flags<<','<<linear<<'\n';
}
