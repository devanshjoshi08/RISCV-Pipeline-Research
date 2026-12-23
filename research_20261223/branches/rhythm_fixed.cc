#define RHYTHM_LIB
#include "rhythm.cc"
struct Event{u64 pc;u32 f,x,n,flags;};
static_assert(sizeof(Event)==24);
int main(int argc,char**argv){
 assert(argc==5);
 array<runs::Predictor,3> pred{runs::Predictor(64,atoi(argv[2])),runs::Predictor(64,atoi(argv[2])),runs::Predictor(64,atoi(argv[2]))};
 array<string,3> names;
 for(int j=0;j<3;j++){
   auto&r=pred[j];names[j]=string(argv[3])+"."+to_string(j);
   r.idtag=names[j].c_str();r.timed=true;r.extended=true;r.source_policy=j;
 }
 int lag=atoi(argv[4]);
 ifstream stream(argv[1],ios::binary|ios::ate);
 assert(stream&&stream.tellg()>0&&size_t(stream.tellg())%sizeof(Event)==0);
 vector<Event> input(size_t(stream.tellg())/sizeof(Event));stream.seekg(0);
 stream.read((char*)input.data(),input.size()*sizeof(Event));assert(stream);
 u32 n=0,f=0;
 for(auto&e:input){
   assert(e.n>n&&e.n<=2400000&&e.f>=f&&e.f<e.x&&e.flags<4&&e.pc);
   n=e.n;f=e.f;
   Control c{e.pc,0,int(e.n)-1,COND,bool(e.flags&1)};
   for(auto&r:pred)r.at(c,{bool(e.flags&2),0,0},e.f,u64(e.x)+lag);
 }
 for(auto&r:pred)r.report(r.idtag);
}
