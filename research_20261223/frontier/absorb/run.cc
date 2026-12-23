int main(){
 Tree tr;
 ifstream f(D==576?"../absorb/smol.txt":"../absorb/qwen.txt");
 string name;int length;vector<string> names;
 while(f>>name>>length){
   assert(length==Max);
   int p=-1;
   for(int i=0;i<length;i++){int t;assert(f>>t);assert(t>=0&&t<V);p=tr.add(p,t,names.size(),0,false);}
   names.push_back(name);
 }
 assert(names.size()==4);
 F x(tr.nodes.size()*D);
 for(int i=0;i<tr.nodes.size();i++)copy_n(tr.w.begin()+tr.nodes[i].tok*D,D,x.begin()+i*D);
 cout<<"D,layer,seq,len,terms,lanes,noop,heads,zero,row,cert,fp16,i8,seg16,cert16,seg32,cert32,rows16,certrows16,rows32,certrows32\n";
 for(int l=0;l<NL;l++){
   x=tr.layer(l,0,std::move(x));
   for(int i=0;i<names.size();i++)for(int j=0;j<4;j++){
     auto& s=tally[i][j];
     assert(s.terms==G*s.heads);
     cout<<D<<','<<l<<','<<names[i]<<','<<(j+1)*256;
     for(auto a:{s.terms,s.lanes,s.noop,s.heads,s.zero,s.row,s.cert,s.fp16,s.i8,s.seg16,s.cert16,s.seg32,s.cert32,s.rows16,s.certrows16,s.rows32,s.certrows32})cout<<','<<a;
     cout<<'\n';
     s={};
   }
   cout.flush();
 }
}
