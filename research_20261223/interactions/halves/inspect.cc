#include "../../frontier/trace.hh"
#include <iostream>
#include <iomanip>
#include <deque>
#include <sstream>
#include <algorithm>
using namespace std;
int main(int argc,char**argv){
    assert(argc==3);int k=atoi(argv[2]);Rec r;
    {Source input(argv[1]);for(int i=1;i<=k;i++)assert(input.read(r));}
    auto base=r.ea,limit=r.ea+r.size;
    U reg[66]={};int at[66]={};int i=0;
    Source input(argv[1]);deque<string> lines;
    int count=0;
    while(input.read(r)){
        i++;bool overlap=(r.kind==1||r.kind==2)&&r.ea<limit&&base<r.ea+r.size;
        if(overlap||abs(i-k)<=3){
            ostringstream ss;ss<<(i==k?"*":" ")<<setw(9)<<i<<" "<<hex<<r.pc<<":"<<int(r.kind);
            if(r.kind==1||r.kind==2)ss<<" ["<<r.ea<<" /"<<dec<<int(r.size)<<"]";
            for(int j=0;j<r.nin;j++){int x=r.in[j];ss<<" "<<dec<<x<<"@"<<at[x]<<"="<<hex<<reg[x];}
            if(r.nout)ss<<" =>";
            for(int j=0;j<r.nout;j++)ss<<" "<<dec<<int(r.out[j])<<"="<<hex<<r.v[j].lo;
            if(i<=k){lines.push_back(ss.str());if(lines.size()>12)lines.pop_front();}
            if(i==k)for(auto&x:lines)cout<<x<<"\n";
            if(i>k){cout<<ss.str()<<"\n";if(++count>9)break;}
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){reg[r.out[j]]=r.v[j].lo;at[r.out[j]]=i;}
    }
}
