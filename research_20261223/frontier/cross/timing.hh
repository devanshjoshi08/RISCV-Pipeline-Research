#pragma once
#include "common.hh"
#include <queue>
#include <cstdlib>
// Correct-path event times for availability screening, not an IPC simulator.
struct TimeLine {
    struct Cache {
        struct Line{Word id=~0ULL;int used=0,fill=0;};
        vector<array<Line,8>> sets;
        explicit Cache(int n):sets(n){}
        int get(Word id,int t){
            auto&s=sets[id%sets.size()];
            for(auto&l:s)if(l.id==id){l.used=t;return l.fill;}
            return -1;
        }
        void put(Word id,int t,int f){
            auto&s=sets[id%sets.size()];auto*low=&s[0];
            for(auto&l:s)if(l.used<low->used)low=&l;
            *low={id,t,f};
        }
    };
    struct Op{
        Word pc=0,history=0;
        int fetch=0,issue=0,done=0,ret=0,mem=0,loads=0;
        int best_advance=0;
        bool target=false,critical=false,stack=false,miss=false;
    };
    struct Band{
        Byte issued=0,loads=0,stores=0,branch=0;
        bool take(bool l,bool s,bool b){
            if(issued>=8||(l&&loads>=3)||(s&&stores>=2)||(b&&branch>=2))return false;
            ++issued;loads+=l;stores+=s;branch+=b;return true;
        }
    };
    vector<Op> op;
    vector<Event> memory;
    vector<int> loadIndex;
    int ids=0,mispredict=0;
    static constexpr int ROB=320,W=6;
    TimeLine(const char*path,int total,int control):op(total){
        vector<Byte> labels; if(control==2){
            const char* file=getenv("TAGE_LABELS");assert(file);
            ifstream src(file,ios::binary);labels.resize(total);
            src.read(reinterpret_cast<char*>(labels.data()),total);assert(src.gcount()==total);
        }
        const bool finite=getenv("FINITE_QUEUES")!=nullptr;
        priority_queue<int,vector<int>,greater<int>> scheduler;deque<int> loads,stores;
        Stream st(path);
        Cache l1(64),l2(1024),l3(16384); // 32KiB, 512KiB, 8MiB
        unordered_map<Word,int> previousStore;
        unordered_map<Word,int> sourceIDs;
        vector<Band> ports;
        ports.reserve(total);
        array<int,256> last;last.fill(-1);
        array<Byte,16384> pred;pred.fill(1);
        memory.reserve(total/2);loadIndex.reserve(total/3);
        int barrier=0;Word hist=0;
        for(int t=0;t<total;t++){
            auto&o=op[t];
            o.fetch=max({barrier,t?op[t-1].fetch:0,t>=W?op[t-W].fetch+1:0,t>=ROB?op[t-ROB].ret+1:0});
            auto&r=st.next();o.pc=r.pc();o.history=hist;
            if(control==2){
                bool conditional=r.bytes[8]&&r.bytes[120]==2;
                assert(conditional==bool(labels[t]));
                if(conditional)assert((labels[t]-1)/2==r.bytes[9]);
            }
            if(finite){
                // Reserve at predicted rename F+5. Slots freed after issue or retirement.
                if(scheduler.size()>=160)o.fetch=max(o.fetch,scheduler.top()-5);
                if(r.address(0)&&loads.size()>=128)o.fetch=max(o.fetch,loads.front()-5);
                if(r.address(4)&&stores.size()>=64)o.fetch=max(o.fetch,stores.front()-5);
                while(!scheduler.empty()&&scheduler.top()<=o.fetch+5)scheduler.pop();
                while(!loads.empty()&&loads.front()<=o.fetch+5)loads.pop_front();
                while(!stores.empty()&&stores.front()<=o.fetch+5)stores.pop_front();
            }
            o.mem=memory.size();o.loads=loadIndex.size();o.target=eligible(r);o.stack=is_stack(r);
            bool br=r.bytes[8],load=r.address(0),store=r.address(4);
            int earliest=o.fetch+8;
            int src[4],ns=0;
            for(int j=12;j<16;j++){
                int id=r.bytes[j];
                if(!id||id==26||last[id]<0)continue;
                int p=last[id];if(find(src,src+ns,p)!=src+ns)continue;
                src[ns++]=p;
            }
            for(int j=0;j<4;j++)if(r.address(j)){
                Word a=r.address(j);int z=r.size(j);
                assert(z>0&&z<=64);
                for(Word block=a>>3;block<=(a+z-1)>>3;block++){
                    auto p=previousStore.find(block);
                    if(p!=previousStore.end())earliest=max(earliest,p->second);
                }
            }
            int is=earliest;
            for(int j=0;j<ns;j++)is=max(is,op[src[j]].done);
            for(;;is++){
                if(int(ports.size())<=is)ports.resize(is+4096);
                if(ports[is].take(load,store,br))break;
            }
            for(int j=0;j<ns;j++){
                auto&p=op[src[j]];if(!p.target||p.done!=is)continue;
                int other=earliest;
                for(int k=0;k<ns;k++)if(k!=j)other=max(other,op[src[k]].done);
                if(other<is){p.critical=true;p.best_advance=max(p.best_advance,is-other);}
            }
            o.issue=is;o.done=is+(r.bytes[119]?4:1);
            for(int j=0;j<6;j++)if(r.address(j)){
                bool wr=j>=4;
                auto a=r.address(j);int size=r.size(j);
                assert(size>=1&&size<=64&&!(o.pc>>63));
                Word key=(o.pc<<1)|wr;
                auto[keyit,added]=sourceIDs.try_emplace(key,ids);
                if(added)++ids;
                if(!wr)loadIndex.push_back(int(memory.size()));
                memory.push_back({key,a,size<=8?r.data(j):0,t,keyit->second,size,o.stack,br});
                if(wr)for(Word block=a>>3;block<=(a+size-1)>>3;block++)previousStore[block]=is+1;
                for(Word line=a>>6;line<=(a+size-1)>>6;line++){
                    int lat=4,fill=l1.get(line,t+1);
                    if(fill<0){lat=13;fill=l2.get(line,t+1);}
                    if(fill<0){lat=42;fill=l3.get(line,t+1);}
                    if(fill<0){lat=170;fill=0;}
                    int completion=max(is+lat,fill);
                    if(lat>=170)l3.put(line,t+1,completion);
                    if(lat>=42)l2.put(line,t+1,completion);
                    if(lat>=13)l1.put(line,t+1,completion);
                    if(!wr){o.done=max(o.done,completion);o.miss|=lat>4;}
                }
            }
            assert(!o.target||o.mem+1==int(memory.size()));
            o.ret=max({o.done+1,t?op[t-1].ret:0,t>=W?op[t-W].ret+1:0});
            for(int j=10;j<12;j++)if(r.bytes[j]&&r.bytes[j]!=26)last[r.bytes[j]]=t;
            if(finite){
                scheduler.push(o.issue+1);
                if(load)loads.push_back(o.ret+1);
                if(store)stores.push_back(o.ret+1);
                assert(scheduler.size()<=160&&loads.size()<=128&&stores.size()<=64);
            }
            if(br){
                if(r.bytes[120]==2){
                    auto&b=pred[(mix(o.pc)^hist)&(pred.size()-1)];
                    if((control==1&&((b>=2)!=bool(r.bytes[9])))||(control==2&&((labels[t]-1)&1))){barrier=max(barrier,o.done+12);mispredict++;}
                    if(r.bytes[9])b=min<int>(3,b+1);else b=max<int>(0,b-1);
                }
                hist=(hist<<4)^(mix(o.pc)&14)^r.bytes[9];
            }
        }
    }
};
