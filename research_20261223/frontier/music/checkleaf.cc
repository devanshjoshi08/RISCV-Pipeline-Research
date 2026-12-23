#include "leaf.hh"
#include <array>
#include <iostream>
#include <numeric>
#include <random>
int main(){
    using namespace geo;
    Table table;
    std::mt19937_64 gen(55173727);
    auto coin=[&](){return ((gen()>>12)+.5)*0x1p-52;};
    int score[M][M]{};
    for(int rep=0;rep<250;rep++){
        int n=1+(rep%7);
        int a[M],b[M];
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)score[i][j]=int(gen()%7);
        int best=-1000,total=0;
        for(int i=0;i<n;i++){b[i]=i;a[i]=Table::match(score,n,i);total+=score[i][a[i]];}
        std::sort(a,a+n);
        for(int i=0;i<n;i++)assert(a[i]==i);
        do{int d=0;for(int i=0;i<n;i++)d+=score[i][b[i]];best=std::max(best,d);}while(std::next_permutation(b,b+n));
        assert(total==best);
    }
    std::cout<<"method,n,first,second,third,max_sigma\n";
    // Many repeated rows and columns. Source 3:4:9, target 2:5:9.
    std::array<int,V>d{};
    d[1]=-3;d[31]=-4;d[91]=-9;d[19]=2;d[55]=5;d[1240]=9;
    auto gap=[&](int j){return d[j];};
    constexpr int trials=16384;
    for(Code code:{Independent,Hierarchy,Assignment,Greedy}){
        std::array<int,V>co{};
        for(int i=0;i<trials;i++){
            int z=gen()&15;int x=z<3?1:z<7?31:91;
            int y=table.draw(2,x,gap,coin,code,16);
            assert(d[y]>0);co[y]++;
        }
        double worst=0;
        for(int j:{19,55,1240}){
            double p=d[j]/16.;
            worst=std::max(worst,std::abs(co[j]-trials*p)/sqrt(trials*p*(1-p)));
        }
        std::cout<<code<<','<<trials<<','<<co[19]<<','<<co[55]<<','<<co[1240]<<','<<worst<<'\n';
        assert(worst<5);
    }
}
