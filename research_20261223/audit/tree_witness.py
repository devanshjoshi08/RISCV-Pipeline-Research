"""Analytic additive near-tie using one actual binary root's child pair."""
from pathlib import Path
s=Path('out_tree.cc').read_text()
s=s[:s.index('int main(int argc,char**argv)')]
Path('tree_witness.cc').write_text(s+r'''
int main(int argc,char **argv){
    assert(argc==4);Tree t(argv);assert(t.nodes==63);
    cout.precision(12);
    cout<<"dim,tree,first,second,biasSecond,refFirst,refSecond,sdotFirst,sdotSecond,bestFull,bestSDOT,denseGap,sparseGap,guard\n";
    for(int tree=0;tree<t.trees;tree++){
        int root=tree*t.nodes;
        Ind rows(t.nodes);iota(rows.begin(),rows.end(),root);
        F ref=t.project(rows,1024);
        int a=t.token[t.next[root][0]],b=t.token[t.next[root][1]];
        int full=max_element(ref.begin(),ref.begin()+V)-ref.begin();
        if(full==b)swap(a,b);
        if(full!=a)continue;
        auto fast=[&](int r){return cblas_sdot(D,t.h.data()+root*D,1,t.weight.data()+r*D,1);};
        float u=fast(a),v=fast(b);
        float bias=float(.5*((double(ref[a])-ref[b])+(double(u)-v)));
        if(bias<0||bias>36)continue;
        auto winner=[&](float x,float y){return x>y||(x==y&&a<b)?a:b;};
        int good=winner(ref[a],ref[b]+bias),bad=winner(u,v+bias);
        if(good==bad)continue;
        float low=max(nextafterf(float(u-t.gap(root,a)),-INFINITY),nextafterf(float(v-t.gap(root,b)),-INFINITY)+bias);
        bool keep1=nextafterf(float(u+t.gap(root,a)),INFINITY)>=low,keep2=nextafterf(float(v+t.gap(root,b)),INFINITY)+bias>=low;
        assert(keep1&&keep2);
        cout<<D<<','<<tree<<','<<a<<','<<b<<','<<bias<<','<<ref[a]<<','<<ref[b]<<','<<u<<','<<v<<','<<good<<','<<bad<<','<<(ref[a]-(ref[b]+bias))<<','<<(u-(v+bias))<<','<<t.gap(root,a)+t.gap(root,b)<<'\n';
        return 0;
    }
    return 1;
}
''')
