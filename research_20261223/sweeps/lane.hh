#pragma once
#include "policy.hh"
using namespace sweep;
struct Lane{
    int id,job,at=warm,last=warm,pass=0,visits=0,suffix=0,moved=0,edits=0,fixes=0,touched=0;
    vector<Slot> active;
    Dist fill;
    RNG tail,checks,revise;
    uint64_t innovation;
    vector<Tokens> actual;
    vector<uint64_t> hashes;
    Lane(int b,int policy,const Prefix&p,int width,uint64_t seed):
        id(b),job(policy),active(width),tail(seed+1),checks(seed+2),revise(seed+3),innovation(seed+4),
        actual(p.sample.begin(),p.sample.end()),hashes(p.hash.begin(),p.hash.end()){}
    uint64_t forslot(int t)const{return innovation+uint64_t(t)*784160312731ULL;}
    Slot& slot(int t){return active[t%active.size()];}
    void extend(int end){
        auto rest=policies[job].rest;
        for(;last<end;last++){
            auto &s=slot(last);s.q=fill;
            s.x=draw(s.q,tail,rest,forslot(last));
        }
    }
    void advance(int n,vector<pc::Row>&work,vector<Dist>&targets,const vector<uint64_t>&sig){
        const auto [name,decision,rest]=policies[job];
        (void)name;pass++;visits+=n;
        Tokens update[pc::M]{};
        for(int i=0;i<n;i++){
            auto &s=slot(at+i);
            prep(work[i],s,targets[i]);update[i]=s.x;
        }
        int first=n;
        if(decision==Keep)first=backward(work.data(),update,n,checks);
        else if(decision==Block){
            auto ans=pc::verify<true,pc::BLOCK>(work.data(),n,checks);
            if(ans.accepted<n){first=ans.accepted;update[first]=ans.y;}
        }else{
            for(int i=0;i<n;i++){
                update[i]=step(decision,work[i],checks);
                if(update[i]!=work[i].x){first=i;break;}
            }
        }
        int add=min(n,first+1);
        if(first<n){fixes++;edits+=changes(work[first].x,update[first]);}
        if(trace)cout<<"W,"<<id<<','<<job<<','<<at<<','<<n<<','<<first<<'\n';
        for(int i=0;i<add;i++){actual.push_back(update[i]);hashes.push_back(sig[i]);}
        for(int i=add;i<n;i++){
            auto&s=slot(at+i);
            if(rest==Fresh||rest==Shared)update[i]=draw(targets[i],tail,rest,forslot(at+i));
            else if(rest!=Keep)update[i]=step(rest,work[i],revise);
            moved+=update[i]!=s.x; suffix++;touched+=changes(s.x,update[i]);
            s.x=update[i];s.q=targets[i];
        }
        // At new positions, even the old final conditional law depends on
        // strictly earlier columns. It is a cheap context-sensitive seed.
        fill=targets[n-1];
        at+=add;
        assert(int(actual.size())==at&&last>=at);
    }
    static bool trace;
};
bool Lane::trace=false;
