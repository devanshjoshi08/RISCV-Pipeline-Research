#define PAIRING
#include "bound.cc"
#include <deque>
static constexpr U emptyTag=~0ULL;
static I sig(U pc,I offset){return ((pc^(pc>>11)^(pc>>19))*7u+offset)&1023;}
struct Line{
    U tag=emptyTag;int age=0;I key=0;
    unsigned char ever=0,valid=0x55,rrpv=0,uses=0;
    bool dirty=false,pf=false;I modified=0;
};
struct Row{
    Line p,s;
    bool shared()const{return s.tag!=emptyTag;}
    int age()const{return shared()?max(p.age,s.age):p.age;}
};
struct History{I old=0,last=0,visits=0,dirt=0;int ctr=0;};
struct Conf{
    const char*name;
    int cap=8,spill=0,pairs=0,policy=0;
    bool trusted=false,active=false,reuse=false,blank=false,veto=false,merge=false;
};
struct Machine{
    Conf c;
    array<array<Row,10>,64> bank{};
    array<History,1024> predictors{};
    deque<Line> spill;
    int now=0;uint32_t draws=231559;
    int warm;
    I reads=0,writes=0,miss=0,rfo=0,prefetch=0,shared=0,added=0,oldhit=0,prehit=0,vichit=0,refill=0,refillw=0,wb=0,wb16=0;bool scoring=false;
    explicit Machine(Conf cfg,int w):c(cfg),warm(w){}
    void learn(const Line&v){
        if(v.tag==emptyTag)return;
        auto&h=predictors[v.key];h.old=h.last;h.last=v.ever;
        h.visits++;h.dirt=((h.dirt<<1)|v.dirty)&7;
        if(scoring&&v.dirty){wb++;wb16+=popcount(v.modified);assert(v.modified&&!(v.modified&~v.valid));}
        if(v.uses<2&&h.ctr>0)--h.ctr;
    }
    void used(Line&x,I mask,bool wr,bool demand){
        x.age=++now;x.rrpv=0;x.ever|=mask;x.dirty|=wr;if(wr)x.modified|=mask;
        if(x.uses<2)++x.uses;
        auto&h=predictors[x.key];h.ctr=min(h.ctr+1,7);
        if(x.pf&&demand){x.pf=false;++prehit;}
    }
    bool visit(Request r,bool pf){
        auto&set=bank[r.line&63];I mask=pf?0:Sim::group(r.mask,16);
        bool score=r.id>=warm,wr=r.write;
        scoring=score;int lru=0,paired=0,free=-1;
        for(int j=0;j<c.cap;j++){
            auto&v=set[j];bool prior=v.s.tag==r.line;
            if(prior||v.p.tag==r.line){
                if(pf)return false;
                auto&t=prior?v.s:v.p;
                if(!v.shared()||((!wr||c.merge)&&!(mask&~t.valid))){
                    if(score){shared+=v.shared();oldhit+=prior;}
                    used(t,mask,wr,score);return false;
                }
                assert(c.merge||(!v.p.dirty&&!v.s.dirty));
                if(score){refill+=!wr;refillw+=wr;miss+=!wr;rfo+=wr;}
                Line chosen=t;learn(prior?v.p:v.s);
                chosen.valid=0x55;used(chosen,mask,wr,score);v={chosen,{}};
                return true;
            }
            paired+=v.shared();if(v.p.tag==emptyTag)free=j;
            if(v.age()<set[lru].age())lru=j;
        }
        if(score){miss+=!pf&&!wr;rfo+=wr;prefetch+=pf;}
        int first=mask?countr_zero(mask):6;
        auto key=sig(r.pc,first);auto&h=predictors[key];
        if(free>=0)lru=free;
        else if(c.policy==1||c.policy==2){
            for(lru=-1;lru<0;){
                for(int i=0;i<c.cap;i++)if(set[i].p.rrpv==3){lru=i;break;}
                if(lru<0)for(int i=0;i<c.cap;i++)++set[i].p.rrpv;
            }
        }
        Line incoming{r.line,++now,key,(unsigned char)mask,0x55,(unsigned char)(c.policy==2&&!h.ctr?3:2),(unsigned char)(!pf),wr,pf};
        if(wr)incoming.modified=mask;
        if(c.spill&&!pf){
            auto prior=find_if(spill.begin(),spill.end(),[&](auto&v){return v.tag==r.line;});
            if(prior!=spill.end()){
                incoming=*prior;used(incoming,mask,wr,score);spill.erase(prior);
                if(score){vichit++;miss-=!wr;rfo-=wr;}
            }
        }else if(c.spill&&pf){
            auto prior=find_if(spill.begin(),spill.end(),[&](auto&v){return v.tag==r.line;});
            if(prior!=spill.end()){prefetch-=score;return false;}
        }
        if(c.pairs&&free<0&&!wr){
            bool confident=!c.trusted||(h.visits>=2&&h.old==h.last);
            if(confident&&(!c.veto||!h.dirt)){
                I reserved=mask|(c.blank?0:(h.old|h.last));
                int save=-1;
                for(int j=0;j<c.cap;j++){
                    if(!c.active&&j!=lru)continue;
                    auto&v=set[j];auto&t=v.p;
                    if(paired>=c.pairs||v.shared()||t.dirty||!t.ever||t.ever==0x55||(t.ever&reserved))continue;
                    if(c.reuse&&t.uses<2)continue;
                    if(c.veto&&predictors[t.key].dirt)continue;
                    if(c.trusted&&(!predictors[t.key].visits||predictors[t.key].last!=t.ever))continue;
                    if(save<0||t.age<set[save].p.age)save=j;
                }
                if(save>=0){
                    auto&v=set[save];v.s=v.p;v.s.valid=v.s.ever;
                    incoming.valid=0x55&~v.s.valid;
                    assert(!(mask&~incoming.valid));
                    v.p=incoming;added+=score;return true;
                }
            }
        }
        auto&v=set[lru];
        if(c.spill&&v.p.tag!=emptyTag){
            spill.push_back(v.p);
            if(spill.size()>c.spill){learn(spill.front());spill.pop_front();}
        }else {learn(v.p);learn(v.s);}
        if(c.policy==3&&free<0){ // 1/32 BIP
            draws^=draws<<13;draws^=draws>>17;draws^=draws<<5;
            if(draws&31)incoming.age=set[lru].age()-1;
        }
        v={incoming,{}};return true;
    }
    void run(const vector<Request>&q,bool pf){
        for(auto&r:q){
            reads+=!r.write&&r.id>=warm;writes+=r.write&&r.id>=warm;
            if(visit(r,false)&&pf&&!r.write&&(r.line&63)!=63)
                visit({r.line+1,r.pc,r.id,0,false},true);
        }
    }
    void emit(){
        cout<<','<<c.name<<','<<reads<<','<<writes<<','<<miss<<','<<rfo<<','<<prefetch<<','<<shared<<','<<added<<','<<oldhit<<','<<prehit<<','<<vichit<<','<<refill<<','<<refillw<<','<<wb<<','<<wb16<<'\n';
    }
};
int main(int argc,char**argv){
    auto q=decode(argc,argv);
    int total=atoi(argv[4]),warm=atoi(argv[5]);string type=argv[3];
    vector<Conf> choices={{"lru"},{"nine",9},{"ten",10},{"vc8",8,8},{"vc16",8,16},{"srrip",8,0,0,1},{"ship",8,0,0,2},{"bip",8,0,0,3},
      {"plain",8,0,1,0,false,false,false,true},{"split",8,0,1},{"trusted",8,0,1,0,true},{"active",8,0,1,0,false,true},
      {"two",8,0,2,0,false,true},{"trust2",8,0,2,0,true,true},{"reuse",8,0,2,0,false,true,true},{"four",8,0,4,0,false,true},
      {"a4trust",8,0,4,0,true,true},
      {"veto",8,0,1,0,false,false,false,false,true},
      {"veto2",8,0,2,0,false,true,false,false,true},
      {"veto4",8,0,4,0,true,true,false,false,true},
      {"merge",8,0,1,0,false,false,false,false,false,true},
      {"merge2",8,0,2,0,false,true,false,false,false,true},
      {"merge4",8,0,4,0,true,true,false,false,false,true}};
    cout<<"name,type,roi,pf,mode,reads,writes,miss,rfo,prefetch,shared,added,oldhit,prehit,vichit,refill,refillw,wb,wb16\n";
    for(bool pf:{false,true}){
        for(auto cfg:choices){
            Machine m(cfg,warm);m.run(q,pf);
            cout<<argv[2]<<','<<type<<','<<total-warm<<','<<pf;m.emit();
        }
    }
}
