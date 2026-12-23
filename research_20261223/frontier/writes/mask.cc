#include "dyad.hh"
#include <iostream>
#include <map>
#include <vector>
using namespace dyad;
using namespace std;
int main(){
    cout<<"width,dyadic,spatial_masks,ordered_pairs,single_alias,all_disjoint,recoverable,visibility_checks\n";
    for(int width:{8,16,32,64}){
        vector<u64>d,all;
        map<u64,int>unique;
        for(int i=0;i<width;++i)for(int n=1;n<=width-i;++n){
            u64 a=span(i,n);all.push_back(a);if(natural(i,n))d.push_back(a);
        }
        long distinct=0,ordered=0,checks=0,alias=0,disjoint=0,works=0;
        for(u64 x:all)for(u64 y:all)if(!(x&y)){disjoint++;works+=accepts(x,y);}
        for(u64 x:d)for(u64 y:d){
            if(x&y)continue;
            u64 m=x|y;
            auto[a,b]=order(m,x>y);
            assert(a==x&&b==y);
            ++ordered;
            unique[m]++;
            for(u64 q:all){
                // Loads between the stores see only x. Younger loads see both.
                // Removing either piece leaves precisely the other mask.
                assert((m&q)==((x&q)|(y&q)));
                assert((a&q)==(x&q)&&(b&q)==(y&q));
                assert((m^a)==y&&(m^b)==x);
                ++checks;
            }
        }
        for(auto [m,n]:unique){assert(n==2);++distinct;alias+=find(d.begin(),d.end(),m)!=d.end();}
        assert(alias==width-1);
        cout<<width<<','<<d.size()<<','<<distinct<<','<<ordered<<','<<alias<<','<<disjoint<<','<<works<<','<<checks<<'\n';
    }
}
