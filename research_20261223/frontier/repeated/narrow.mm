#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <map>
#include <iostream>
#include <random>
#include <string>
#include <vector>
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
using namespace std;
using Buf=id<MTLBuffer>;
using Pipe=id<MTLComputePipelineState>;
using Clock=chrono::steady_clock;
struct Shape{int R,N,K;};
struct Test{
  id<MTLDevice> dev=MTLCreateSystemDefaultDevice();
  id<MTLCommandQueue> queue=[dev newCommandQueue];
  map<string,Pipe> pipes;
  Test(){
    auto opt=[MTLCompileOptions new];opt.mathMode=MTLMathModeSafe;opt.languageVersion=MTLLanguageVersion4_0;
    NSError* e=nil;auto src=[NSString stringWithContentsOfFile:@"narrow.metal" encoding:NSUTF8StringEncoding error:&e];assert(src);
    auto lib=[dev newLibraryWithSource:src options:opt error:&e];
    if(!lib){cerr<<e.localizedDescription.UTF8String<<'\n';exit(1);}
    for(string name:{"both32","half32","both64","half64"}){
       auto fn=[lib newFunctionWithName:[NSString stringWithUTF8String:name.c_str()]];assert(fn);
       auto p=[dev newComputePipelineStateWithFunction:fn error:&e];assert(p);
       pipes[name]=p;
    }
  }
  Buf buffer(int n){auto b=[dev newBufferWithLength:n options:MTLResourceStorageModeShared];assert(b);return b;}
  void run(Shape m,int reps){
    auto [r,n,k]=m;
    Buf w=buffer(r*k),x=buffer(n*k),q=buffer(n*k/2),y=buffer(r*n*4);
    auto a=(int8_t*)w.contents,b=(int8_t*)x.contents;auto c=(uint8_t*)q.contents;auto dst=(int32_t*)y.contents;
    mt19937 rng(723);
    for(int j=0;j<r*k;j++)a[j]=rng()%255-127;
    for(int j=0;j<n*k;j++)b[j]=rng()%16-8;
    for(int j=0;j<n*k;j+=2)c[j/2]=(b[j]&15)|((b[j+1]&15)<<4);
    vector<int32_t> ref;
    for(int rep=-1;rep<reps;rep++)for(int s=0;s<4;s++)@autoreleasepool{
       int a0=(s+rep+1)%4,t=a0>=2?64:32;bool half=a0%2;
       auto pipe=pipes.at(string(half?"half":"both")+to_string(t));
       auto start=Clock::now();
       auto cm=[queue commandBuffer];auto e=[cm computeCommandEncoder];
       [e setComputePipelineState:pipe];[e setBuffer:w offset:0 atIndex:0];[e setBuffer:half?q:x offset:0 atIndex:1];
       [e setBuffer:y offset:0 atIndex:2];[e setBytes:&m length:sizeof(m) atIndex:3];
       [e dispatchThreadgroups:MTLSizeMake(r/t*(n/t),1,1) threadsPerThreadgroup:MTLSizeMake(t*2,1,1)];
       [e endEncoding];[cm commit];[cm waitUntilCompleted];
       double wall=chrono::duration<double,micro>(Clock::now()-start).count();assert(!cm.error);
       if(rep<0){
          if(ref.empty())ref.assign(dst,dst+r*n);else assert(!memcmp(ref.data(),dst,4*r*n));
          for(int h=0;h<256;h++){
             int i=rng()%r,j=rng()%n,sum=0;for(int z=0;z<k;z++)sum+=int(a[i*k+z])*b[j*k+z];
             assert(sum==dst[i*n+j]);
          }
       }else cout<<r<<','<<n<<','<<k<<','<<rep<<','<<t<<','<<(half?4:8)<<','<<wall<<','<<1e6*(cm.GPUEndTime-cm.GPUStartTime)<<endl;
    }
  }
};
int main(int argc,char**argv){
 @autoreleasepool{
   Test t;int reps=argc>1?atoi(argv[1]):8;
   cout<<"out,rows,in,rep,tile,bits,wall,gpu\n";
   for(int n:{64,192,512})for(int d:{576,896}){
      int m=d==576?1536:4864;
      t.run({d,n,d},reps);t.run({2*m,n,d},reps);t.run({d,n,m},reps);
   }
 }
}
