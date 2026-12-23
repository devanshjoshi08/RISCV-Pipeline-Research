namespace fwd {
constexpr int NL=16,NP=6,Count=NP*NL;
struct Track{
 Word x,y;
 int depth=0,lastQ=7,step=0;
 bool bonus=false;
 Track(){x.fill(V);y=x;}
};
void series(){
 auto ids=load<Word>("ids",T*B);
 auto refp=load<float>("p.logits",T*B*N),refq=load<float>("w6.logits",T*B*N);
 Reader reader;Ends ends(reader);
 vector<Layer> p,q;p.reserve(L);q.reserve(L);
 for(int k=0;k<L;k++){
  p.emplace_back(reader,k,0);q.emplace_back(reader,k,6);
  for(auto*buf:{&p.back().k,&p.back().v})buf->reserve(size_t(T)*Count*2*D);
  for(auto*buf:{&q.back().k,&q.back().v})buf->reserve(size_t(T)*Count*D);
 }
 Track state[Count];
 cout<<"lane,t,policy,method,depth,hit,bonus,terminal,hamming,round,targetrows,qcall,qrows,accepted_overlap\n"<<setprecision(8);
 for(int t=0;t<T;t++){
  vector<int> old,alt;
  for(auto&v:state){
   old.insert(old.end(),v.y.begin(),v.y.end());
   alt.insert(alt.end(),v.x.begin(),v.x.end());
  }
  Vec qval=ends.input(old,t),pval=qval;
  push(pval,ends.input(alt,t));
  for(auto& z:q)z.run(qval,Count);
  for(auto& z:p){
   z.run(pval,2*Count);
   // Both lanes subsequently retain only the actual token's history.
   for(auto *kv:{&z.k,&z.v}){
    auto u=kv->end()-2*Count*D;
    copy_n(u,Count*D,u+Count*D);
   }
  }
  Vec P=ends.scores(pval),Q=ends.scores(qval);
  for(int j=0;j<Count;j++){
   Track&v=state[j];
   int lane=j/NP,policy=j%NP/2,prod=j%2;
   auto pnow=P.data()+j*N,pstale=pnow+Count*N,qnow=Q.data()+j*N;
   if(t<=8){
    int off=N*(B*t+lane);
    assert(equal(pnow,pnow+N,refp.data()+off));
    assert(equal(qnow,qnow+N,refq.data()+off));
   }
   if(v.x==v.y)assert(equal(pnow,pnow+N,pstale));
   if(t<8){v.x=v.y=ids[B*t+lane];continue;}
   PMF truep(pnow);
   RNG fresh(lane,t,410),gate(lane,t,411),fix(lane,t,412+prod),direct(lane,t,414);
   int used=v.depth,extra=v.bonus,terminal=!extra&&t==T-1;
   int qcall=0,qrows=0,hamming=0,hit=0;double val=0;
   if(extra||terminal){
    v.x=v.y=truep.draw(direct);
    v.bonus=false;
    v.depth=0;
   }else{
    if(!v.depth){qcall=1;qrows=t-v.lastQ;assert(qrows>0);v.lastQ=t;}
    const PMF proposal(v.depth?pstale:qnow);
    v.x=proposal.draw(fresh);
    val=exp(min(0.,truep.logprob(v.x)-proposal.logprob(v.x)));
    if(gate.u()<val){
     hit=1;v.bonus=true;v.depth=0;v.y=v.x;
    }else{
     PairCorrect c{truep,proposal,v.x};int tries=0;
     v.y=prod?c.product(fix):c.positive(fix,tries);
     for(int k=0;k<H;k++)hamming+=v.x[k]!=v.y[k];
     assert(hamming>0);
     if(policy==0||(policy==1&&v.depth>0))v.depth=0;else ++v.depth;
    }
   }
   cout<<lane<<","<<t<<","<<policy<<","<<prod<<","<<used<<","<<hit<<","<<extra<<","<<terminal<<","<<hamming<<","<<!extra<<","<<(extra?0:(terminal?1:2))<<","<<qcall<<","<<qrows<<","<<val<<"\n";
  }
  if(t%8==7){cout.flush();cerr<<"step="<<t<<endl;}
 }
}
}
int main(){fwd::series();}
