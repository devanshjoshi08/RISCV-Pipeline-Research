#pragma once
// Stream of predicted NG history symbols, grouped in K-event words.
// Adjacent raw words feed (1) ordinary forward folds, (2) the stream of
// committed training folds, and (3) exact restore of any live checkpoint.
namespace unpack {
using namespace archive;
#if defined(BUNDLE16)
constexpr int K=16,M=72,Z=1,P=21;
constexpr std::array<int,25> offsets{0,1,2,3,4,5,6,7,8,9,10,11,12,14,15,16,17,23,24,32,33,44,45,62,63};
#elif defined(BUNDLE32)
constexpr int K=32,M=40,Z=1,P=24;
constexpr std::array<int,18> offsets{0,1,2,3,4,5,6,7,8,9,11,12,16,17,22,23,31,32};
#else
constexpr int K=8,M=71,Z=2,P=18;
constexpr std::array<int,32> offsets{0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,17,20,21,23,24,28,29,33,34,46,47,64,65,89,90,125};
#endif
constexpr int N=M*Z,R=(C+K-2)/K+1,AW=(D-P)*50;
static_assert(C==128 && N>=R+(H+K-1)/K && (K==8||N%R==0));
using Token=unsigned char;
using Word=std::array<Token,K>;
using Anchor=std::array<std::array<unsigned,3>,D-P>;
constexpr int word(int distance){return (distance+K-1)/K;}
constexpr int index(int offset){for(int i=0;i<int(offsets.size());i++)if(offsets[i]==offset)return i;return -1;}
constexpr bool feasible(){
 for(int i=0;i<int(offsets.size());i++){
    for(int j=0;j<i;j++)if((offsets[i]-offsets[j])%M==0)return false;
 }
 // Every offset occurs. The sole non-coaccessed distance is
 // the antipodal pair in the N=142 configuration.
 for(int x:offsets){
    bool used=false;
    for(int j=0;j<D;j++)for(int d=0;d<K;d++)if(word(len[j]-d)==x)used=true;
    if(!used)return false;
 }
 for(int v=1;v<N;v++){
    bool joint=false;
    for(int x:offsets)for(int y:offsets)if((x+N-y)%N==v)joint=true;
    if(joint!=(v%M!=0))return false;
 }
 for(int j=0;j<D;j++)for(int d=0;d<K;d++)if(index(word(len[j]-d))<0)return false;
 for(int age=1;age<=len[P-1];age++)if(index(word(age))<0)return false;
 return true;
}
struct Frame{
 std::array<Word,offsets.size()> w{};
 // Offset d is the number of completed symbols of this group. Age 1 is
 // the newest prior symbol. Ages at or below zero are never queried.
 inline unsigned at(int d,int age)const{
    int dist=age-d,off=word(dist),lane=off*K-dist;
    int id=index(off);assert(age>0&&lane>=0&&lane<K&&id>=0);
    return w[id][lane];
 }
 inline void roll(State&s,int d,unsigned incoming)const{
    for(int j=0;j<D;j++){
       int out=at(d,len[j]);
       for(int z=0;z<3;z++){
          auto&f=s[j][z];int b=width[z];
          f=rot(f,5,b)^incoming^rot(out,5*len[j],b);
       }
    }
 }
 State unfold(const Anchor&anchor,int d)const{
    State s{};std::array<unsigned,3> prefix{};
    int next=0;
    for(int age=1;age<=len[P-1];age++){
       auto u=at(d,age);
       for(int z=0;z<3;z++)prefix[z]^=rot(u,5*(age-1),width[z]);
       if(age==len[next])s[next++]=prefix;
    }
    assert(next==P);
    for(int j=P;j<D;j++)for(int z=0;z<3;z++){
       int b=width[z],m=len[j];
       auto f=rot(anchor[j-P][z],5*d,b);
       for(int i=0;i<d;i++){
          f^=rot(at(d,i+1),5*i,b);
          f^=rot(at(d,m+i+1),5*(m+i),b);
       }
       s[j][z]=f;
    }
    return s;
 }
};
struct Store{
 // Logical 5K-bit words and AW-bit anchors. C++ arrays are byte expanded.
 std::array<std::array<Word,Z>,M> ring{};
 std::array<Anchor,R> checkpoints{};
 int tail=0,floor=0,c=0,livegroup=-1,traingroup=-1;
 int overwrites=0,same=0,newer=0,oldest=0,full=0;
 State live{},train{};Frame current,trainer;
 Word& address(int g){
    // All negative addresses refer to zero prehistory before startup.
    assert(g>=-offsets.back());int pos=(g+N)%N;
    return ring[pos%M][pos/M];
 }
 void open(Frame&x,int g,bool current_word){
    // Prefix at a predictor boundary does not need slot zero. Restore
    // reads it only when the target group has already been written.
    x.w[0]=current_word?address(g):Word{};
    for(int j=1;j<int(offsets.size());j++)x.w[j]=address(g-offsets[j]);
 }
 State check(int t){
    assert(t>=floor&&t<tail);
    int g=t/K;Frame copy;
    if(g!=livegroup)open(copy,g,true);
    return (g==livegroup?current:copy).unfold(checkpoints[g%R],t%K);
 }
 void commit(unsigned actual){
    assert(c<tail);int g=c/K,d=c%K;
    if(g!=traingroup){traingroup=g;open(trainer,g,false);}
    // Direction/targets in the retirement stream regenerate the token.
    trainer.roll(train,d,actual);trainer.w[0][d]=actual;
    ++c;floor=c;
 }
 void redirect(int t){
    assert(t>=floor&&t<tail);int g=t/K;
    oldest+=tail-t==C;
    if(g!=livegroup){open(current,g,true);livegroup=g;newer++;}
    else same++;
    live=current.unfold(checkpoints[g%R],t%K);
    // All younger bits and anchors may stay physically dirty. The cursor
    // prevents their use until they have been redefined.
    overwrites+=tail-t;tail=t;
 }
 void push(unsigned token){
    assert(tail-floor<C);int g=tail/K,d=tail%K;
    if(!d){
       if(livegroup!=g){livegroup=g;open(current,g,false);}
       std::copy(live.begin()+P,live.end(),checkpoints[g%R].begin());
    }
    assert(g==livegroup);
    current.roll(live,d,token);current.w[0][d]=token;
    if(d==K-1)address(g)=current.w[0];
    tail++;full+=tail-floor==C;
 }
};
}
