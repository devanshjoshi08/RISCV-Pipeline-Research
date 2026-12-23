// Reuse the branches lane TAGE-SC-L control as a sensitivity analysis only.
#include "refbp.h"
#include "branch_io.h"
int main(int argc,char**argv){
    assert(argc==4);
    int n=stoi(argv[2]);
    BranchInput instructions(argv[1],512,n);
    assert(instructions.count==n);
    Reference bp(64);
    vector<unsigned char> labels(n,0);
    for(const auto&e:instructions.ctrl){
        auto g=bp.at(e.unfold(),e.n);
        if(e.type==COND)labels[e.n]=1+2*int(e.taken)+int(g.pred!=e.taken);
    }
    ofstream dst(argv[3],ios::binary);
    dst.write(reinterpret_cast<const char*>(labels.data()),labels.size());
    assert(dst);
}
