#pragma once
#include <cstdint>
using V=std::uint64_t;
struct Entry {V tag; V payload;};
constexpr unsigned K=1024;
constexpr int W=8*K,N=80*K;
struct Table {Entry row[K];};
using Direct=void(const Table&,V,V*,V*);
using List=void(const Table&,V,V* const*,V*);
using Ret=V(const Table&,V);
using Call=V(const Table&,V,V,V,V,Direct*,List*,Ret*);
extern "C" Direct omit,write,route;
extern "C" List skip,fill,indirect;
extern "C" Ret value;
extern "C" Call pair0,pair1,list0,list1,returned;
