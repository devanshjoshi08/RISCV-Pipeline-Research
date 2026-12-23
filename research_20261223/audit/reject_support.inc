#include "tree_helpers.inc"
#include "reject_rng.hh"
#include <unordered_set>
using Vec=vector<double>;
struct Draft{
    Tree& t;
    int width,total;
    F state;
    vector<W> hash;
    vector<Ind> prompts;
    Draft(Tree&tr,const char*path,const char*ctx):t(tr),width(t.next[0].size()),total((t.nodes-1)/width){
        ifstream f(path,ios::binary);
        hash.resize(t.nodes*t.trees);state.resize(hash.size()*D);
        for(int i=0;i<hash.size();i++){
            assert(f.read((char*)&hash[i],8));assert(f.read((char*)(state.data()+i*D),4*D));
            assert(t.next[i].size()==(i%t.nodes<total?width:0));
            assert(bool(hash[i])==!t.next[i].empty());
        }
        assert(f.peek()==EOF);
        ifstream in(ctx);string label;int n;
        while(in>>label>>n){auto &v=prompts.emplace_back(n);for(int&x:v)assert(in>>x);}
        assert(prompts.size()==8);
    }
};
struct Entry{
    int id;
    double q,lo,hi;
};
enum Profile{ALL,PRIOR,PLAIN,COND,CTX,RICH,RICHPLAIN,EXACT,PLAINMASS,LOWCOST,NP};
const char* modeName[]={"all","prior","plain","cond","context","rich","richplain","rich_exact","firstmass","prior_mass"};
struct Parent{
    Ind ids;
    Vec q,Q,weights;
    vector<Entry> witnesses,exact;
    int context=0;
};
struct Trial{
    int nonfirst=0,leaf=0,failed=0,reads=0,firstRows=0,passes=0,rejected=0;
    W digest=0;
    double minGap=INFINITY;
    Ind chain,chosen;
};
struct Summary{
    int kept=0,active=0,probe=0,eager=0,max_depth=0,firstImpossible=0,terminal=0;
    vector<bool> retain;
};
