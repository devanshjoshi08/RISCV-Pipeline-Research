"""Generate the challenge and metadata exporter from the immutable initial verifier."""
from pathlib import Path
s=Path('reject.cc').read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
replace('LOWCOST,NP','LOWCOST,INIT,INITPRIOR,GROUP,TOPONLY,TOP8,NP')
replace('"prior_mass"','"prior_mass","initial","initial_prior","group","toponly","top8"')
replace('int context=0;','int context=0,top8=0;vector<Entry> without_context;')
replace('for(int i=0;i<32;i++)add(order[i]);','''for(int i=0;i<32;i++){add(order[i]);if(i==7)x.top8=x.witnesses.size();}
            for(int i=0;i<w;i++)x.without_context.push_back(x.witnesses[i]);
            for(int i=0;i<32;i++){
                int id=order[i];
                if(find(x.ids.begin(),x.ids.end(),id)!=x.ids.end())continue;
                auto ptr=find_if(x.witnesses.begin(),x.witnesses.end(),[&](const Entry&e){return e.id==id;});
                assert(ptr!=x.witnesses.end());x.without_context.push_back(*ptr);
            }''')
replace('auto &items=mode==EXACT?a.exact:a.witnesses;', 'auto &items=mode==EXACT?a.exact:mode==TOPONLY?a.without_context:a.witnesses;')
replace('int size=mode==ALL?0:mode==CTX?a.context:(mode==RICH||mode==RICHPLAIN||mode==EXACT)?int(items.size()):w;', 'int size=mode==ALL?0:mode==CTX?a.context:mode==TOP8?a.top8:(mode==RICH||mode==RICHPLAIN||mode==EXACT||mode>=INIT)?int(items.size()):w;')
replace('||mode==LOWCOST;', '||mode==LOWCOST||mode>=INITPRIOR;')
replace('mode!=PLAINMASS&&mode!=LOWCOST','mode!=PLAINMASS&&mode!=LOWCOST&&mode!=INIT&&mode!=INITPRIOR')
replace('extra+=max(0.,items[h].lo-lo*items[h].q);','extra+=(mode==GROUP?items[h].lo:max(0.,items[h].lo-lo*items[h].q));')
replace('z=lo+(extra/a.Q[k])*(1.-1e-10);','z=max(lo,(mode==GROUP?0.:lo)+(extra/a.Q[k])*(1.-1e-10));')
replace('void run(int draw){','''void metadata(ofstream& o){
        auto save=[&](auto val){o.write((char*)&val,sizeof(val));};
        for(int j=0;j<parents;j++){
            const auto& a=p[j];
            save(int(a.witnesses.size()));save(int(a.context));
            for(auto& x:a.witnesses){save(int(x.id));save(double(x.q));}
            for(auto v:a.Q)save(double(v));
            for(int draw=0;draw<16;draw++)for(int k=0;k<w;k++)save(U(j,k,draw));
        }
        assert(o);
    }
    pair<int,int> replay(const Summary&s,const Trial&tr){
        int pos=0,passes=0,rows=0;
        while(pos<tr.chain.size()){
            int j=tr.chain[pos];bool match=true;passes++;
            for(;;){
                assert(s.retain[j]);rows++;
                if(match){assert(j==tr.chain[pos]);pos++;}
                int next=-1;
                for(int k:t.next[base+j])if(s.retain[k-base]){next=k-base;break;}
                if(next<0)break;
                if(match&&(pos==tr.chain.size()||tr.chain[pos]!=next))match=false;
                j=next;
            }
        }
        assert(rows>=tr.chain.size()&&rows<=s.kept&&passes<=tr.passes);
        return {rows,passes};
    }
    void run(int draw,ofstream& paths){''')
replace('auto tr=reference(draw);','''auto tr=reference(draw);
        for(int j=0;j<tr.chain.size();j++)paths<<sid<<','<<draw<<','<<j<<','<<tr.chain[j]<<','<<tr.chosen[j]<<','<<(j+1==tr.chain.size())<<'\\n';
''')
replace('nested(LOWCOST,PLAINMASS);','''nested(LOWCOST,PLAINMASS);
            nested(RICH,TOP8);nested(RICH,TOPONLY);nested(RICH,GROUP);nested(GROUP,INITPRIOR);
            nested(RICHPLAIN,INIT);nested(RICH,INITPRIOR);''')
a=s.index('        for(int m=0;m<NP;m++){\n            auto&s=alt[m];')
s=s[:a]+'''        for(int m=0;m<NP;m++){
            auto&s=alt[m];auto [charged,passes]=replay(s,tr);
            cout<<sid<<','<<draw<<','<<modeName[m]<<','<<tr.digest<<','<<s.kept<<','<<s.probe<<','<<s.eager<<','<<charged<<','<<passes<<'\\n';
        }
    }
};
int main(int argc,char**argv){
    assert(argc==7);
    Tree t(argv);Draft draft(t,argv[4],argv[5]);
    string base=argv[6];
    ofstream o(base+".meta",ios::binary),paths(base+"_paths.csv");assert(o&&paths);
    int32_t fields[]{16,t.nodes,D,V,draft.width,draft.total,16};o.write((char*)fields,sizeof(fields));
    paths<<"request,draw,ordinal,node,token,bonus\\n";
    cout<<"sid,draw,mode,digest,kept,probes,eager,predRows,predPasses\\n";
    for(int sid=0;sid<t.trees;sid++){
        Replay r(draft,sid);r.metadata(o);
        for(int draw=0;draw<16;draw++)r.run(draw,paths);
        cout.flush();paths.flush();o.flush();
    }
}
'''
Path('reject_more.cc').write_text(s)
