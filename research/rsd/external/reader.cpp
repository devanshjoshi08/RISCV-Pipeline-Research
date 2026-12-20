// Independent CBP record decoder and comparison with the unmodified CBP2025 reader.
// See reader.md. Link only the official gzstream source and zlib. No predictor.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <zlib.h>
#include "trace_reader.h"

#ifdef NDEBUG
#error The official reader requires assertion checks.
#endif

using Byte = std::uint8_t;
using PC = std::uint64_t;
static void require(bool condition,const char *what) {
    if (!condition) throw std::runtime_error(what);
}

struct Input {
    gzFile f;
    explicit Input(const char *path): f(gzopen(path,"rb")) {
        require(f!=nullptr && gzbuffer(f,256*1024)==0,"gzip open");
    }
    ~Input() { gzclose(f); }
    void bytes(void *buf,unsigned count) {
        require(gzread(f,buf,count)==int(count),"short record or bad gzip");
    }
    Byte byte() { Byte n; bytes(&n,1); return n; }
    Byte flag() { const auto n=byte(); require(n<=1,"invalid flag"); return n; }
    PC u64() { PC v; bytes(&v,8); return v; }
};

struct Sites {
    std::unordered_set<PC> full;
    std::unordered_map<std::uint32_t,unsigned> distinct;
    unsigned misaligned=0, high=0;
    void visit(PC pc) {
        misaligned+=(pc&3)!=0;
        if (full.insert(pc).second) {
            ++distinct[std::uint32_t(pc)];
            high+=(pc>>32)!=0;
        }
    }
    void report() const {
        unsigned collisions=0;
        for(const auto &i:distinct) collisions+=i.second>1;
        std::cout<<" "<<full.size()<<" "<<distinct.size()<<" "<<high
                 <<" "<<collisions<<" "<<misaligned;
    }
};

static void write32(std::ofstream &out,std::uint32_t x) {
    for(unsigned i=0; i<4; ++i) out.put(char((x>>(8*i))&255));
}

int main(int argc,char **argv) {
    unsigned n=0;
    try {
        require(argc==4,"usage: reader TRACE.gz OUTPUT.br COUNT (0 to EOF for samples)");
        const std::uint16_t endian=1;
        require(*reinterpret_cast<const Byte*>(&endian)==1,"reader requires a little-endian host");
        const unsigned count=std::stoul(argv[3]);
        Input in(argv[1]);
        TraceReader official(argv[1]);
        std::ofstream out(argv[2],std::ios::binary);
        require(out.good(),"cannot open branch output");
        Sites all,cond;
        unsigned branches=0,warm=0;
        while(!count || n<count) {
            PC pc;
            const auto got=gzread(in.f,&pc,8);
            if(!count && got==0 && gzeof(in.f)) {
                require(!official.readInstr(),"additional official records");
                break;
            }
            require(got==8,"insufficient compressed trace prefix");
            ++n;
            const auto type=in.byte();
            require(type<=11 && type!=8,"invalid instruction class");
            bool taken=false;
            PC next=pc+4;
            if(type==1 || type==2) {
                in.u64(); in.byte(); in.flag();
                if(type==2) in.flag();
            } else if((type>=3 && type<=5) || type>=9) {
                taken=in.flag();
                require(taken || type==3,"untaken unconditional");
                if(taken) next=in.u64();
            }
            std::array<Byte,256> regs;
            const auto inputs=in.byte();
            in.bytes(regs.data(),inputs);
            const auto outputs=in.byte();
            in.bytes(regs.data(),outputs);
            for(unsigned i=0;i<outputs;++i) {
                require(regs[i]<=65,"invalid output register");
                in.u64();
                if(regs[i]>=32 && regs[i]<=63) in.u64();
            }
            require(official.readInstr() && official.dpressed_input->good(),"incomplete official record");
            const auto &ins=official.mInstr;
            require(ins.mPc==pc && unsigned(ins.mType)==type && ins.mTaken==taken &&
                    ins.mNextPc==next && ins.mNumInRegs==inputs && ins.mNumOutRegs==outputs &&
                    is_cond_br(ins.mType)==(type==3),"decoder discrepancy");
            all.visit(pc);
            if(type==3) {
                ++branches;
                warm+=n<=400000;
                cond.visit(pc);
                write32(out,std::uint32_t(pc));
                write32(out,n);
                out.put(char(taken));
            }
        }
        out.close();
        require(out.good() && n==official.nInstr && n>0 && branches>0,"empty or incomplete result");
        std::cout<<"STATS "<<n<<" "<<branches<<" "<<warm<<" "<<gztell(in.f);
        all.report();
        cond.report();
        std::cout<<std::endl;
        return 0;
    } catch(const std::exception &e) {
        std::cerr<<"record "<<n<<" "<<e.what()<<std::endl;
        return 1;
    }
}
