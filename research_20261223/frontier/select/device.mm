#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalPerformanceShaders/MetalPerformanceShaders.h>
int main(){
 @autoreleasepool {
    id<MTLDevice> gpu=MTLCreateSystemDefaultDevice();
    if(!gpu){fprintf(stderr,"No Metal device\n");return 1;}
    fprintf(stderr,"%s max threads=%lu MPS=%d\n",[[gpu name] UTF8String],(unsigned long)gpu.maxThreadsPerThreadgroup.width,(int)MPSSupportsMTLDevice(gpu));
    NSString* src=@"#include <metal_stdlib>\nusing namespace metal; kernel void inc(device float* x [[buffer(0)]],uint i[[thread_position_in_grid]]){x[i]+=1.f;}";
    NSError* err=nil;id<MTLLibrary> lib=[gpu newLibraryWithSource:src options:nil error:&err];
    if(!lib){fprintf(stderr,"no compiler %s\n",err.localizedDescription.UTF8String);return 2;}
    id<MTLComputePipelineState> pipe=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"inc"] error:&err];
    if(!pipe)return 3;
    id<MTLCommandQueue> queue=[gpu newCommandQueue];
    id<MTLBuffer> data=[gpu newBufferWithLength:4096 options:MTLResourceStorageModeShared];
    float* x=(float*)data.contents;for(int i=0;i<1024;i++)x[i]=i;
    auto cm=[queue commandBuffer];auto encoder=[cm computeCommandEncoder];
    [encoder setComputePipelineState:pipe];[encoder setBuffer:data offset:0 atIndex:0];
    [encoder dispatchThreads:MTLSizeMake(1024,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];
    [encoder endEncoding];[cm commit];[cm waitUntilCompleted];
    for(int i=0;i<1024;i++)if(x[i]!=i+1)return 4;
    fprintf(stderr,"success, GPU us=%f\n",1e6*(cm.GPUEndTime-cm.GPUStartTime));
 }
}
