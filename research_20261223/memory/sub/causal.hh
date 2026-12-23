#pragma once
#include <vector>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <cassert>
namespace watch {
struct Causal {
    using id=std::uint32_t;
    // One edge per prior overlapping byte producer other than an exact-start covering store.
    struct Edge {id i,j,h,changed;};
    std::vector<Edge> all;
    std::vector<id> ends;
    int level=0;
    unsigned blocked=0,dynamic=0;
    Causal(){
       const char* mode=getenv("WATCH_CAUSAL");
       level=mode?std::atoi(mode):0;
       if(!level)return;
       assert(level>=1&&level<=4);
       auto* path=getenv("WATCH_EDGES");assert(path);
       auto* f=std::fopen(path,"rb");assert(f);
       ends.resize(1000001);
       for(Edge edge;std::fread(&edge,sizeof edge,1,f)==1;){
          assert(edge.i>edge.j&&edge.j>edge.h);
          assert(all.empty()||edge.i>=all.back().i);
          if(level==1&&!edge.changed)continue;
          if(level<=2&&!edge.h)continue;
          ends.at(edge.i+1)++;all.push_back(edge);
       }
       assert(std::feof(f)&&!std::ferror(f));assert(!std::fclose(f));
       for(std::size_t i=1;i<ends.size();i++)ends[i]+=ends[i-1];
    }
    template<class Stamp> bool ready(std::vector<Stamp>& time,id i,id warm){
        if(!level||!warm||i<warm||i>=1000000)return true;
        for(auto k=ends[i];k<ends[i+1];k++){
            auto [dst,store,ancestor,changed]=all[k];assert(dst==i);
            if(level<=2){
               if(ancestor<warm)continue;
               const auto& s=time.at(ancestor);
               if(s.deliver||s.done)continue;
            }else{
               if(store<warm)continue;
               const auto& s=time.at(store);
               if(level==3?s.exec:s.done)continue;
            }
            blocked++;
            if(!time.at(i).waited){dynamic++;time.at(i).waited=true;}
            return false;
        }
        return true;
    }
};
}
