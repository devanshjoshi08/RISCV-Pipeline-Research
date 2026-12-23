// Decode ChampSim input_instr register conventions. Only successive observed IPs supply targets.
// The last record supplies lookahead. It is deliberately excluded from the denominator.
#include "edges.h"
struct Record{u64 pc;u8 br,take,d[2],s[4];u64 dst[2],src[4];};
static_assert(sizeof(Record)==64);
Kind classify(const Record &r){
    bool ws=false,wi=false,rs=false,ri=false,rf=false,ro=false;
    for(u8 reg:r.d){ws|=reg==6;wi|=reg==26;}
    for(u8 reg:r.s){if(!reg) continue; rs|=reg==6;ri|=reg==26;rf|=reg==25;ro|=reg!=6&&reg!=25&&reg!=26;}
    if(!wi)return NONE;
    if(!rs&&!rf&&!ro)return JMP;
    if(!rs&&!ri&&!rf&&ro)return IJMP;
    if(!rs&&ri&&!ws&&(rf||ro))return COND;
    if(rs&&ri&&ws&&!rf)return ro?ICALL:CALL;
    if(rs&&!ri&&ws)return RET;
    return OTHER;
}
int main(int argc,char** argv){
    if(argc!=4)return 1;
    const int width=std::stoi(argv[2]);
    if(width!=64&&width!=512)return 1;
    alignas(8) u8 raw[512];
    u64 n=0,marked=0,taken=0,gap=0,repeat=0,nobr=0,extra=0,imp=0,alt=0,badnot=0,explic=0,changed=0;
    std::array<u64,8> counts={};
    std::unordered_map<u64,u64> targets;
    std::unordered_map<u64,Kind> kinds;
    std::unordered_set<u64> all_taken;
    FILE* out=fopen(argv[3],"wb");if(!out)return 1;
    Record last{};Kind k=NONE;u64 start=0;bool broken=true;
    while(fread(raw,1,width,stdin)==size_t(width)){
        Record r{};std::memcpy(&r,raw,sizeof(r));if(r.br>1||r.take>1)throw std::runtime_error("nonboolean");
        if(n>0){
            const bool jump=k!=NONE&&((k!=COND&&k!=OTHER)||last.take);
            bool outside=(r.pc-last.pc>15);
            bool repeatpc=r.pc==last.pc;
            if(!jump){gap+=outside;repeat+=repeatpc;}
            marked+=last.br;
            nobr+=last.br&&k==NONE;
            extra+=!last.br&&k!=NONE;
            imp+=jump&&!last.take;
            badnot+=k==COND&&!last.take&&outside;
            taken+=jump;
            counts[k]++;
            if(k!=NONE){
                if(jump){
                    all_taken.emplace(last.pc);
                    if(k==JMP||k==CALL||k==COND){
                        auto [t,fresh]=targets.emplace(last.pc,r.pc);
                        alt+=!fresh&&t->second!=r.pc;
                    }
                }
                auto [t,fresh]=kinds.emplace(last.pc,k);
                changed+=!fresh&&t->second!=k;
                Edge edge{last.pc,r.pc,start,u32(n-1),u8(k),u8(jump),u8(broken),0};
                if(fwrite(&edge,sizeof(edge),1,out)!=1)throw std::runtime_error("write");
            }
            if(jump||outside){start=r.pc;broken=!jump;}
        }else start=r.pc;
        last=r;k=classify(r);
        if(width==512&&(raw[121]&1)){
            if(raw[120]>7)throw std::runtime_error("bad explicit type");
            k=Kind(raw[120]);explic++;
        }
        n++;
    }
    if(fclose(out)||n<=1)throw std::runtime_error("short");
    std::cout<<argv[1]<<","<<n-1<<","<<marked<<","<<taken<<","<<gap<<","<<repeat<<","<<nobr<<","<<extra<<","<<imp<<","<<alt<<","<<badnot<<","<<explic<<","<<changed<<","<<kinds.size()<<","<<all_taken.size();
    for(auto c:counts)std::cout<<","<<c;
    std::cout<<"\n";
}
