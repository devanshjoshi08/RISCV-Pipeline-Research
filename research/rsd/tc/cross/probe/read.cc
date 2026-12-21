// Rebuild both hardware keys without any calls into the SoomRV RTL.
#include <cstdint>
#include <cstring>
#include <cassert>
#include <array>
#include <cstdio>
#include <cstdlib>
using U=uint64_t;
unsigned key(unsigned i, unsigned pc,U h,bool literal) {
    unsigned width=2<<i;
    if(literal && i==4 && ((h^(h>>12))&0xfffff)==0){
        unsigned n=32;
        while(n<63 && !(((h>>n)^(h>>(n-12)))&1))n++;
        h^=U(159-n)<<24;
    }
    if(width<64)h&=(U(1)<<width)-1;
    U d=h^((h>>1)|((h&1)<<(width-1)));
    U r=pc^(pc>>8)^(pc>>16),t=pc;
    for(;h;h>>=8)r^=h;
    for(;d;d>>=9)t^=d;
    return unsigned(((r&255)<<9)|(t&511));
}
struct Counts {
    unsigned n=0,regular=0,miss=0,alt_save=0,alt_cost=0,post_save=0,post_cost=0,
        altered=0,different_input=0,replaced=0,same_tag=0,late=0,late_error=0,
        miskey_only=0,evict_only=0,init=0,init_flip=0,bypass_save=0,bypass_cost=0,
        new_outcome=0,override=0,source_opposite=0,alt_opposite=0,no_alloc=0,
        pred_age=0,modified_age=0,wrong_offset=0;
    void report(unsigned k,int group) const {
        if(!n)return;
        printf("%u,%d",k,group);
        for(auto f:{n,regular,miss,alt_save,alt_cost,post_save,post_cost,altered,different_input,
            replaced,same_tag,late,late_error,miskey_only,evict_only,init,init_flip,bypass_save,bypass_cost,
            new_outcome,override,source_opposite,alt_opposite,no_alloc,pred_age,modified_age,wrong_offset})printf(",%u",f);
        puts("");
    }
};
U hex(char *&p){
    assert(*p==' ');p++;
    auto q=p;
    U v=0;
    for(;*p!=' ' && *p!='\n';p++){
        char c=*p;
        assert((c>='0'&&c<='9')||(c>='a'&&c<='f'));
        v=v*16+(c>='a'?c-'a'+10:c-'0');
    }
    assert(p!=q);
    return v;
}
static Counts tab[6][7];
int main(int argc,char** argv) {
    assert(argc==2);
    bool literal=atoi(argv[1]);
    unsigned tick=0;bool emitted=false;
    char line[1024];
    while(fgets(line,sizeof(line),stdin)){
        char *p=line+1;
        if(!strncmp(line,"B ",2)){
            hex(p);auto f=hex(p);
            assert(*p=='\n');
            auto &b=tab[0][0];
            b.n++;
            b.miss+=((f>>2)^f)&1;
            continue;
        }
        if(strncmp(line,"P ",2)){
            fputs(line,stderr);
            continue;
        }
        unsigned bank=hex(p),start=hex(p),pc=hex(p);
        auto h=hex(p);
        unsigned before=hex(p),epoch=hex(p),owner=hex(p);
        auto prior=hex(p);
        unsigned cycle=hex(p);
        auto upd=hex(p);
        unsigned requested=hex(p),last=hex(p),epoch2=hex(p),tag=hex(p),f=hex(p);
        assert(bank>0 && bank<=5 && (*p=='\n') && (f>>20)==0);
        assert(cycle>start && cycle>tick && epoch<start && last>=epoch && last<cycle && epoch2<cycle);
        tick=cycle;
        assert(key(bank,pc,h,literal)==before);
        assert(key(bank,pc,upd,literal)==requested);
        if(epoch)assert(key(bank,owner,prior,literal)==before);
        else assert(!owner && !prior && !(before&511));
        if((before>>9)==(requested>>9)){
            assert(last==epoch2);
            if(last==epoch)assert(tag==(before&511));
        }
        auto bit=[f](unsigned n){return (f>>n)&1;};
        unsigned vote=bit(19),ooff=(f>>16)&7,odir=bit(15),off=(f>>12)&7,poff=(f>>9)&7;
        bool regular=bit(6),active=bit(7)&&bit(8);
        unsigned previous=bit(5),alt=bit(4),final=bit(3),actual=bit(2);
        bool init=bit(1),flip=bit(0);
        assert(upd==((active && off>poff)?((h<<1)|final):h));
        if(regular)assert(off==poff && active && vote==previous);
        if(init)assert(start==epoch+1);
        unsigned w=2<<bank;
        bool sameHist=(w==64?h==prior:!((h^prior)&((U(1)<<w)-1)));
        int group=!epoch?1:(owner!=pc?2:(off!=ooff?3:(sameHist?4:5)));
        if(group==2 && (pc>>3)==(owner>>3) && off==ooff)group=6;
        auto &c=tab[bank][group];
        c.n++; c.regular+=regular; c.miss+=vote!=actual;
        c.alt_save+=regular && vote!=actual && alt==actual;
        c.alt_cost+=regular && vote==actual && alt!=actual;
        c.post_save+=regular && final!=actual && alt==actual;
        c.post_cost+=regular && final==actual && alt!=actual;
        bool changed=before!=requested,evicted=last!=epoch,bad=tag!=(requested&511);
        c.altered+=changed; c.different_input+=upd!=h;
        c.replaced+=evicted; c.same_tag+=evicted&&!changed&&!bad;
        if(bad&&!emitted){
            fprintf(stderr,"F %u %u %u %016llx %u %u %u %u %u %u %u %u %u %u\n",cycle,bank,pc,
                (unsigned long long)upd,requested>>9,requested&511,tag,start,epoch,last,epoch2,changed,evicted,actual);
            emitted=true;
        }
        c.late+=bad; c.late_error+=bad && previous!=actual;
        c.miskey_only+=changed && bad && !evicted;
        c.evict_only+=evicted && bad && !changed;
        assert(!bad || changed || evicted);
        c.init+=init; c.init_flip+=init && flip;
        c.bypass_save+=regular && flip && vote!=actual;
        c.bypass_cost+=regular && flip && vote==actual;
        c.new_outcome+=epoch && actual!=odir;
        c.override+=regular && final!=vote;
        c.source_opposite+=epoch && actual!=odir && regular && vote!=actual;
        c.alt_opposite+=epoch && actual!=odir && regular && vote!=actual && alt==actual;
        c.no_alloc+=!epoch;
        c.pred_age+=((h^(h>>12))&0xfffff)==0;
        c.modified_age+=epoch && ((h^(h>>12))&0xfffff)==0 && ((prior^(prior>>12))&0xfffff)!=0;
        c.wrong_offset+=off!=poff;
    }
    for(unsigned k=0;k<=5;k++)for(int g=0;g<=6;g++)tab[k][g].report(k,g);
}
