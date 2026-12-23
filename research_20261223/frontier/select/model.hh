#include "targetcore.hh"
constexpr int FQ=D+2*K;
struct LayerParams {int n,base,add,bias;};
struct LayerWeights {
 Buf pre,post,qkv,bias,o,up,down,kv;
};
struct Decoder {
 Metal& g;TensorHead& p;
 Buf norm,phase,x,z,y;
 LayerWeights layers[NL];
 Decoder(Bench& e,TensorHead& p):g(p.g),p(p){
    Model& m=e.m;
    auto weight=[&](string tag,int width,initializer_list<string> names){
       auto a=g.buf(width*2);size_t used=0;
       for(auto k:names){
          auto [offset,n]=m.directory.at(tag+k+(k.ends_with(".bias")?"":".weight"));
          assert(used+n<=width);
          memcpy((uint16_t*)a.contents+used,m.bytes+offset,n*2);used+=n;
       }
       assert(used==width);return a;
    };
    for(int i=0;i<NL;i++){
       auto& l=layers[i];
       string pre="model.layers."+to_string(i)+".",att=pre+"self_attn.",mlp=pre+"mlp.";
       l.pre=weight(pre,D,{"input_layernorm"});l.post=weight(pre,D,{"post_attention_layernorm"});
       l.qkv=weight(att,FQ*D,{"q_proj","k_proj","v_proj"});
       l.bias=D==576?g.buf(FQ*2):weight(att,FQ,{"q_proj.bias","k_proj.bias","v_proj.bias"});
       l.o=weight(att,D*D,{"o_proj"});
       l.up=weight(mlp,2*M*D,{"gate_proj","up_proj"});
       l.down=weight(mlp,D*M,{"down_proj"});
       l.kv=g.buf(384*2*K*4);
    }
    norm=weight("model.",D,{"norm"});
    vector<float> cs;
    for(int i=0;i<32;i++)for(int j=0;j<32;j++){
       float th=i*powf(D==576?1e5f:1e6f,-2.f*j/64);
       cs.push_back(cosf(th));cs.push_back(sinf(th));
    }
    phase=g.copy(cs);
    x=g.buf(256*D*4);z=g.buf(256*M*2);y=g.buf(256*(2*M)*4);
 }
 void encode(Cmd cm,Buf nodes,int n,int base){
    assert(n>0&&n<=256&&base+n<=384);
    LayerParams l={n,base,0,int(D==896)};
    Meta a={D,V,0,0,0,0,0,roundTo(n,p.mr),0};
    auto groups=[&](int width){return(n*width+127)/128;};
    g.dispatch(cm,"embeddings",groups(D),{p.W,nodes,x},l);
    for(int i=0;i<NL;i++){
       auto& w=layers[i];
       g.dispatch(cm,"rmsnow",groups(32),{x,w.pre,z,y},l);l.add=1;
       a.Vm=FQ;p.multiply(cm,z,w.qkv,y,a);
       g.dispatch(cm,"rotary",groups((D+K)/2+K),{y,w.bias,phase,nodes,w.kv},l);
       g.dispatch(cm,"attend",groups(D/2),{y,w.kv,nodes,z},l);
       a.Vm=D;p.multiply(cm,z,w.o,y,a);
       g.dispatch(cm,"rmsnow",groups(32),{x,w.post,z,y},l);
       a.Vm=2*M;p.multiply(cm,z,w.up,y,a);
       g.dispatch(cm,"gated",groups(M),{y,z},l);
       a.Dm=M;a.Vm=D;
       g.dispatch(cm,p.mr==16?"down16":p.mr==32?"down32":"down64",a.R/p.mr*(D/p.nr),{z,w.down,y},a,p.sg*32);
       a.Dm=D;
    }
    g.dispatch(cm,"rmsnow",groups(32),{x,norm,p.X,y},l);
 }
};
struct Branches {
 Trial& c;Decoder& d;TensorHead& p;Metal& g;
 Buf nodes;int P=0;
 struct Row {int id,n,path[32];};
 Row pref[4];
 Branches(Bench& e,Trial& c,Decoder& d):c(c),d(d),p(c.p),g(c.g){
    nodes=g.buf(256*sizeof(Row));auto dst=(Row*)nodes.contents;
    for(int v=0;v<c.B;v++){
       int tree=c.off/c.N+v;auto& tok=e.context[c.f.series[tree]];
       Row a={};
       for(int j=0;j<c.f.len[tree]-1;j++){
          a.id=tok[j];a.path[a.n++]=P;dst[P++]=a;
       }
       pref[v]=a;assert(c.f.id[c.off+v*c.N]==tok[a.n]);
    }
    Stats st;
    auto cm=g.command();d.encode(cm,nodes,P,0);g.wait(cm,st);
 }
 Row append(int z,const Row& parent,int address){
    Row a=parent;assert(a.n<32);a.path[a.n++]=address;a.id=c.f.id[c.off+z];return a;
 }
 vector<uint16_t> ref;
 double rel=0;
 Stats tree(int mode,bool establish=false){
    auto start=Clock::now();Stats st;
    auto dst=(Row*)nodes.contents;
    for(int z=0;z<c.R;z++){
       int par=c.f.p[c.off+z];
       dst[z]=append(z,par<0?pref[z/c.N]:dst[par-c.off],P+z);
    }
    auto cm=g.command();d.encode(cm,nodes,c.R,P);
    if(mode)c.route(cm);
    int n=mode?c.B*c.S:c.R;
    p.head(cm,mode?p.compact:p.X,c.m,n);
    g.wait(cm,st);
    st.rows=c.R;
    auto y=(Best*)p.out.contents;auto sel=(int*)p.selected.contents;
    vector<int> pred(c.R,-1);
    for(int j=0;j<n;j++){
       int z=mode?sel[j]:j;
       if(z>=0){st.active++;pred[z]=y[j].i;}
    }
    c.finish(st,pred);st.wall=elapsed(start);
    auto h=(uint16_t*)p.X.contents;
    if(establish){
       ref.assign(h,h+c.R*D);double err=0,sum=0;
       for(int i=0;i<c.R*D;i++){
          double old=c.f.h[c.off*D+i],v=bit_cast<float>(uint32_t(h[i])<<16);
          err+=(v-old)*(v-old);sum+=old*old;
       }
       rel=sqrt(err/sum);assert(rel<.6);
    }else assert(!memcmp(ref.data(),h,2*c.R*D));
    return st;
 }
 struct Seq {Stats st;double firstTime=0;int first=0;};
 Seq chain(){
   auto start=Clock::now();Seq result;Stats& st=result.st;
   vector<int> pred(c.R,-1),roots;
   vector<Row> locations(c.R);
   vector<uint16_t> h;
   for(int t=0;t<c.B;t++)roots.push_back(t*c.N);
   while(!roots.empty()){
     auto dst=(Row*)nodes.contents;
     vector<int> sel;
     for(int z:roots)while(z>=0){
       int par=c.f.p[c.off+z],j=sel.size();
       auto& prev=par<0?pref[z/c.N]:locations[par-c.off];
       locations[z]=dst[j]=append(z,prev,P+st.rows+j);
       sel.push_back(z);
       if(c.f.children[z+c.off].empty())break;
       z=c.f.children[z+c.off][0]-c.off;
     }
     int n=sel.size();auto cm=g.command();d.encode(cm,nodes,n,P+st.rows);p.head(cm,p.X,c.m,n);
     g.wait(cm,st);st.rows+=n;st.active+=n;
     auto y=(Best*)p.out.contents;for(int i=0;i<n;i++)pred[sel[i]]=y[i].i;
     vector<int> next;
     for(int z:roots){
        while(z>=0&&pred[z]>=0){if(st.launches==1)result.first++;z=c.child(z,pred[z]);}
        if(z>=0)next.push_back(z);
     }
     roots=std::move(next);
     if(st.launches==1)result.firstTime=elapsed(start);
     auto validation=Clock::now();auto hidden=(uint16_t*)p.X.contents;
     for(int j=0;j<n;j++)assert(!memcmp(hidden+j*D,ref.data()+sel[j]*D,D*2));
     start+=Clock::now()-validation;
   }
   c.finish(st,pred);st.wall=elapsed(start);return result;
 }
};
