#include "../frontier/timing.hpp"
#include <map>
int main(){
    auto in=fopen("probe.bin","rb"),up=fopen("updates.bin","rb");
    assert(in&&up);
    I arch=0,cond=0,err=0,all=0,counts[2][6]{};
    I rows[2];
    Event e;
    while(fread(&e,sizeof e,1,stdin)){
        arch+=e.end();
        if(e.kind()!=3)continue;
        assert(fread(rows,sizeof(rows),1,in)==1);
        all++;
        if(arch<=400000)continue;
        cond++;err+=bool(e.cost);
        bool taken=(e.fields>>52)&1;
        for(I j:{0u,1u}){
            I c=rows[j];
            bool vote=(c>>5)&1;
            I hits=(c>>6)&63,confidence=(c>>12)&63,bypass=(c>>18)&63,blocked=(c>>24)&63;
            auto &t=counts[j];
            assert(vote==(taken!=bool(e.cost))&&confidence<=hits&&hits<=blocked&&blocked+bypass<=30);
            t[0]+=blocked;t[1]+=bypass;t[2]+=hits;t[3]+=confidence;t[4]+=hits!=0;t[5]+=confidence!=0;
            if(!hits)assert((c&31)==(vote?31u:0u));
            if(!confidence)assert((c&31)==((c&1)?31u:0u));
            if(hits==confidence)assert(((c>>4)&1)==vote);
            if((c&31)!=(vote?31u:0u))printf("%u %u %u %u %u\n",j,arch,c,I(taken),e.ex()-e.fetch());
        }
    }
    assert(arch==2400000&&feof(stdin)&&getc(in)==EOF);
    I tick=0,changes=0,tags=0,flips=0,mag=0,weak=0,extra[2]{};
    std::array<I,120> banks{};
    I x[2];
    while(fread(x,sizeof x,1,up)){
        assert(x[0]>=tick);
        if(x[0]!=tick){tick=x[0];banks.fill(0);}
        I b=x[1]&31,row=(x[1]>>5)&1023;
        assert(b<30);
        bool tag=(x[1]>>15)&1,flip=(x[1]>>16)&1;
        bool found=false;
        for(I i=b*4;i<b*4+4;i++)found|=banks[i]!=0;
        extra[0]+=found;
        extra[1]+=banks[b*4+(row&3)]++>0;
        changes++;tags+=tag;flips+=flip;mag+=!(tag||flip);weak+=!(tag||flip)&&((x[1]>>17)&1);
    }
    assert(feof(up));
    fprintf(stderr,"%u %u %u %u %u %u %u %u %u %u",cond,err,all,changes,tags,flips,mag,weak,extra[0],extra[1]);
    for(auto &ar:counts)for(I val:ar)fprintf(stderr," %u",val);
    fprintf(stderr,"\n");
}
