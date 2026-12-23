#pragma once
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using F=vector<float>;
constexpr int D=576, K=192, A=64, V=49152, M=1536;
struct Model {
 int f;size_t size;char* bytes;map<string,pair<size_t,size_t>> directory;
 Model(){
    f=open("cache/model.safetensors",O_RDONLY);assert(f>=0);
    struct stat st{};assert(fstat(f,&st)==0);size=st.st_size;
    bytes=(char*)mmap(nullptr,size,PROT_READ,MAP_PRIVATE,f,0);assert(bytes!=(char*)MAP_FAILED);
    ifstream stream("cache/weights.tsv");assert(stream);
    string k;long a,n;while(stream>>k>>a>>n)directory[k]={a,n};
 }
 ~Model(){munmap(bytes,size);close(f);}
 F read(const string& key,int n){
    auto [a,count]=directory.at(key+".weight");assert(n==count&&a+2*n<=size);
    F x(n);const auto* src=(uint16_t*)(bytes+a);
    for(int i=0;i<n;i++)x[i]=bit_cast<float>(uint32_t(src[i])<<16);
    return x;
 }
};
static F mul(const F& x,const F& w,int n,int d,int out){
    F y(n*out);assert(x.size()==n*d&&w.size()==out*d);
    cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,n,out,d,1,x.data(),d,w.data(),d,0,y.data(),out);
    return y;
}
struct Input {
 vector<int> ids,seq,pos; vector<string> names;int n;
 Input(){
    ifstream f("contexts.txt");string k;int t;
    while(f>>k>>t){
       for(int j=0;j<t;j++){
          int id;assert(f>>id);assert(id>=0&&id<V);
          ids.push_back(id);seq.push_back(names.size());pos.push_back(j);
       }
       names.push_back(k);
    }
    n=ids.size();assert(n>0);
 }
};
