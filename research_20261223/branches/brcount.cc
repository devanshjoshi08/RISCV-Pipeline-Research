#include "branch_io.h"
int main(int argc,char**argv){
 assert(argc==4);
 BranchInput in(argv[1],atoi(argv[2]),atoi(argv[3]));
 printf("%d,%zu,%d,%d,%d\n",in.count,in.ctrl.size(),in.ncond,in.reps,in.self);
}
