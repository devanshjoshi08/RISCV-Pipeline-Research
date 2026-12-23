#define main direct_entry
#include "direct.cc"
#undef main
int main(){
  Fold f(4,4,128,53761,32,26);
  cout<<"lane,tail,src0,src1,src2,src3\n";
  for(int lane=0;lane<32;lane++)for(int tail=0;tail<6;tail++) {
    auto& r=f.solver.mat[tail*512+lane];
    cout<<lane<<','<<tail;
    int n=0;
    for(int p=0;p<512;p++)if(r.has(p)){
      assert(p>=32);
      cout<<','<<p;
      n++;
      for(int g=0;g<16;g++)assert(f.solver.mat[tail*512+g*32+lane].has((p-32+g*30)%480+32));
    }
    assert(n==4);
    cout<<"\n";
  }
}
