#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Path=array<uint8_t,8>;
struct Sample {
 string task;
 int id,start,n;
 vector<Path> rows;
};
struct Data {
 int L,E;
 vector<Sample> cases;
 Data(string name){
   E=name=="sage"?256:64;L=name=="sage"?40:16;
   ifstream f(name+".txt"),g("work/"+name+".ids",ios::binary);
   Sample p;
   while(f>>p.task>>p.id>>p.start>>p.n) {
      p.rows.resize(p.n*L);assert(g.read((char*)p.rows.data(),p.rows.size()*sizeof(Path)));
      cases.push_back(std::move(p));
   }
   assert(g.peek()==EOF);
   assert(cases.size()==(E==256?74:1304));
 }
};
