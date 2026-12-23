// Control only. The baseline logs the seven low bits consumed at each site.
// Never use this tape as an implementable predictor. Reference and replay must share
// the same dynamic correct-path conditionals, ordered feedback and event identities.
struct Choices {
    struct Row {
        uint32_t id;
        uint8_t values[12];
        explicit Row(uint32_t n=0):id(n){std::fill(values,values+12,uint8_t(255));}
    };
    static_assert(sizeof(Row)==16);
    std::vector<Row> tape;
    uint64_t ord[2]{},index=0,phase=0;
    uint64_t hist=0;
    int64_t ptr=0;
    uint32_t serial=0;
    uint64_t calls=0,miss=0,different=0,used=0,wrote=0;
    unsigned sites=0;
    bool recording=false,replaying=false;
    std::string file;
    void setup(){
        recording=random_mode==2;
        replaying=random_mode==3||random_mode==6||random_mode==7;
        if(!recording&&!replaying)return;
        char *loc=std::getenv("STABILITY_TAPE");assert(loc&&*loc);
        file=loc;
        if(recording){tape.reserve(600000);return;}
        std::ifstream f(file,std::ios::binary|std::ios::ate);assert(f);
        auto n=int64_t(f.tellg());assert(n>0&&n%sizeof(Row)==0);
        tape.resize(n/sizeof(Row));f.seekg(0);
        assert(f.read(reinterpret_cast<char*>(tape.data()),n));
    }
    void event(uint64_t n,int ph,uint64_t x,int64_t y){
        assert(ph==0||ph==1);
        serial=n;hist=x;ptr=y;phase=ph;sites=0;index=ord[ph]++;
        if(recording&&ph)tape.emplace_back(n);
        if(recording||replaying){
            assert(index<tape.size()&&tape[index].id==n);
        }
    }
    int take(unsigned id,uint32_t native){
        assert(id>=1&&id<=6);++calls;
        int k=phase*6+id-1;
        assert(!(sites&(1u<<k)));sites|=1u<<k;
        auto key=(uint64_t(serial)<<4)+k+seed_key*0x9e3779b97f4a7c15ULL;
        if(random_mode==4)return int(scramble(key));
        if(random_mode==8)return int(scramble(calls+seed_key*0x9e3779b97f4a7c15ULL));
        if(recording){
            assert(tape[index].values[k]==255);
            tape[index].values[k]=native&127;wrote++;
        }
        if(replaying){
            auto ref=tape[index].values[k];
            bool replace=random_mode==3||(random_mode==6&&id<=3)||(random_mode==7&&id>=4);
            if(ref==255)++miss;
            else different+=(native&127)!=ref;
            if(replace){
                used++;
                // No baseline draw at this event. Give this arm its own
                // deterministic variate. Count how often this is necessary.
                if(ref==255)return int(scramble(key));
                return ref;
            }
        }
        return int(native);
    }
#ifdef ONE_DRAIN
    unsigned clock=0, start=0;
    FILE* log=nullptr;
    void audit(int site,uint64_t before,uint64_t phist,int64_t ptghist,uint64_t after){
        if(!log||clock<start||clock>start+5000)return;
        fprintf(log,"%u,%llu,%u,%llu,%d,%llu,%llu,%lld,%llu\n",clock,(unsigned long long)calls,serial,
            (unsigned long long)phase,site,(unsigned long long)before,(unsigned long long)phist,
            (long long)ptghist,(unsigned long long)after);
    }
#endif
    void finish(){
        assert(ord[0]==ord[1]);
        if(recording){
            std::ofstream f(file,std::ios::binary);
            f.write(reinterpret_cast<const char*>(tape.data()),tape.size()*sizeof(Row));assert(f);
        }
        if(replaying||recording)assert(ord[0]==tape.size());
    }
} choices;
