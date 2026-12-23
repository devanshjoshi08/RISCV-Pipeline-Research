#pragma once
#include <array>
#include <algorithm>
#include <queue>
#include <tuple>
#include <iostream>
#include <vector>
using namespace std;
struct Sample{
    int when,free_until,retire;
    U value;
    bool tap;
};
struct Sparse {
    using Ret=pair<int,int>;
    priority_queue<Ret, vector<Ret>, greater<Ret>> released;
    vector<Sample> log;
    struct Line{U val=0;int used=0;};
    void collect(int p,int when,int lim,int retire,U v,bool tap){
        if(p&&when<lim)log.push_back({when,lim,retire,v,tap});
    }
    void observe(const char* name,int start,int end){
        stable_sort(log.begin(),log.end(),[](auto&a,auto&b){return a.when<b.when;});
        struct Opt{const char* tag;int cap,literals,shift;bool share;};
        const Opt opts[]={{"literal",0,256,0,false},{"direct32",32,0,0,false},{"lit32",32,224,0,false},
            {"litcam28",28,224,0,true},{"base3",28,32,3,true},{"base2",28,144,2,true},
            {"direct60",60,0,0,false},{"lit60",60,196,0,false},{"base8",28,0,8,true},
            {"direct96",96,0,0,false},{"lit96",96,160,0,false},{"base12",28,0,12,true}};
        for(int tap=0;tap<=1;++tap)for(int width:{1,2})for(auto o:opts){
            vector<Line> slots(o.cap);int next=o.cap;
            vector<int> freeids;
            for(int j=0;j<o.cap;++j)freeids.push_back(j);
            released={};
            U touched=0,blocked=0,benefit=0,slotsused=0,abs=0,shared=0,nofree=0;
            int t=-1,port=0;
            for(auto&e:log){
                if(tap&&!e.tap)continue;
                if(t!=e.when){
                    t=e.when;port=0;
                    while(!released.empty()&&released.top().first<=t){
                        auto k=released.top().second;released.pop();assert(slots[k].used>0);
                        if(--slots[k].used==0){freeids.push_back(k);next++;}
                    }
                }
                if(t>=end)break;
                if(port>=width){blocked+=t>=start;continue;}
                port++;touched+=t>=start;
                if(e.value<U(o.literals))abs+=t>=start;
                else{
                    int k=-1;
                    if(o.share){
                        for(int j=0;j<o.cap;++j)if(slots[j].used&&slots[j].val==(e.value>>o.shift)){k=j;break;}
                    }
                    if(k<0){
                        if(!next){nofree+=t>=start;continue;}
                        --next;
                        k=freeids.back();freeids.pop_back();
                        slots[k].val=e.value>>o.shift;
                    }else shared+=t>=start;
                    slots[k].used++;slotsused+=t>=start;
                    released.push({e.free_until,k});
                }
                int delta=min(end,e.free_until)-max(start,t+2);
                if(delta>0)benefit+=delta;
            }
            cout<<name<<','<<tap<<','<<width<<','<<o.tag<<','<<touched<<','<<blocked<<','<<slotsused<<','<<abs<<','<<shared<<','<<nofree<<','<<double(benefit)/(end-start)<<'\n';
        }
    }
};
