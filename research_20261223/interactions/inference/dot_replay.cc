#include "cache.hh"
#include <sstream>
struct Dot:Replay {
    template<typename T>
    void dot(const Shape&s){
        if(s.m<=0||s.n<=0||s.k<=0||s.m%s.mr||s.n%s.nr||s.k%s.nc||s.nr>64||s.nc%16)
            throw std::invalid_argument("bad tile");
        std::string path="build/dot_"+std::to_string(s.order)+".bin";
        std::ifstream file(path,std::ios::binary|std::ios::ate);
        if(!file)throw std::runtime_error(path);
        std::vector<char> text(file.tellg());file.seekg(0);file.read(text.data(),text.size());
        if(text.size()>=STOP-CODE)throw std::runtime_error("oversized");
        std::vector<T>a(s.m*s.k),b(s.n*s.k);
        std::vector<float>c(s.m*s.n),gold(c.size());
        for(int i=0;i<s.m;i++)for(int k=0;k<s.k;k++)a[i*s.k+k]=T(1+(i+2*k)%3);
        for(int j=0;j<s.n;j++)for(int k=0;k<s.k;k++)b[j*s.k+k]=T(1+(j+3*k)%5);
        for(int i=0;i<s.m;i++)for(int j=0;j<s.n;j++){
            int sum=0;
            for(int k=0;k<s.k;k++)sum+=(1+(i+2*k)%3)*(1+(j+3*k)%5);
            gold[i*s.n+j]=float(sum);
        }
        U job[]={A+s.ashift,W+s.offset,C+s.cshift,U(s.m),U(s.n),U(s.k),U(s.mr),U(s.nr),U(s.nc)};
        ok(uc_open(UC_ARCH_ARM64,UC_MODE_ARM,&uc));
        region(CODE,4096);region(SP,65536);region(PARAM,4096);
        region(A,s.ashift+sizeof(T)*a.size()+256);
        region(W,s.offset+sizeof(T)*b.size()+256);
        region(C,s.cshift+4*c.size()+256);
        ok(uc_mem_write(uc,CODE,text.data(),text.size()));
        ok(uc_mem_write(uc,A+s.ashift,a.data(),sizeof(T)*a.size()));
        ok(uc_mem_write(uc,W+s.offset,b.data(),sizeof(T)*b.size()));
        ok(uc_mem_write(uc,PARAM,job,sizeof(job)));
        reg(UC_ARM64_REG_X0,PARAM);reg(UC_ARM64_REG_LR,STOP);reg(UC_ARM64_REG_SP,SP+32768);
        uc_hook h1,h2;
        ok(uc_hook_add(uc,&h1,UC_HOOK_CODE,(void*)on_code,this,1,0));
        ok(uc_hook_add(uc,&h2,UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,(void*)on_mem,this,1,0));
        events.reserve(std::min(size_t(1000000),a.size()*s.n/4+10000));
        ok(uc_emu_start(uc,CODE,STOP,0,0));
        ok(uc_mem_read(uc,C+s.cshift,c.data(),4*c.size()));
        if(c!=gold)throw std::runtime_error("wrong dot output");
        auto volume=sizeof(T)*s.m*s.n*s.k;
        if(bytes[0]!=volume||bytes[1]!=volume||bytes[2]!=4ULL*s.m*s.n*(2*s.k/s.nc-1))
            throw std::runtime_error("dot transfer accounting");
    }
};
int main(){
    header();std::string label,line;
    while(std::getline(std::cin,line)){
        if(line.empty()||line[0]=='#')continue;
        std::istringstream row(line);Shape s{};int mask=1;
        if(!(row>>label>>s.m>>s.n>>s.k>>s.mr>>s.nr>>s.nc>>s.order>>s.offset>>s.ashift>>s.cshift>>mask))
            throw std::runtime_error("bad shape");
        Dot d;
        if(s.order)d.dot<__fp16>(s);else d.dot<float>(s);
        for(int kind=0;kind<5;kind++)if((mask>>kind)&1){
            auto stream=split(d,kind);
            simulate(stream,label,s,kind,d.instructions,0);
        }
        std::cout.flush();
    }
}
