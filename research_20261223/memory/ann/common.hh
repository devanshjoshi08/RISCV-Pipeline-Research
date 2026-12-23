#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <queue>
#include <random>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
#include <hnswlib/hnswlib.h>
using namespace std;
using Id=unsigned;
using U=uint64_t;
#ifdef FASHION
#include <zlib.h>
using Score=int;
using Coord=unsigned char;
using Metric=hnswlib::L2SpaceI;
constexpr int dim=784;
#else
using Score=float;
using Coord=float;
using Metric=hnswlib::L2Space;
constexpr int dim=128;
#endif
using Item=pair<Score,Id>;
using Graph=hnswlib::HierarchicalNSW<Score>;
using Heap=priority_queue<Item,vector<Item>,Graph::CompareByFirst>;
constexpr int keep=10;
using Row=array<Coord,dim>;
static int param(const char* key,int d){return getenv(key)?atoi(getenv(key)):d;}
static void ensure(bool ok,const char* why){if(!ok)throw runtime_error(why);}
static vector<Row> source(const string&name,int n){
 vector<Row> a(n);
#ifdef FASHION
 const string file=".build/ann/"+string(name=="base"?"train":"t10k")+".gz";
 auto f=gzopen(file.c_str(),"rb");ensure(f,"missing Fashion file");
 array<unsigned char,16> bytes{};
 ensure(gzread(f,bytes.data(),16)==16,"truncated IDX");
 auto read=[&](int off){unsigned x=0;for(int j=0;j<4;j++)x=x*256+bytes[off+j];return x;};
 ensure(read(0)==2051&&read(4)>=unsigned(n)&&read(8)==28&&read(12)==28,"IDX metadata");
 ensure(gzread(f,a.data(),n*dim)==n*dim,"IDX short");ensure(gzclose(f)==Z_OK,"IDX gzclose");
#else
 ifstream f(".build/ann/"+name+".fvecs",ios::binary);ensure(bool(f),"missing input");
 for(auto &x:a){
   int d=-1;
   ensure(bool(f.read((char*)&d,sizeof(d)))&&d==dim,"input shape");
   ensure(bool(f.read((char*)x.data(),sizeof(x))),"input incomplete");
   for(auto v:x)ensure(0<=v&&v<256&&floor(v)==v,"unexpected SIFT coordinate");
 }
#endif
 return a;
}
struct Index{
 vector<Row> data,queries;
 Metric metric{dim};
 int cap,degree,build;
 Graph g;
 Index(int n,int q,int m,int ef):
  data(source("base",n)),queries(source("query",q)),cap(n),degree(m),build(ef),
  g(&metric,n,m,ef,param("HSEED",317)){
    ensure(n>0&&q>0&&m>0&&m<=64&&ef>=m,"parameters");
    for(int i=0;i<n;i++)g.addPoint(data[i].data(),i);
    ensure(g.offsetData_==size_t(8*m+4)&&g.offsetLevel0_==0&&g.size_data_per_element_==size_t(8*m+4+sizeof(Row)+sizeof(size_t)),"layout");
 }
 Score dist(Id i,const Row&q)const{
   ensure(i<data.size(),"bad neighbor");
   return g.fstdistfunc_(q.data(),data[i].data(),g.dist_func_param_);
 }
 template<class Fn> Id seed(const Row& query,Fn&& observe)const{
   Id entry=g.enterpoint_node_;Score best=dist(entry,query);observe(entry);
   for(int level=g.maxlevel_;level>0;level--){
     bool again=true;
     while(again){
       again=false;auto p=g.get_linklist(entry,level);auto count=g.getListCount(p);
       for(int j=0;j<count;j++){
          Id neighbor=p[j+1];observe(neighbor);
          Score score=dist(neighbor,query);
          if(score<best){best=score;entry=neighbor;again=true;}
       }
     }
   }
   return entry;
 }
 void check(const Row&q,Heap finalists,size_t e){
    g.setEf(e);auto ref=g.searchKnn(q.data(),keep);
    while(finalists.size()>keep)finalists.pop();
    vector<Item> a,b;
    while(!finalists.empty()){a.push_back(finalists.top());finalists.pop();}
    while(!ref.empty()){b.emplace_back(ref.top().first,Id(ref.top().second));ref.pop();}
    sort(a.begin(),a.end());sort(b.begin(),b.end());
    ensure(a==b,"level-zero replay differs from library");
 }
};
