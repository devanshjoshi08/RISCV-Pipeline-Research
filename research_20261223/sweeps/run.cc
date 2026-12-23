#include "lane.hh"
#ifdef SWEEP_RECORD
#include "../rescore/capture.hh"
#endif
int main(int argc,char**argv){
    assert(argc>=8);
    int count=atoi(argv[1]),width=atoi(argv[2]),horizon=atoi(argv[3]),top=atoi(argv[4]);
    uint64_t seed=strtoull(argv[5],nullptr,10);int replicas=argc-6,batch=count*replicas;
#ifdef SWEEP_CUSTOM_MODEL
    warm=getenv("SWEEP_WARM")?atoi(getenv("SWEEP_WARM")):16;
    assert(warm>=10&&warm<=88&&room+warm+horizon+width<=limit);
#endif
    int end=warm+horizon;
    assert(width>0&&width<=pc::M&&end+width<=limit&&top>=0&&top<=V);
    int off=getenv("SWEEP_OFFSET")?atoi(getenv("SWEEP_OFFSET")):0;
    assert(count>0&&off>=0&&(top==0||top==50));
    auto prefix=sweep::read(count+off,top?"k50":"run");
    vector<Lane> lanes;lanes.reserve(batch);Lane::trace=getenv("SWEEP_TRACE")!=nullptr;
    for(int p=0;p<replicas;p++){
        int id=atoi(argv[6+p]);assert(id>=0&&id<int(size(policies)));
        for(int b=off;b<count+off;b++)lanes.emplace_back(b,id,prefix[b],width,seed*1923377+b*5702819);
    }
    Model net;
#ifdef SWEEP_CUSTOM_MODEL
    vector<int> ids;
    for(auto&s:lanes)ids.push_back(s.id);
    auto reset=[&](){net.reset(ids);};
    constexpr int startToken=BOS;
#else
    auto reset=[&](){net.reset(batch);};
    constexpr int startToken=V;
#endif
    reset();
    vector<int> base(batch);
#ifdef SWEEP_RECORD
    capture::Record record(batch);
#endif
    Tokens pad{};pad.fill(startToken);
    vector<Tokens> in(batch*warm,pad);
    for(int t=1;t<warm;t++)for(int j=0;j<batch;j++)in[t*batch+j]=lanes[j].actual[t-1];
    auto x=net.execute(in,warm,base);
    for(int j=0;j<batch;j++){
        for(int t=0;t<warm;t++)assert(digest(x.data()+(t*batch+j)*H*V)==lanes[j].hashes[t]);
        probs(x.data()+((warm-1)*batch+j)*H*V,lanes[j].fill,top);
    }
    vector<pc::Row> work(width);vector<Dist> target(width);
    vector<uint64_t> sig(width);
    in.resize(width*batch);
    for(int tick=0;tick<horizon;tick++){
        bool active=false;
        for(int j=0;j<batch;j++){
            auto&s=lanes[j];base[j]=s.at;
            int n=min(width,end-s.at);active|=n>0;s.extend(s.at+n);
            in[j]=s.actual.back();
            for(int a=1;a<width;a++)in[a*batch+j]=a<n?s.slot(s.at+a-1).x:pad;
        }
        if(!active)break;
        auto next=net.execute(in,width,base);
        for(int j=0;j<batch;j++){
            auto&s=lanes[j];int n=min(width,end-s.at);if(!n)continue;
            for(int a=0;a<n;a++){
                auto scores=next.data()+(a*batch+j)*H*V;
                sig[a]=digest(scores);probs(scores,target[a],top);
            }
            s.advance(n,work,target,sig);
#ifdef SWEEP_RECORD
            record.ingest(j,base[j],n,batch,next.data()+j*H*V,s,work);
#endif
        }
    }
    // Re-evaluate all committed prefixes with no speculative KV cache.
    // Check all output logits for every proposed-and-accepted row, including
    // the row whose input law was used to correct the next committed token.
    reset();
    for(int t=0;t<end;t+=width){
        int n=min(width,end-t);in.resize(n*batch);fill(base.begin(),base.end(),t);
        for(int j=0;j<batch;j++)for(int a=0;a<n;a++){
            assert(lanes[j].at==end);in[a*batch+j]=t+a?lanes[j].actual[t+a-1]:pad;
        }
        auto scores=net.execute(in,n,base);
        for(int a=0;a<n;a++)for(int j=0;j<batch;j++){
            auto d=digest(scores.data()+(a*batch+j)*H*V);
            assert(d==lanes[j].hashes[t+a]);
        }
    }
    cout<<"count,width,horizon,top,seed,lane,policy,passes,columns,corrected,fix_changes,suffix,revised,changes,digest\n";
    for(auto&s:lanes){
        uint64_t tag=0;for(auto a:s.actual)for(int u:a)tag=tag*630319+u;
        cout<<count<<','<<width<<','<<horizon<<','<<top<<','<<seed<<','<<s.id<<','<<policies[s.job].name<<','<<s.pass<<','<<s.visits<<','<<s.fixes<<','<<s.edits<<','<<s.suffix<<','<<s.moved<<','<<s.touched<<','<<tag<<'\n';
    }
}
