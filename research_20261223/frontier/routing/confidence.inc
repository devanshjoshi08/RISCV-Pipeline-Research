    string path="../../audit/reject_"+string(D==576?"smol":"qwen")+"_early_2";
    ifstream src(path+".tree",ios::binary),pen(path+".draft",ios::binary);
    auto get=[&](){int a;assert(src.read((char*)&a,4));return a;};
    assert(get()==16&&get()==63&&get()==D&&get()==V);
    vector<F> states;
    auto h=std::move(mid);states.push_back(norm(h,final));
    for(int l=EXIT;l<NL;l++){
       h=layer(l,0,std::move(h));states.push_back(norm(h,final));
    }
    for(float& x:states.back())x=narrow(x);
    cout<<setprecision(15)<<"D,sid,index,id,depth,rank,q,entropy,p,a";
    for(int l=1;l<5;l++)cout<<",full"<<l<<",sparse"<<l;
    for(int i=0;i<16;i++)cout<<",u"<<i;
    cout<<'\n';
    for(int sid=0;sid<16;sid++){
        assert(get()==ctx[sid].first&&get()==ctx[sid].second);
        vector<uint64_t> hash;
        for(int i=0;i<63;i++){
           int u=ids[sid][i];
           assert(get()==(i==0?-1:nodes[nodes[u].parent].local)&&get()==nodes[u].tok);
           uint64_t k;assert(pen.read((char*)&k,8));hash.push_back(k);
           F check(D);
           assert(src.read((char*)check.data(),4*D));assert(memcmp(check.data(),states.back().data()+u*D,D*4)==0);
           assert(pen.read((char*)check.data(),4*D));assert(memcmp(check.data(),states[0].data()+u*D,D*4)==0);
        }
        vector<F> z;
        for(auto& state:states){
           F a;
           for(int i=0;i<31;i++){int u=ids[sid][i];a.insert(a.end(),state.begin()+u*D,state.begin()+(u+1)*D);}
           z.push_back(mul(a,w,31,D,V));
        }
        for(int i=0;i<31;i++){
          int u=ids[sid][i],c=nodes[ids[sid][2*i+1]].tok;
          auto a=z[0].data()+i*V;
          assert(rejection::digest(a,V)==hash[i]);
          auto q=rejection::weights(a,V);
          double Q=rejection::sum(q);
          int rank=1;double H=0;
          for(int j=0;j<V;j++){rank+=a[j]>a[c];H-=q[j]/Q*log(q[j]/Q);}
          vector<int> pick(V);iota(pick.begin(),pick.end(),0);
          partial_sort(pick.begin(),pick.begin()+32,pick.end(),[&](int j,int k){return a[j]>a[k]||(a[j]==a[k]&&j<k);});
          pick.resize(32);pick.push_back(c);
          for(int v=u;v>=0;v=nodes[v].parent)pick.push_back(nodes[v].tok);
          sort(pick.begin(),pick.end());pick.erase(unique(pick.begin(),pick.end()),pick.end());
          double qobs=0;for(int k:pick)qobs+=q[k];
          auto p=rejection::weights(z[5].data()+i*V,V);
          double qa=q[c]/Q,pa=p[c]/rejection::sum(p);
          cout<<D<<','<<sid<<','<<i<<','<<c<<','<<(nodes[u].pos-ctx[sid].second+1)<<','<<rank<<','<<qa<<','<<H<<','<<pa<<','<<min(1.,pa/qa);
          for(int d=1;d<5;d++){
             auto b=rejection::weights(z[d].data()+i*V,V);double total=rejection::sum(b),obs=0;
             for(int k:pick)obs+=b[k];
             cout<<','<<b[c]/total<<','<<qobs/Q*b[c]/obs;
          }
          for(int k=0;k<16;k++)cout<<','<<rejection::uniform(2,sid,i,0,k);
          cout<<'\n';
        }
    }
 }
};
int main(){Tree tr;tr.run(false);}
