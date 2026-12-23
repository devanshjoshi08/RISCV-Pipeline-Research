#pragma once
// Counter-based measurements. Not a replacement for the official PRNG.
// The complete key is (seed, macro number, callback phase, call site, draw).
namespace erng {
struct Audit{
 int stale=0,spurious=0,missed=0,reverted=0,looplive=0,published=0;
 int draws=0,allocdraws=0;
};
inline Audit audit;
inline int seed=-1;
inline bool issuepred=false,repair=false;
inline u64 stamp=0;
inline int step=0;
inline int start=0;
inline u8 nth[6]{};
inline void begin(u64 n,int phase){
 stamp=n;step=phase;memset(nth,0,sizeof(nth));
}
inline int draw(int site){
 assert(site>=0&&site<6&&step>0);
 int rank=nth[site]++;
 assert(rank<255);
 if(stamp>=start){audit.draws++;audit.allocdraws+=site==1;}
 u64 coordinate=(stamp<<16)|(u64(step)<<12)|(u64(site)<<8)|rank;
 return int(scramble(scramble(0x851a13ebd5ULL+seed)^coordinate));
}
inline void notice(bool reeval,bool issue,bool actual,size_t size,bool valid){
 issuepred=issue;
 if(stamp<start)return;
 audit.published++;audit.looplive+=valid;
 if(reeval==issue)return;
 audit.stale++;
 if(issue!=actual)audit.missed++;
 else{audit.spurious++;audit.reverted+=size>1;}
}
}
