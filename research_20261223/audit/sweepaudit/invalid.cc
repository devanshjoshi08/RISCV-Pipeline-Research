#include "../../sweeps/policy.hh"
#include <cfenv>
#pragma STDC FENV_ACCESS ON
using namespace sweep;
int main(){
 vector<pc::Row> rows(2);
 Slot old{};Dist target{};
 for(int h=0;h<H;h++){old.q[h*V]=1;old.x[h]=0;target[h*V+1]=1;}
 RNG g(21857);
 for(auto &row:rows)prep(row,old,target);
 Tokens result[2]{};
 feclearexcept(FE_ALL_EXCEPT);
 int j=backward(rows.data(),result,2,g);
 int inv=fetestexcept(FE_INVALID),zero=fetestexcept(FE_DIVBYZERO);
 assert(j==0);
 for(int h=0;h<H;h++)assert(result[0][h]==1&&result[1][h]==1);
 cout<<"correction="<<j<<" flag_invalid="<<bool(inv)<<" flag_divzero="<<bool(zero)<<endl;
}
