 auto h=tr.norm(x,tr.final);roundBF(h);
 F ref(h.size());
 if(!abits){
    ofstream out(prefix()+".bin",ios::binary);out.write((char*)h.data(),h.size()*4);ref=h;
 }else{
    ifstream file(prefix()+".bin",ios::binary);assert(file.read((char*)ref.data(),h.size()*4));
 }
 auto evaluate=[&](int start){
    F table(h.begin()+start*D,h.begin()+(start+L)*D);
    auto y=mul(table,tr.w,L,D,V);
    F old(ref.begin()+start*D,ref.begin()+(start+L)*D);
    auto z=mul(old,tr.w,L,D,V);
    int match=0;double loss=0,cos=0;
    for(int j=0;j<L;j++){
       double xy=0,xn=0,yn=0;for(int k=0;k<D;k++){
          double p=table[j*D+k],q=old[j*D+k];xy+=p*q;xn+=p*p;yn+=q*q;
       }
       cos+=xy/sqrt(xn*yn);
       auto* u=y.data()+j*V;auto* v=z.data()+j*V;
       auto mx=max_element(u,u+V);auto my=max_element(v,v+V);
       match+=(mx-u)==(my-v);
       if(j+1<L){
          double sum=0;for(int k=0;k<V;k++)sum+=exp(double(u[k])-*mx);
          loss+=log(sum)+*mx-u[tr.nodes[start+j+1].tok];
       }
    }
    cerr<<D<<','<<wbits<<','<<abits<<','<<L<<','<<match<<','<<loss/(L-1)<<','<<cos/L<<'\n';
 };
 evaluate(a);
