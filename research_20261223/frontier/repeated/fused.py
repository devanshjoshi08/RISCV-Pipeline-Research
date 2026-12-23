from pathlib import Path
import subprocess
s=Path('narrow.mm').read_text()
s=s[:s.index('  void run(Shape')]+'''
  void run(Shape m,int reps){
    auto [r,n,k]=m;
    Buf w=buffer(r*k),x=buffer(2*n*k),q=buffer(n*k/2),y=buffer(r*n*8);
    auto a=(int8_t*)w.contents,b=(int8_t*)x.contents;auto c=(uint8_t*)q.contents;auto dst=(int32_t*)y.contents;
    mt19937 rng(723);
    for(int j=0;j<r*k;j++)a[j]=rng()%255-127;
    for(int j=0;j<n*k;j++){b[j]=rng()%255-127;b[j+n*k]=rng()%16-8;}
    for(int j=0;j<n*k;j+=2)c[j/2]=(b[n*k+j]&15)|((b[n*k+j+1]&15)<<4);
    vector<int32_t> ref;
    for(int rep=-2;rep<reps;rep++)for(int s=0;s<4;s++)@autoreleasepool{
       int a0=(s+rep+2)%4,t=a0>=2?64:32;bool split=a0%2;
       auto start=Clock::now();
       auto cm=[queue commandBuffer];
       for(int seq=0;seq<4;seq++)for(int sub=0;sub<(split?2:1);sub++){
          int chunks=split?n:2*n;Shape size{r,chunks,k};
          auto pipe=pipes.at(string(sub?"half":"both")+to_string(t));
          auto e=[cm computeCommandEncoder];
          [e setComputePipelineState:pipe];[e setBuffer:w offset:0 atIndex:0];[e setBuffer:sub?q:x offset:0 atIndex:1];
          [e setBuffer:y offset:sub*r*n*4 atIndex:2];[e setBytes:&size length:sizeof(size) atIndex:3];
          [e dispatchThreadgroups:MTLSizeMake(r/t*(chunks/t),1,1) threadsPerThreadgroup:MTLSizeMake(t*2,1,1)];
          [e endEncoding];
       }
       [cm commit];[cm waitUntilCompleted];
       double wall=chrono::duration<double,micro>(Clock::now()-start).count()/4;assert(!cm.error);
       if(rep<0){
          if(ref.empty())ref.assign(dst,dst+r*n*2);
          for(int i=0;i<r;i++)for(int j=0;j<2*n;j++){
             int v=split?dst[(j/n)*r*n+i*n+j%n]:dst[i*n*2+j];assert(v==ref[i*n*2+j]);
          }
       }else cout<<r<<','<<n<<','<<k<<','<<rep<<','<<t<<','<<(split?4:8)<<','<<wall<<','<<.25e6*(cm.GPUEndTime-cm.GPUStartTime)<<endl;
    }
  }
''' + s[s.index('};\nint main('):]
Path('work/fused.mm').write_text(s)
subprocess.run(['c++','-std=c++20','-O3','-fobjc-arc','-framework','Foundation','-framework','Metal','work/fused.mm','-o','work/fused'],check=True)
with open('fused.csv','w')as f:subprocess.run(['work/fused','8'],check=True,stdout=f)
