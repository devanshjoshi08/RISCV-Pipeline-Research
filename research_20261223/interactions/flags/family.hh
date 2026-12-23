#pragma once
#include <algorithm>
#include <bit>
#include <cstdint>
#include <vector>
namespace fam{
using u=uint64_t;
struct Case {
    u a=0,b=0;int old=-1,observed=-1,count=0;
    bool taken=false;
};
inline bool test(int c,int f){
    bool n=f&8,z=f&4,carry=f&2,v=f&1;
    bool match=false;
    switch(c>>1){
        case 0:match=z;break;case 1:match=carry;break;
        case 2:match=n;break;case 3:match=v;break;
        case 4:match=carry&&!z;break;case 5:match=n==v;break;
        case 6:match=!z&&n==v;break;
        default:return true;
    }
    return match^(c&1);
}
struct Rule {
    int guard=0,literal=-1,immediate=-1;
    bool wide=false,add=false,swap=false;
    int calc(const Case&x)const{
        u a=swap?x.b:x.a,b=immediate>=0?(u)immediate:(swap?x.a:x.b);
        u mask=wide?~u(0):u(UINT32_MAX),hi=(mask>>1)+1;
        a&=mask;b&=mask;
        u r=(add?a+b:a-b)&mask;
        bool c=add?r<a:a>=b,overflow=((a^r)&(add?~(a^b):(a^b))&hi)!=0;
        return (r&hi?8:0)+(r?0:4)+(c?2:0)+overflow;
    }
    int predict(const Case&x)const{return test(guard,x.old)?calc(x):literal;}
};
struct Class {
    std::vector<Rule> candidates;
    unsigned branches=(1u<<15)-1;
    int samples=0,nt=0;
    void train(const Case&x){
        if(!samples){
            for(int g=0;g<15;g++)for(int i=x.count==1?0:-1;i<(x.count==1?32:0);i++)
                for(bool w:{false,true})for(bool add:{false,true})for(bool sw:{false,true}){
                    if(sw&&(i>=0||add))continue;
                    candidates.push_back({g,-1,i,w,add,sw});
                }
        }
        ++samples;nt+=x.taken;
        for(unsigned j=0;j<15;j++)if(test(j,x.observed)!=x.taken)branches&=~(1u<<j);
        candidates.erase(std::remove_if(candidates.begin(),candidates.end(),[&](Rule&r){
            if(!test(r.guard,x.old)&&r.literal<0)r.literal=x.observed;
            return r.predict(x)!=x.observed;
        }),candidates.end());
    }
    bool eligible()const{return branches&&samples>=32&&nt>=2&&samples-nt>=2&&!candidates.empty();}
    struct Result{
        bool literal=true,data=true,valid=true,any=false;
        bool firstLiteral=false,firstData=false,firstValid=false;
        bool branchOK=true;
    };
    Result query(const Case&x)const{
        Result y;
        for(unsigned j=0;j<15;j++)if((branches>>j)&1)y.branchOK&=test(j,x.observed)==x.taken;
        for(auto&r:candidates){
            int z=r.calc(x);bool known=r.literal>=0,bypass=known&&!test(r.guard,x.old);
            bool match=r.predict(x)==x.observed;
            y.literal&=bypass;y.valid&=match;y.any|=match;
            y.data&=known;
            for(unsigned j=0;j<15;j++)if(((branches>>j)&1)&&known)y.data&=test(j,z)==test(j,r.literal);
        }
        auto&r=candidates[0];auto j=std::countr_zero(branches);
        y.firstLiteral=r.literal>=0&&!test(r.guard,x.old);
        y.firstData=r.literal>=0&&test(j,r.literal)==test(j,r.calc(x));
        y.firstValid=r.predict(x)==x.observed&&test(j,x.observed)==x.taken;
        return y;
    }
};
}
