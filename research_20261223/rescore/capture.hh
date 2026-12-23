#pragma once
// Read-only observation of the first stale suffix row immediately following
// a confirmed correction. Nothing in the evaluator reads the recorded file.
namespace capture {
constexpr int O=H*V;
struct Pair {
    int lane,policy,t,h;
    Tokens x,y;
    array<float,O> prev,old,actual;
};
static_assert(sizeof(Pair)==4*(4+2*H+3*O));
struct Record{
    ofstream f;
    vector<Pair> pending;
    vector<int> want;
    Record(int batch):f(getenv("SWEEP_RECORD")?getenv("SWEEP_RECORD"):"",ios::binary),pending(batch),want(batch){
        assert(f&&getenv("SWEEP_RECORD"));
    }
    void ingest(int j,int at,int n,int b,const float*data,const Lane&s,const vector<pc::Row>&rows){
        auto&r=pending[j];
        if(want[j]){
            assert(r.t==at);
            copy_n(data,O,r.actual.begin());
            assert(f.write((const char*)&r,sizeof(Pair)));
            want[j]=0;
        }
        int k=s.at-at;
        if(k==n)return;
        assert(k>=1&&k<n);
        r.lane=s.id;r.policy=s.job;r.t=s.at;r.h=H;
        r.x=rows[k-1].x;r.y=s.actual.back();assert(r.x!=r.y);
        copy_n(data+O*b*(k-1),O,r.prev.begin());
        copy_n(data+O*b*k,O,r.old.begin());
        want[j]=1;
    }
    ~Record(){for(int a:want)assert(!a);}
};
}
