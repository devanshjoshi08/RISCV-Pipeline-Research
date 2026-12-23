#include "model.hh"
namespace sweep{
inline vector<Prefix> read(int n,string key){
    ifstream f("history-"+string(key=="k50"?"50":"0")+".bin",ios::binary);
    int h[4];assert(f.read((char*)h,16)&&h[0]>=n&&h[1]>=warm&&h[2]==H&&h[3]==V);
    vector<Prefix> out(n);
    vector<Tokens> x(h[0]);
    vector<uint64_t> sig(h[0]);
    for(int i=0;i<warm;i++){
        assert(f.read((char*)x.data(),x.size()*sizeof(Tokens))&&f.read((char*)sig.data(),sig.size()*8));
        for(int j=0;j<n;j++){
            out[j].sample.push_back(x[j]);out[j].hash.push_back(sig[j]);
        }
    }
    return out;
}
}
#include "../sweeps/run.cc"
