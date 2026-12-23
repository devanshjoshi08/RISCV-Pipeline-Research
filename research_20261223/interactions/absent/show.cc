#include "../../frontier/trace.hh"
#include <vector>
#include <string>
#include <deque>
#include <sstream>
#include <iostream>
using namespace std;
int main(int argc,char**argv){
    assert(argc>=3);
    Source source(argv[1]);Rec r;U target=strtoull(argv[2],nullptr,0);
    int skip=argc>3?atoi(argv[3]):900000,hit=argc>4?atoi(argv[4]):1,before=argc>5?atoi(argv[5]):40,after=argc>6?atoi(argv[6]):20;
    U regs[Regs]={};deque<string> output;int count=0,stop=0;
    for(int i=0;source.read(r);i++){
        if(i>=skip){
            ostringstream s;s<<dec<<i<<" "<<hex<<r.pc<<" ";
            if(r.kind==3)s<<"B"<<int(r.taken);
            else if(r.kind==1||r.kind==2)s<<(r.kind==1?"L":"S")<<dec<<int(r.size)<<"@"<<hex<<r.ea;
            else s<<"T"<<int(r.kind);
            s<<" ";
            for(int j=0;j<r.nout;j++)s<<"r"<<dec<<int(r.out[j])<<"="<<hex<<r.v[j].lo<<" ";
            s<<"← ";
            for(int j=0;j<r.nin;j++)s<<"r"<<dec<<int(r.in[j])<<"="<<hex<<regs[r.in[j]]<<" ";
            if(stop){cout<<s.str()<<"\n";if(!--stop)break;}
            else if(r.pc==target&&++count==hit){for(auto&v:output)cout<<v<<"\n";cout<<s.str()<<"\n";stop=after;if(!stop)break;}
            else{output.push_back(s.str());if(int(output.size())>before)output.pop_front();}
        }
        for(int j=0;j<r.nout;j++)regs[r.out[j]]=r.v[j].lo;
    }
}
