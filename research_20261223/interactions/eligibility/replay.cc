// Standalone ChampSim V1 decoder, BTB, perceptron, scheduling and log checker.
// Reads only archived Tango rows. No ChampSim or eligible code included.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using B=uint8_t;
using W=uint32_t;
constexpr unsigned beginROI=500000,endROI=1500000;
const string dir="../scratch/eligible/";
template<class T>vector<T> readbinary(string fn){
    ifstream f(dir+fn,ios::binary|ios::ate);
    assert(f);
    auto size=f.tellg();assert(size%sizeof(T)==0);
    vector<T>d(size/sizeof(T));f.seekg(0);
    f.read((char*)d.data(),size);assert(f);return d;
}
enum Type { JMP,IND,CND,CALL,ICALL,RET,OTHER,NONE };
struct Trace{
    U pc;B control,taken;array<B,2> d;array<B,4>s;U pad[6];
    Type type()const{
        auto contains=[](auto& r,B id){return find(r.begin(),r.end(),id)!=r.end();};
        if(!contains(d,26))return NONE;
        bool stack=contains(s,6),flag=contains(s,25),ip=contains(s,26),w=contains(d,6);
        bool extra=any_of(s.begin(),s.end(),[](B id){return id&&id!=6&&id!=25&&id!=26;});
        if(!stack){
            if(!flag&&!extra)return JMP;
            if(!ip&&!flag)return IND;
            if(ip&&!w)return CND;
        }else if(w){
            if(!ip)return RET;
            if(!flag)return extra?ICALL:CALL;
        }
        return OTHER;
    }
};
struct Event {U pc,target,guess;W id,fetch,done,service;B y,issued,forced,pre,action,warm,bank,raw;};
struct Stop {U id,pc;W fetch,decode,done,flags;};
static_assert(sizeof(Trace)==64&&sizeof(Event)==48&&sizeof(Stop)==32);
struct Answer {
    U guess=0,owner=0; Type type=NONE;
    bool forced()const{return type!=NONE&&type!=CND;}
    bool live()const{return guess!=0;}
};
struct Target {
    struct Entry{U key=0,owner=0,dst=0;W age=0;Type kind=NONE;};
    array<array<Entry,8>,1024>sets{};
    array<U,4096> indirect{};
    deque<U> ras;
    array<W,1024> sizes{};
    W hist=0;
    int shift,setshift;
    Target(int tagbits=2,int setbits=2):shift(tagbits),setshift(setbits){sizes.fill(4);}
    W sub(U pc)const{return (hist^(pc>>2))&4095;}
    Answer access(W id,U pc,Type kind,U addr,bool y,int hideNT=0){
        auto&set=sets[(pc>>setshift)&1023];U tag=pc>>shift;
        auto it=find_if(set.begin(),set.end(),[tag](auto&x){return x.age&&x.key==tag;});
        Answer a;
        if(it!=set.end()){
            it->age=id+1;
            a={it->dst,it->owner,it->kind};
            if(a.type==RET)a.guess=ras.empty()?0:ras.back()+sizes[ras.back()&1023];
            if(a.type==IND||a.type==ICALL)a.guess=indirect[sub(pc)];
        }
        if(kind==NONE||(hideNT&&kind==CND&&!y&&!a.live()&&(hideNT==1||!a.forced())))return a;
        if(kind==CALL||kind==ICALL){
            if(ras.size()==64)ras.pop_front();
            ras.push_back(pc);
        }
        if(kind==IND||kind==ICALL)indirect[sub(pc)]=addr;
        if(kind==CND)hist=(2*hist+y)&4095;
        if(kind==RET&&!ras.empty()){
            auto last=ras.back();ras.pop_back();
            auto len=max(addr,last)-min(addr,last);
            if(len<=10)sizes[last&1023]=len;
        }
        if(addr){
            if(it==set.end())it=min_element(set.begin(),set.end(),[](auto&x,auto&z){return x.age<z.age;});
            *it={tag,pc,addr,id+1,kind};
        }
        return a;
    }
};
struct EarlierMask{
    array<deque<U>,1024> set;
    bool lookup(U pc,bool y){
        U x=pc;
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        auto& entries=set[(x^(x>>31))&1023];
        auto where=find(entries.begin(),entries.end(),pc);
        bool present=where!=entries.end();
        if(y){
            if(present)entries.erase(where);
            entries.push_front(pc);
            if(entries.size()>4)entries.pop_back();
        }
        return present;
    }
};
struct Perceptron{
    struct Save{U pc;int dot;W hist;};
    int w[163][25]{};
    deque<Save>q;
    W spec=0,real=0;
    bool step(U pc,bool train,bool y){
        auto dot=w[pc%163][24];
        for(unsigned i=0;i<24;i++)dot+=((spec>>i)&1)?w[pc%163][i]:-w[pc%163][i];
        bool pred=dot>=0;
        if(q.size()==100)q.pop_front();
        q.push_back({pc,dot,spec});
        spec=((spec<<1)|pred)&((1<<24)-1);
        if(train){
            auto it=find_if(q.begin(),q.end(),[=](auto x){return x.pc==pc;});
            auto h=it->hist;auto out=it->dot;q.erase(it);
            bool wrong=(out>=0)!=y;
            real=((real<<1)|y)&((1<<24)-1);
            if(wrong)spec=real;
            if(wrong||abs(out)<=60)for(int i=0;i<=24;i++){
                int& v=w[pc%163][i];
                v=clamp(v+((i==24||((h>>i)&1))==y?1:-1),-128,127);
            }
        }
        return pred;
    }
};
struct Info{
    Type kind;bool y; U target;
    Answer actual,masked,tagged,byte;
    bool use_base,use_mask;
};
map<string,U> basecnt;
vector<Info> classify(const vector<Trace>&rows,W n){
    Target btb,masked,tagged(0,2),byte(0,0);
    Perceptron legacy,limited;EarlierMask older;
    vector<Info> all(n);
    for(W i=0;i<n;++i){
        auto&r=rows[i];auto pc=r.pc;
        auto k=r.type();
        bool y=k==CND||k==OTHER?r.taken:k!=NONE;
        auto target=y?rows.at(i+1).pc:0;
        auto a=btb.access(i,pc,k,target,y);
        bool olderhit=k!=NONE&&older.lookup(pc,y);
        auto m=masked.access(i,pc,k,target,y,true);
        auto t=tagged.access(i,pc,k,target,y);
        auto f=byte.access(i,pc,k,target,y);
        bool hidden=k==CND&&!y&&!m.live();
        bool u=legacy.step(pc,k!=NONE||r.control,y);
        bool v=limited.step(pc,(k!=NONE||r.control)&&!hidden,y);
        all[i]={k,y,target,a,m,t,f,u,v};
        if(i<beginROI||i>=endROI)continue;
        auto&c=basecnt;
        c["controls_disagree"]+=bool(r.control)!=(k!=NONE);
        c["labels_disagree"]+=r.taken!=y;
        if(k==NONE){
            c["phantom_nonbranch_live"]+=a.live();c["phantom_forced"]+=a.forced();
            c["phantom_pred_t"]+=a.live()&&(a.forced()||u);
            continue;
        }
        c["all_branches"]++;
        c["remove_hidden_changes_target"]+=a.guess!=m.guess;
        if(k==CND){
            c["conditional"]++;c["visible"]+=a.live();
            c["hidden"]+=!y&&!a.live();c["missing_taken"]+=y&&!a.live();
            c["forced"]+=a.forced(); c["force_noguess"]+=a.forced()&&!a.live();
            c["hidden_but_recovered"]+=a.forced()&&!a.live()&&!y;
            c["hidden_but_recovered_change_mask"]+=a.forced()&&!a.live()&&!y&&m.live();
            c["visible_to_hidden_y"]+=a.live()&&!m.live()&&y;
            c["hidden_to_visible_y"]+=!a.live()&&m.live()&&y;
            c["visible_to_hidden_n"]+=a.live()&&!m.live()&&!y;
            c["hidden_to_visible_n"]+=!a.live()&&m.live()&&!y;
            c["visible_alias"]+=a.live()&&a.owner!=pc;
            c["visible_alias_cond"]+=a.live()&&a.owner!=pc&&a.type==CND;
            c["visible_alias_ind"]+=a.live()&&a.owner!=pc&&(a.type==IND||a.type==ICALL);
            c["visible_alias_return"]+=a.live()&&a.owner!=pc&&a.type==RET;
            c["visible_target_error_y"]+=a.live()&&y&&a.guess!=target;
            c["visible_target_error_y_same_pc"]+=a.live()&&y&&a.guess!=target&&pc==a.owner;
            c["remove_hidden_changes_cond_target"]+=a.guess!=m.guess;
            c["remove_hidden_changes_cond_visibility"]+=a.live()!=m.live();
            c["fulltag_visible"]+=t.live();c["fulltag_lost"]+=a.live()&&!t.live();
            c["fulltag_gain"]+=!a.live()&&t.live();c["fulltag_change_target"]+=a.guess!=t.guess;
            c["older_visible"]+=olderhit;
            c["older_target"]+=!olderhit&&y;
            c["older_hidden"]+=!olderhit&&!y;
            c["older_gain_t"]+=olderhit&&!a.live()&&y;
            c["older_gain_nt"]+=olderhit&&!a.live()&&!y;
            c["older_lost_t"]+=!olderhit&&a.live()&&y;
            c["older_lost_nt"]+=!olderhit&&a.live()&&!y;
            c["fullbyte_visible"]+=f.live();c["fullbyte_lost"]+=a.live()&&!f.live();
            c["fullbyte_gain"]+=!a.live()&&f.live();c["fullbyte_change_target"]+=a.guess!=f.guess;
        }else{
            c["remove_hidden_flips_fallback"]+=u!=v;
            auto effect=[&](Answer x,bool pred){return ((x.forced()||pred)?x.guess:0)!=target||(k==OTHER&&(x.forced()||pred)!=y);};
            c["other_miss_actual"]+=effect(a,u);c["other_miss_mutant"]+=effect(m,v);
            c["other_miss_diff"]+=effect(a,u)!=effect(m,v);
            c["other_miss_diff_target_only"]+=effect(a,u)!=effect(m,u);
            c["other_miss_diff_fallback_only"]+=effect(a,u)!=effect(a,v);
        }
    }
    return all;
}
void line(string mode,map<string,U>c){for(auto [key,v]:c)cout<<mode<<','<<key<<','<<v<<'\n';}
void check(const vector<Trace>&rows,const vector<Info>&info,int mode){
    string prefix="pilot/tango_"+to_string(mode);
    auto e=readbinary<Event>(prefix+".bp");
    auto s=readbinary<Stop>(prefix+".hit");
    ifstream log(dir+prefix+".log");
    string row;W offset=0;
    while(getline(log,row)){
        if(row.starts_with("Warmup complete CPU 0"))offset=stoul(row.substr(row.find("cycles: ")+8));
    }
    assert(offset);
    for(auto&stop:s){stop.fetch+=offset;stop.decode+=offset;stop.done+=offset;}
    ifstream stats(dir+prefix+".stats");
    W nt,nw,ne,nq,nh,peak,peak_ctx,last_ctx;char comma;
    stats>>nt>>comma>>nw>>comma>>ne>>comma>>nq>>comma>>nh>>comma>>peak>>comma>>peak_ctx>>comma>>last_ctx;
    assert(stats&&nt>=endROI&&nt<=info.size()&&ne==e.size());
    map<string,U>c;
    W j=0,h=0,queued=0,services=0,prev=0,minfetch=0,lastfetch=0,lastskip=0,maxdone=0,lag=0,tail=0;
    bool pending=false;
    deque<pair<W,bool>> waiting;
    W maxq=0,maxctx=0,nctx=0;
    for(W id=0;id<nt;id++){
        auto [k,y,target,a,m,t,f,u,v]=info[id];
        auto pc=rows[id].pc;
        if(k==NONE)continue;
        bool issue=a.forced()||u;
        bool roi=id>=beginROI&&id<endROI;
        const Event* q=nullptr;
        if(k==CND){
            q=&e.at(j++);
            int order[]={1,0,2,3,1,2};
            int action=(a.live()||mode==4)?1:(y?order[mode]:(mode==5?3:0));
            assert(q->pc==pc&&q->y==y&&q->id==id&&q->target==target);
            assert(q->guess==a.guess&&q->forced==a.forced()&&q->action==action);
            assert(q->warm==(id<nw)&&q->issued==(a.forced()||q->pre));
            assert(a.live()||(!q->pre&&!q->bank&&!q->raw));
            assert(q->fetch>=max(minfetch,lastfetch));
            assert(!q->done||q->done>q->fetch);
            issue=q->issued;lastfetch=q->fetch;
            if(id<beginROI)assert(q->service==(action?q->fetch:0));
            else if(action){
                ++queued;
                while(!waiting.empty()&&waiting.front().first&&waiting.front().first<=q->fetch){
                    nctx-=waiting.front().second;waiting.pop_front();
                }
                bool ctx=action!=3;waiting.emplace_back(q->service,ctx);nctx+=ctx;
                maxq=max(maxq,W(waiting.size()));maxctx=max(maxctx,nctx);
                if(q->service){
                    assert(!pending&&q->done&&q->service==max(prev+1,q->done+2));
                    prev=q->service;++services;
                    if(roi){
                        c["trained_while_skip_unfinished"]+=lastskip>prev;
                        c["trained_before_skipped_label_plus2"]+=lastskip+2>prev;
                    }
                }else pending=true;
            }else{
                assert(!q->service);
                if(q->done)lastskip=max(lastskip,q->done);
            }
            if(roi){
                c["warm_overlap"]+=q->warm;
                c["hits_wrong"]+=a.live()&&issue!=y;
                c["hits_wrong_alias"]+=a.live()&&issue!=y&&a.owner!=pc;
                c["hits_wrong_clean"]+=a.live()&&issue!=y&&a.owner==pc;
                c["hits_wrong_clean_fulltag"]+=a.live()&&issue!=y&&a.owner==pc&&t.live();
                c["pre_wrong"]+=a.live()&&q->pre!=y;
                c["pre_wrong_clean"]+=a.live()&&q->pre!=y&&a.owner==pc;
                c["extra_context_reserve"]+=!q->action;
                c["direction_misses"]+=issue!=y;
                c["preceded_by_unfinished"]+=maxdone>q->fetch;
                c["preceded_by_true_unknown"]+=lag>q->fetch;
                c["nonzero_service"]+=q->service!=0;
                c["trained_fulltag_change"]+=(action!=(t.live()||mode==4?1:(y?order[mode]:(mode==5?3:0))));
            }
            if(!q->warm){
                maxdone=max(maxdone,q->done);
                if(y!=issue)lag=max(lag,q->done);
            }
        }
        bool bad=(issue?a.guess:0)!=target||((k==CND||k==OTHER)&&y!=issue);
        if(id>=nw&&bad){
            c["total_misses"]++;c["cond_misses"]+=k==CND;
            c["miss_"+to_string(k)]++;
            c["redirected_hidden_n"]+=k==CND&&!a.live()&&!y;
            c["redirected_missing_t"]+=k==CND&&!a.live()&&y;
            if(h>=s.size()){++tail;continue;}
            auto&d=s.at(h++);
            assert(d.id==id&&d.pc==pc&&(d.flags&7)==unsigned((k==CND)+2*y+4*issue));
            assert(d.fetch>=minfetch&&d.fetch<=d.decode&&d.decode<=d.done);
            bool early=!(d.flags&16)&&(k==JMP||k==CALL||((k==CND||k==OTHER)&&y==issue));
            assert(bool(d.flags&8)==early);
            if(early)assert(d.done==d.decode);
            if(q){
                assert(q->fetch==d.fetch);
                if(!early)assert(q->done==d.done);
                c["target_only"]+=issue==y;
                c["decode_recover"]+=early;
                c["visible_direction_wrong"]+=a.live()&&issue!=y;
                c["missing_direction_wrong"]+=!a.live()&&issue!=y;
            }
            minfetch=d.done+1;
        }
    }
    assert(j==e.size()&&h==s.size()&&tail<=1);
    assert(queued==nq&&services==nh&&maxq==peak&&maxctx==peak_ctx);
    c["warm_clock"]=offset;c["events"]=j;c["stop_events"]=h;c["nqueue"]=queued;c["served"]=services;
    c["peak_queue"]=maxq;c["peak_contexts"]=maxctx;c["end_tail"]=tail;
    line(to_string(mode),c);
}
#ifndef EXTERNAL_DRIVER
int main(){
    auto trace=readbinary<Trace>("gtrace_v2_tango_1508192.trace");
    assert(trace.size()==1508192);
    auto info=classify(trace,1508191);
    cout<<"mode,metric,value\n";line("all",basecnt);
    for(int mode=0;mode<6;mode++)check(trace,info,mode);
}

#endif
