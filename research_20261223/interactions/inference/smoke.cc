#include "trace.hh"
int main(){
    std::cout<<"mr,nr,order,m,n,k,offset,insns,callbacks,events,a,w,c,stack,params\n";
    for(auto [mr,nr]:std::array<std::pair<int,int>,5>{{{1,8},{4,8},{6,8},{1,16},{4,16}}})
    for(int order:{0,1})for(int delta:{0,4,48}){
        Shape s{mr*3,nr*4,32,mr,nr,nr*2,order,delta};Replay r;r.run(s);
        std::cout<<mr<<","<<nr<<","<<order<<","<<s.m<<","<<s.n<<","<<s.k<<","<<delta<<","<<r.instructions<<","<<r.callbacks<<","<<r.events.size();
        for(auto v:r.bytes)std::cout<<","<<v;
        std::cout<<"\n";
    }
}
