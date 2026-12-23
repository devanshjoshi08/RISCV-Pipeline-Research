// Bounded native test and independent decoder for the 215-word kernel pair.
// The decoder only recognizes the emitted instructions and fails closed.
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <random>
#include <set>
#include <zlib.h>
using namespace std;
using U=uint64_t;using Word=uint32_t;using B=uint8_t;
using Vec=array<uint16_t,8>;
using Input=array<Vec,8>;using Output=array<Vec,12>;using Code=array<Word,215>;
extern "C" void neon_inplace(const Vec*,Vec*,U);
extern "C" void neon_fresh(const Vec*,Vec*,U);
struct Trace{
    gzFile f=nullptr;
    B written[128];
    int ptr=0;
    void byte(int x){assert(x>=0&&x<256);written[ptr++]=B(x);}
    template<class X>void add(const X&x){memcpy(written+ptr,&x,sizeof x);ptr+=sizeof x;}
    explicit Trace(const char*path){if(path){f=gzopen(path,"wb1");assert(f);}}
    ~Trace(){if(f)assert(gzclose(f)==Z_OK);}
    void emit(int pc,int kind,U ea,int a,int b,int d,Vec val,bool taken){
        if(!f)return;
        ptr=0;
        add(U(0x100000+4*pc));byte(kind);
        if(kind==1||kind==2){add(ea);byte(16);byte(0);if(kind==2)byte(0);}
        if(kind==3||kind==11){byte(taken);if(taken)add(ea);}
        assert(b<0||a>=0);
        byte(int(a>=0)+int(b>=0));if(a>=0)byte(a);if(b>=0)byte(b);
        byte(d>=0);if(d>=0){byte(d);if(d<32)add(bit_cast<array<U,2>>(val)[0]);else add(val);}
        assert(ptr<int(sizeof(written)));
        assert(gzwrite(f,written,ptr)==ptr);
    }
};
struct Row{
    int kind=0,producerA=0,producerB=0,regfile=0,n=0,next=0;
    U ea=0;Vec val{},a{},b{};bool taken=false;
    bool operator==(const Row&)const=default;
};
struct Machine{
    Vec rf[64]{};int at[64]{};
    U count;
    int same=0,edges=0;
    Output stores{};
    Trace log;
    Machine(U count,const char*path):count(count),log(path){
        rf[2]=bit_cast<Vec>(array<U,2>{count,0});
        rf[0]=bit_cast<Vec>(array<U,2>{0x200000,0});
        rf[1]=bit_cast<Vec>(array<U,2>{0x300000,0});
        rf[30]=bit_cast<Vec>(array<U,2>{0x400000,0});
    }
    Row step(Word op,int p,int n,const Input&in){
        Row r;r.next=p+1;
        int d=int(op&31)+32,a=int((op>>5)&31)+32,b=int((op>>16)&31)+32;
        Word kind=op&0xffe0fc00;
        if((op&0xffc00000)==0x3dc00000){
            assert(a==32);a=0;b=-1;int j=(op>>10)&4095;assert(j<8);
            r.kind=1;r.val=in[j];r.ea=0x200000+16*j;
        }else if((op&0xffc00000)==0x3d800000){
            assert(a==33);a=1;b=d;d=-1;int j=(op>>10)&4095;assert(j<12);
            r.kind=2;stores[j]=rf[b];r.ea=0x300000+16*j;
        }else if(op==0xd1000442){
            a=2;b=-1;d=2;r.kind=0;assert(count);count--;
            r.val=bit_cast<Vec>(array<U,2>{count,0});
        }else if(op==0xb5ffe7e2){
            a=2;b=-1;d=-1;r.kind=3;r.taken=count!=0;
            if(r.taken){r.ea=0x100020;r.next=8;}
        }else if(op==0xd65f03c0){
            a=30;b=-1;d=-1;r.kind=11;r.taken=true;r.ea=0x400000;
        }else{
            r.kind=6;
            if((op&0xfffffc00)==0x4e60b800){
                b=-1;
                for(int i=0;i<8;i++)r.val[i]=uint16_t(abs(int(bit_cast<int16_t>(rf[a][i]))));
            }else if((op&0xfff8fc00)==0x4f008400){
                a=b=-1;
                r.val.fill(uint16_t(((op>>16)&7)*32+((op>>5)&31)));
            }else if(kind==0x4e402800||kind==0x4e406800||kind==0x4e802800||kind==0x4e806800){
                int w=(kind&0x800000)?2:1;
                int odd=(kind>>14)&1;
                for(int i=0;i<8;i++){
                    auto&src=(i/w)%2?rf[b]:rf[a];
                    r.val[i]=src[(i/(w*2)*2+odd)*w+i%w];
                }
            }else for(int i=0;i<8;i++){
                auto x=rf[a][i],y=rf[b][i];
                if(kind==0x4e608400)r.val[i]=uint16_t(x+y);
                else if(kind==0x6e608400)r.val[i]=uint16_t(x-y);
                else if(kind==0x6e606400)r.val[i]=max(x,y);
                else if(kind==0x6e201c00)r.val[i]=x^y;
                else{cerr<<"Bad opcode "<<hex<<op<<dec<<" at "<<p<<"\n";abort();}
            }
            same+=d==a||d==b;
        }
        if(a>=0){r.producerA=at[a];r.a=rf[a];r.n++;edges+=!!at[a];}
        if(b>=0){r.producerB=at[b];r.b=rf[b];r.n++;edges+=!!at[b];}
        if(d>=0){rf[d]=r.val;at[d]=n;r.regfile=d<32?1:2;}
        log.emit(p,r.kind,r.ea,a,b,d,r.val,r.taken);
        return r;
    }
};
static Input make_input(mt19937_64&rng){
    Input v{};for(auto&a:v)for(auto&b:a)b=uint16_t(rng());
    return v;
}
static void generate(const Code (&code)[2]){
    mt19937_64 rng(0x7135f221);
    Input values=make_input(rng);
    cout<<"loops,macros,edges,inplace_overlaps,fresh_overlaps,different_result0\n";
    for(int loops:{1,2,17,101,6000}){
        Machine a(loops,loops==6000?"inplace.gz":nullptr),b(loops,loops==6000?"fresh.gz":nullptr);
        int n=0;
        set<Vec> seen;
        for(int p=0;p<215;){
            n++;
            Row u=a.step(code[0][p],p,n,values),v=b.step(code[1][p],p,n,values);
            assert(u==v);
            if(p==40)seen.insert(u.val);
            p=u.next;
        }
        assert(n==21+194*loops&&a.edges==b.edges&&a.stores==b.stores);
        assert(a.same==loops*40&&b.same==0);
        Output u{},v{};
        neon_inplace(values.data(),u.data(),loops);
        neon_fresh(values.data(),v.data(),loops);
        assert(u==a.stores&&v==b.stores);
        cout<<loops<<","<<n<<","<<a.edges<<","<<a.same<<","<<b.same<<","<<seen.size()<<"\n";
    }
}
static void timing(){
    mt19937_64 rng(0x25cc5416);constexpr int loops=100000;
    cout<<"pair,first,loops,inplace_ns,fresh_ns,checksum\n";
    for(int k=-4;k<31;k++){
        bool first=rng()&1;
        auto x=make_input(rng);
        Output out[2]{};
        long long duration[2];
        for(int t:{int(first),int(!first)}){
            auto f=t?neon_fresh:neon_inplace;
            auto start=chrono::steady_clock::now();
            f(x.data(),out[t].data(),loops);
            duration[t]=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        }
        assert(out[0]==out[1]);
        U check=0;
        for(auto&v:out[0])for(auto x:v)check=31*check+x;
        if(k>=0)cout<<k<<","<<(first?"fresh":"inplace")<<","<<loops<<","<<duration[0]<<","<<duration[1]<<","<<check<<"\n";
    }
}
int main(int argc,char**argv){
    static_assert(sizeof(Vec)==16&&endian::native==endian::little);
    if(argc>1){assert(string(argv[1])=="time");timing();return 0;}
    Code c[2];FILE*f=fopen("kernel.bin","rb");assert(f&&fread(c,sizeof(c),1,f)==1&&fgetc(f)==EOF&&fclose(f)==0);
    generate(c);
}
