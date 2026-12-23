#pragma once
#include "speed.hh"
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalPerformanceShaders/MetalPerformanceShaders.h>
using Buf=id<MTLBuffer>;
using Cmd=id<MTLCommandBuffer>;
using Pipe=id<MTLComputePipelineState>;
using GPU=id<MTLDevice>;
using Queue=id<MTLCommandQueue>;
struct Meta { int Dm,Vm,B,N,C,S,T,R; float coef; };
struct Best { float a;int i;float b;int pad; };
struct Stats {
 double active=0,wall=0,gpu=0;
 int launches=0,rows=0,visited=0,guard=0,retry=0;
 vector<int> path;
};
struct Metal {
 GPU dev=MTLCreateSystemDefaultDevice();
 Queue queue=[dev newCommandQueue];
 id<MTLLibrary> lib;
 map<string,Pipe> pipes;
 map<tuple<int,int,int>,MPSMatrixMultiplication*> mm;
 Metal(){
    assert(dev&&MPSSupportsMTLDevice(dev));cerr<<dev.name.UTF8String<<'\n';
    NSError *err=nil;
    NSString *text=[NSString stringWithContentsOfFile:@"head.metal" encoding:NSUTF8StringEncoding error:&err];
    assert(text);
    auto opt=[MTLCompileOptions new];opt.mathMode=MTLMathModeSafe;
    lib=[dev newLibraryWithSource:text options:opt error:&err];
    if(!lib){cerr<<err.localizedDescription.UTF8String<<'\n';abort();}
 }
 Pipe pipeline(const char* name){
    auto& p=pipes[name];
    if(!p){
       NSError *err=nil;
       auto fn=[lib newFunctionWithName:[NSString stringWithUTF8String:name]];assert(fn);
       p=[dev newComputePipelineStateWithFunction:fn error:&err];assert(p&&p.threadExecutionWidth==32);
    }
    return p;
 }
 Buf buf(size_t size){auto b=[dev newBufferWithLength:size options:MTLResourceStorageModeShared];assert(b);return b;}
 template<class T>Buf copy(const T* src,size_t count){
    auto a=buf(count*sizeof(T));memcpy(a.contents,src,count*sizeof(T));return a;
 }
 template<class T>Buf copy(const vector<T>& v){return copy(v.data(),v.size());}
 Cmd command(){return [queue commandBuffer];}
 void wait(Cmd cm,Stats& s){
    [cm commit];[cm waitUntilCompleted];if(cm.error){cerr<<cm.error.localizedDescription.UTF8String<<'\n';abort();}
    s.gpu+=1e6*(cm.GPUEndTime-cm.GPUStartTime);s.launches++;
 }
 template<class P>
 void dispatch(Cmd cm,const char* name,int groups,initializer_list<Buf> args,const P& params,int threads=128){
    auto enc=[cm computeCommandEncoder];[enc setComputePipelineState:pipeline(name)];int i=0;
    for(auto b:args){[enc setBuffer:b offset:0 atIndex:i];i++;}
    [enc setBytes:&params length:sizeof(P) atIndex:i];
    [enc dispatchThreadgroups:MTLSizeMake(groups,1,1) threadsPerThreadgroup:MTLSizeMake(threads,1,1)];[enc endEncoding];
 }
 MPSMatrix* matrix(Buf b,int r,int c){
    auto desc=[MPSMatrixDescriptor matrixDescriptorWithRows:r columns:c rowBytes:4*c dataType:MPSDataTypeFloat32];
    return [[MPSMatrix alloc] initWithBuffer:b descriptor:desc];
 }
 void gemm(Cmd cm,Buf x,Buf w,Buf y,int n,int d,int v){
    auto& mul=mm[make_tuple(n,d,v)];
    if(!mul)mul=[[MPSMatrixMultiplication alloc] initWithDevice:dev transposeLeft:NO transposeRight:YES resultRows:n resultColumns:v interiorColumns:d alpha:1 beta:0];
    [mul encodeToCommandBuffer:cm leftMatrix:matrix(x,n,d) rightMatrix:matrix(w,v,d) resultMatrix:matrix(y,n,v)];
 }
};
struct Project {
 Metal& g;
 Buf W,logit,out,tiles,compact,sel,overflow,bound,edge;
 double maxw;
 Project(Metal& device,Bench& e,int maxRows):g(device),maxw(e.maxw){
    W=g.copy(e.w);logit=g.buf(maxRows*V*4);out=g.buf(maxRows*sizeof(Best));
    tiles=g.buf(maxRows*((V+2047)/2048)*sizeof(Best));compact=g.buf(maxRows*D*4);
    sel=g.buf(maxRows*4);overflow=g.buf(maxRows*4);bound=g.buf(maxRows*4);edge=g.buf(maxRows*128*4);
 }
 void dense(Cmd cm,Buf x,Meta m,bool guard){
    g.gemm(cm,x,W,logit,m.R,D,V);
    g.dispatch(cm,guard?"partialGuard":"partialDense",m.T*m.R,{logit,tiles},m);
    g.dispatch(cm,guard?"finalGuard":"finalDense",m.R,{tiles,out},m);
 }
};
struct Case {
 const Forest& f;
 int v,B,N,C,S,R,off;
 Project& p;Metal& g;
 Buf ids,parents,H;
 Meta meta;
 Case(Bench& e,Project& p,const Forest& f,int s,int batch):
   f(f),v(s),B(batch),N(f.n),C(f.n-1+f.len[s]),S(*max_element(f.depth.begin(),f.depth.end())+1),R(B*N),off(N*s),p(p),g(p.g){
   double mu=(D+6)*ldexp(1.,-24);meta={D,V,B,N,C,S,(V+2047)/2048,R,float(2.02*mu/(1-mu)*p.maxw)};
   assert(C<=128&&N<=63&&meta.T<=128);
   vector<int> cand,par;
   for(int t=s;t<s+B;t++){
      assert(f.len[t]==f.len[s]);
      for(int j=0;j<N;j++){
         int z=t*N+j;
         if(j)cand.push_back(f.id[z]);
         par.push_back(j?f.p[z]-t*N:-1);
      }
      auto& c=e.context[f.series[t]];cand.insert(cand.end(),c.begin(),c.begin()+f.len[t]);
   }
   ids=g.copy(cand);parents=g.copy(par);H=g.copy(f.h.data()+off*D,R*D);
 }
 void route(Cmd cm,Meta m){
    g.dispatch(cm,"probe",(R*C+3)/4,{H,p.W,ids,p.edge,p.bound},m);
    g.dispatch(cm,"route",(B+31)/32,{p.edge,p.bound,parents,p.sel,p.overflow},m,32);
    g.dispatch(cm,"gather",(m.R*(D/4)+127)/128,{H,p.sel,p.compact},m);
 }
 int child(int z,int token)const{
    for(int k:f.children[off+z])if(f.id[k]==token)return k-off;
    return -1;
 }
 bool consume(Stats& r,int mode){
    auto y=(Best*)p.out.contents;auto live=(int*)p.overflow.contents;
    auto sel=(int*)p.sel.contents;auto eps=(float*)p.bound.contents;
    vector<int> where(R,-1);
    if(mode){
      for(int t=0;t<B;t++){
          r.active+=live[t];if(live[t]>S)return false;
          for(int k=0;k<live[t];k++){int j=t*S+k;where.at(sel[j])=j;}
      }
    }else r.active=R;
    r.path.clear();r.visited=0;
    for(int t=0;t<B;t++){
       for(int z=t*N;z>=0;){
          int j=mode?where[z]:z;assert(j>=0);
          if(mode==1&&y[j].a-y[j].b<=2*eps[z]){r.guard++;return false;}
          int token=y[j].i;assert(token>=0&&token<V);
          r.visited++;r.path.push_back(token);
          z=child(z,token);
       }
       r.path.push_back(-1);
    }
    return true;
 }
 Stats run(int mode){
   Stats r;
   auto start=Clock::now();auto cm=g.command();Meta m=meta;
   if(mode){m.R=B*S;route(cm,m);}
   p.dense(cm,mode?p.compact:H,m,mode==1);
   g.wait(cm,r);r.rows=m.R;
   if(!consume(r,mode)){
      r.retry++;r.rows+=R;
      double active=r.active;
      cm=g.command();p.dense(cm,H,meta,false);g.wait(cm,r);assert(consume(r,0));r.active=active;
   }
   r.wall=elapsed(start);return r;
 }
 Stats chain(){
   auto start=Clock::now();
   Stats r;vector<int> pred(R,-1);vector<int> roots;
   for(int t=0;t<B;t++)roots.push_back(t*N);
   while(!roots.empty()){
     int* sel=(int*)p.sel.contents;int used=0;
     for(int z:roots)while(z>=0){
       sel[used++]=z;
       if(f.children[z+off].empty())break;
       z=f.children[z+off][0]-off;
     }
     Cmd cm=g.command();Meta m=meta;m.R=used;
     g.dispatch(cm,"gather",(used*(D/4)+127)/128,{H,p.sel,p.compact},m);
     p.dense(cm,p.compact,m,false);g.wait(cm,r);r.rows+=used;
     auto y=(Best*)p.out.contents;for(int i=0;i<used;i++)pred[sel[i]]=y[i].i;
     vector<int> next;
     for(int z:roots){
        while(z>=0&&pred[z]>=0)z=child(z,pred[z]);
        if(z>=0)next.push_back(z);
     }
     roots=std::move(next);
   }
   for(int t=0;t<B;t++){
      for(int z=t*N;z>=0;z=child(z,pred[z])){assert(pred[z]>=0);r.path.push_back(pred[z]);r.visited++;}
      r.path.push_back(-1);
   }
   r.active=r.rows;r.wall=elapsed(start);return r;
 }
};
