#define USE_STRIP
#define ZSTD_STATIC_LINKING_ONLY
#include "strip.cc"
extern "C" {
struct LogLane{
 ZSTD_DCtx* d=nullptr;
 const unsigned char* data=nullptr;
 unsigned bytes=0,literals=0,seqHeader=0,litType=0,seqType=0,tree=0;
 int count=0;
};
void gather_tables(LogLane*,const LogLane*);
U entropy_only(LogLane*,unsigned char*,U);
}
struct Section{LogLane lane;U kind,size;};
struct SummaryRun{
 U64 trees=0,fse=0,treerep=0,seqrep=0,blocks_n=0,copies=0,isolated=0,filled=0,stream=0,margin=0,newtree=0,newtable=0,full=0;
 Bytes run(const Bytes& src,U original_size){
  vector<Section> plan;
  U p=ZSTD_frameHeaderSize(src.data(),src.size());
  while(true){
   U code=src[p]+(src[p+1]<<8)+(src[p+2]<<16);p+=3;
   Section a;a.kind=(code>>1)&3;a.size=code>>3;
   a.lane.data=src.data()+p;
   a.lane.bytes=a.kind==1?1:a.size;p+=a.lane.bytes;
   assert(p<=src.size()&&a.kind<=2);
   plan.push_back(a);
   if(code&1)break;
  }
  assert(p==src.size());
  LogLane* prior=nullptr;
  for(auto& b:plan)if(b.kind==2){
   auto& z=b.lane;gather_tables(&z,prior);prior=&z;
   trees+=z.tree;fse+=z.seqHeader;treerep+=z.litType==3;newtree+=z.litType==2;
   if(z.count)for(U k:{2,4,6}){
    seqrep+=((z.seqType>>k)&3)==3;newtable+=((z.seqType>>k)&3)==2;
   }
  }
  array<U,3> in={1,4,8};
  Bytes result(original_size),temporary(300000),literal_only(131072);
  U out=0;
  for(U t=0;t<plan.size();t+=8){
   U width=min(8u,U(plan.size())-t);
   vector<Slot> queue(width);
   for(U lane=width;lane>0;lane--){
    auto& b=plan[t+lane-1];auto& z=b.lane;
    op.clear();U n;
    if(b.kind==2)n=entropy_only(&z,temporary.data(),65537+lane);
    else if(b.kind==1){n=b.size;fill_n(temporary.data(),n,*z.data);}
    else{n=b.size;memcpy(temporary.data(),z.data,n);}
    assert(z.count==int(op.size()));
    fill(literal_only.begin(),literal_only.end(),0xac);
    U x=0,a=0;
    for(auto& e:op){
     if(e.code){isolated++;e.off=0;}
     assert(x+e.literal+e.match<=131072&&a+e.literal<=n);
     memcpy(literal_only.data()+x,temporary.data()+a,e.literal);
     a+=e.literal;x+=e.literal+e.match;
    }
    assert(x+n-a<=131072);
    memcpy(literal_only.data()+x,temporary.data()+a,n-a);
    Block local{0,U(op.size()),0,x+n-a,b.kind,z.bytes};
    auto& s=queue[lane-1];s.prepare(local,literal_only,8);
    copies+=op.size();filled+=n;stream+=s.a.size();margin=max(margin,U64(s.margin));blocks_n++;
    full+=local.stop==131072;
   }
   for(auto& s:queue){s.expand(result,out,in,8);out+=s.output;}
  }
  assert(out==original_size);
  for(auto& b:plan)if(b.kind==2)ZSTD_freeDCtx(b.lane.d);
  return result;
 }
};
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Bytes src(ZSTD_compressBound(x.size()));
 size_t size=ZSTD_compress(src.data(),src.size(),x.data(),x.size(),lv);
 assert(!ZSTD_isError(size));src.resize(size);
 SummaryRun z;auto actual=z.run(src,U(x.size()));assert(actual==x);
 cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<src.size()<<","<<z.blocks_n<<","<<z.full<<","<<z.copies<<","<<z.filled<<","<<z.isolated<<","<<z.trees<<","<<z.fse<<","<<z.newtree<<","<<z.newtable<<","<<z.treerep<<","<<z.seqrep<<","<<z.stream<<","<<z.margin<<"\n";
}
