int main(){
 Tree tr;
 constexpr int L=192,C=32;
 vector<vector<int>> src(tr.prompts.names.size());
 for(int i=0;i<tr.prompts.n;i++)if(tr.prompts.pos[i])src[tr.prompts.seq[i]].push_back(tr.prompts.ids[i]);
 auto sequence=[&](initializer_list<int> keys,int n){
    vector<int> x;
    while(x.size()<n)for(int k:keys)x.insert(x.end(),src.at(k).begin(),src.at(k).end());
    x.resize(n);return x;
 };
 auto base=sequence({0,1},C-1);base.insert(base.begin(),tr.prompts.ids[0]);
 auto other=sequence({5,6},C-1);other.insert(other.begin(),tr.prompts.ids[0]);
 auto suffix=sequence({2,6,1,3,5,0},L),unseen=sequence({7,1,0,6,3,2},L);
 auto edit=base;edit.back()=src[6][0];assert(edit.back()!=base.back());
 auto far=base;far[1]=src[7][0];assert(far[1]!=base[1]);
 auto align=base;align.insert(align.begin()+1,src[5].begin(),src[5].begin()+8);
 auto longer=base;longer.insert(longer.end(),suffix.begin(),suffix.end());
 auto append=[&](const vector<int>& prefix,const vector<int>& x){
     int p=-1;
     for(int id:prefix)p=tr.add(p,id,0,0,false);
     int start=tr.nodes.size();for(int id:x)p=tr.add(p,id,0,0,false);return start;
 };
 int a=append(base,suffix);
 auto pair=[&](string tag,const vector<int>& prefix,const vector<int>& x){panel.push_back({tag,a,append(prefix,x),L});};
 pair("same",base,suffix);pair("recent",edit,suffix);pair("early",far,suffix);
 pair("other",other,suffix);pair("shift8",align,suffix);pair("repeat",longer,suffix);
 pair("unrelated",base,unseen);
 F x(tr.nodes.size()*D);
 for(int i=0;i<tr.nodes.size();i++)copy_n(tr.w.begin()+tr.nodes[i].tok*D,D,x.begin()+i*D);
 cout<<"dim,variant,layer,kind,n,width,rows,same,b4,b8,b16,b32,b64,q8,q8scaled,q4,q4scaled,rows8,rows4,cosine,rel\n";
 for(int l=0;l<NL;l++){x=tr.layer(l,0,std::move(x));cout.flush();}
 return 0;
}
