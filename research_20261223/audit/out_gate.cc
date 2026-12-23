#include <Accelerate/Accelerate.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using W=uint64_t;
using F=vector<float>;
int V,D,N;
float exact16(float f){
 auto z=bit_cast<uint32_t>(f);assert(isfinite(f));
 z=(z+32767+((z>>16)&1))&0xffff0000U;
 return bit_cast<float>(z);
}
float up(double d){
 assert(d>=0&&d<65504);d*=1+1e-12;
 _Float16 y=static_cast<_Float16>(d);
 if(double(y)<d)y=bit_cast<_Float16>(uint16_t(bit_cast<uint16_t>(y)+1));
 assert(double(y)>=d&&isfinite(float(y)));return y;
}
double sq(double d){return d*d;}
float gumbel(W counter){
 W r=counter+0x9e3779b97f4a7c15ULL;
 r=(r^(r>>30))*0xbf58476d1ce4e5b9ULL;
 r=(r^(r>>27))*0x94d049bb133111ebULL;
 r^=r>>31;
 return -log(-log((double(r>>12)+0.5)*0x1p-52));
}
int code(float x,float step,int radius){
 if(step==0)return -radius;
 return max(-radius,min(radius,2*int(floor(0.5*double(x)/step))+1));
}
float fit(const float*a,int len,int bits,bool refine){
 float top=0;for(int i=0;i<len;i++)top=max(top,abs(a[i]));
 int limit=(1<<bits)-1;
 float best=exact16(top/limit);
 if(!best||!refine)return best;
 double error=INFINITY;
 for(float seed:{1.f,0.8f}){
    float s=exact16(seed*top/limit);
    for(int iter=0;iter<3;iter++){
       double xy=0,e=0;int yy=0;
       for(int i=0;i<len;i++){
          int q=code(a[i],s,limit);
          xy+=double(a[i])*q;yy+=q*q;e+=sq(double(a[i])-q*s);
       }
       if(e<error){best=s;error=e;}
       float next=exact16(xy/yy);
       if(s==next)break;
       s=next;
    }
 }
 return best;
}
struct Data{
 vector<string> label;
 vector<int> length,origin,seq,pos;
 vector<uint16_t> w;
 F h,dense,noise;
 float get(int k,int j)const{return bit_cast<float>(uint32_t(w[k*D+j])<<16);}
 void mul(const F&x,const F&weight,int row,int count,F&out){
   cblas_sgemm(CblasRowMajor,CblasNoTrans,CblasTrans,N,count,D,1,x.data(),D,weight.data(),D,0,out.data()+row,V);
 }
 Data(char **args){
   D=atoi(args[1]);V=atoi(args[2]);
   ifstream f(args[3]);int n;string s;
   while(f>>s>>n){
     origin.push_back(seq.size());length.push_back(n);label.push_back(s);
     for(int i=0;i<n;i++){int id;assert(f>>id);seq.push_back(label.size()-1);pos.push_back(i);}
   }
   N=seq.size();assert(label.size()==8&&N>0);
   ifstream hfile(args[4],ios::binary);h.resize(N*D);assert(hfile.read((char*)h.data(),h.size()*4));
   for(auto&v:h)v=exact16(v);
   ifstream table(args[5],ios::binary);table.seekg(stoull(args[6]));w.resize(V*D);assert(table.read((char*)w.data(),w.size()*2));
   dense.resize(N*V);noise.resize(N*V);
   for(int i=0;i<N*V;i++)noise[i]=gumbel(i);
   F tmp(1024*D);
   for(int offset=0;offset<V;offset+=1024){
      int rows=min(1024,V-offset);
      for(int k=0;k<rows;k++)for(int j=0;j<D;j++)tmp[k*D+j]=get(offset+k,j);
      mul(h,tmp,offset,rows,dense);
   }
 }
 float sparse(int i,int r)const{
    float z=0;for(int j=0;j<D;j++)z+=h[i*D+j]*get(r,j);
    return z;
 }
};
struct Scheme{
 string name;
 int hot,bits;
 bool split,fitScale,weighted;
 int base()const{return ((D-hot)*bits+7)/8+hot*2+((D-hot+63)/64)*2+(split?6:4);}
 int tail()const{return split?((D-hot+63)/64)*32:0;}
};
struct Pilot{
 Data&d;
 Scheme a;
 int fold;
 vector<int> hot,cold;
 F factor,scaled,coarse,high,rlo,rhi,pad,allnorm,coldnorm;
 double tight=0,tight2=0;
 Pilot(Data&d_,Scheme scheme,int f):d(d_),a(scheme),fold(f){
   vector<double> energy(D);
   for(int i=0;i<N;i++)if(d.pos[i]&&(d.seq[i]&1)!=fold)
     for(int j=0;j<D;j++)energy[j]+=sq(d.h[i*D+j]);
   vector<int> id(D);iota(id.begin(),id.end(),0);
   stable_sort(id.begin(),id.end(),[&](int i,int j){return energy[i]>energy[j];});
   hot.assign(id.begin(),id.begin()+a.hot);cold.assign(id.begin()+a.hot,id.end());
   factor.assign(D,1);
   if(a.weighted){
      double middle=energy[id[D/2]];assert(middle>0);
      for(int j=0;j<D;j++)factor[j]=ldexpf(1.f,clamp(int(round(.25*log2(max(energy[j]/middle,1e-8)))),-8,8));
      sort(cold.begin(),cold.end(),[&](int i,int j){return factor[i]==factor[j]?i<j:factor[i]>factor[j];});
   }else sort(cold.begin(),cold.end());
   scaled=d.h;allnorm.resize(N);coldnorm.resize(N);
   for(int i=0;i<N;i++){
      double s=0,u=0;
      for(int j=0;j<D;j++){scaled[i*D+j]/=factor[j];s+=sq(scaled[i*D+j]);}
      for(int j:cold)u+=sq(scaled[i*D+j]);
      allnorm[i]=up(sqrt(s));coldnorm[i]=up(sqrt(u));
   }
   coarse.resize(N*V);if(a.split)high.resize(N*V);
   rlo.resize(V);rhi.resize(V);pad.resize(V);
   F block(1024*D),low(a.split?1024*D:0);
   for(int off=0;off<V;off+=1024){
      int rows=min(V-off,1024);
      for(int k=0;k<rows;k++){
        int row=off+k;
        double orig=0,base=0,tail=0,err=0,err2=0;
        for(int j:hot){float w=d.get(row,j);block[k*D+j]=w;orig+=sq(w);base+=sq(w);}
        for(int b=0;b<int(cold.size());b+=64){
           int count=min(64,int(cold.size())-b);float x[64];
           for(int m=0;m<count;m++){int j=cold[b+m];x[m]=d.get(row,j)*factor[j];}
           int bits=a.split?8:a.bits;
           float s=fit(x,count,bits,a.fitScale);
           for(int m=0;m<count;m++){
              int j=cold[b+m];
              int q=code(x[m],s,(1<<bits)-1);
              int fine=a.split?(((q+255)&31)-15):0;
              int coarseCode=q-fine;
              assert(!a.split||((coarseCode+240)%32==0&&fine>=-15&&fine<=15));
              float main=coarseCode*s,lsb=fine*s;
              block[k*D+j]=main;if(a.split)low[k*D+j]=lsb;
              orig+=sq(x[m]);base+=sq(main);tail+=sq(lsb);
              err+=sq(double(x[m])-main);err2+=sq(double(x[m])-main-lsb);
           }
        }
        rlo[row]=up(sqrt(err));rhi[row]=up(sqrt(err2));
        double beta=(D+4)*0x1p-24;
        pad[row]=up(beta/(1.-beta)*(sqrt(orig)+sqrt(base)+sqrt(tail))*(1.+1e-10));
      }
      d.mul(scaled,block,off,rows,coarse);
      if(a.split)d.mul(scaled,low,off,rows,high);
   }
   if(a.split)for(int j=0;j<N*V;j++)high[j]+=coarse[j];
 }
 double bound(int i,int r,int stage)const{
   return (double(coldnorm[i])*(stage?rhi[r]:rlo[r])+double(allnorm[i])*pad[r])*(1.+1e-12)+1e-12;
 }
 void price(int sampling,const vector<int>&tokens,const vector<vector<unsigned char>>&uses){
    int b=int(tokens.size());assert(b==1||b==4);
    for(int tile:{1,16}){
        int tail=0,full=0,end=0,lines=0;
        for(int k=0;k<V;k+=tile){
           int mask=0;
           for(int i:tokens)for(int j=k;j<k+tile;j++)mask|=uses[i][j];
           if(mask&2)full+=tile;
           if(mask&1){
              tail+=tile;
              int next=((k+tile)*a.tail()+127)/128;
              lines+=next-max(end,k*a.tail()/128);
              end=next;
           }
        }
        int metadata=(a.weighted?3*D:2*a.hot);
        double main=double(a.base())*V+metadata;
        double raw=double(a.base())*V+double(tail)*a.tail()+double(full)*D*2;
        double wire=main+lines*128.+double(full)*D*2;
        double scale=8./(V*D);
        cout<<a.name<<','<<sampling<<','<<fold<<','<<b<<','<<tile<<','<<d.label[d.seq[tokens[0]]]<<','<<d.pos[tokens[0]]<<','<<a.base()<<','<<a.tail()<<','<<tail<<','<<full<<','<<raw*scale<<','<<wire*scale<<','<<(wire+8.*V*b)*scale<<','<<(main+double(a.tail()+2*D)*V)*scale<<'\n';
    }
 }
 void run(){
    int checked=0;double u=0,v=0;
    for(int i=0;i<N;i++)if(d.pos[i]&&(d.seq[i]&1)==fold){
      ++checked;
      for(int r=0;r<V;r++){
        int j=i*V+r;
        u=max(u,abs(double(d.dense[j])-coarse[j])/bound(i,r,0));
        if(a.split)v=max(v,abs(double(d.dense[j])-high[j])/bound(i,r,1));
      }
    }
    assert(u<=1&&v<=1);
    for(int sampling:{0,1}){
      vector<vector<unsigned char>> uses(N);
      int corrections=0,wrong=0,shift=0,checked_rows=0,inequality=0;
      double delta=0;
      for(int i=0;i<N;i++)if(d.pos[i]&&(d.seq[i]&1)==fold){
        int candidate=0,winner=0;auto&mask=uses[i];mask.assign(V,0);
        auto score=[&](const F&v,int k)->double{return double(v[i*V+k])+(sampling?double(d.noise[i*V+k]):0.);};
        for(int k=1;k<V;k++){
            if(score(coarse,k)>score(coarse,candidate))candidate=k;
            if(score(d.dense,k)>score(d.dense,winner))winner=k;
        }
        corrections+=candidate!=winner;
        double threshold=score(d.dense,candidate);
        auto sparse=[&](int k){return double(d.sparse(i,k))+(sampling?double(d.noise[i*V+k]):0.);};
        double initial=a.split?sparse(candidate):threshold;
        mask[candidate]=2;
        int alternate=candidate;double leading=initial;
        for(int k=0;k<V;k++){
           if(k==candidate)continue;
           double d0=score(coarse,k)+bound(i,k,0);
           if(d0<min(threshold,initial))continue;
           double bound2=a.split?score(high,k)+bound(i,k,1):d0;
           if(d0>=threshold){
              if(a.split)mask[k]|=1;
              if(bound2>=threshold)mask[k]|=2;
           }
           if(a.split&&d0>=initial&&bound2>=initial){
              double x=sparse(k);++checked_rows;shift+=x!=score(d.dense,k);
              delta=max(delta,abs(x-score(d.dense,k)));
              if(x>leading||(x==leading&&k<alternate)){leading=x;alternate=k;}
           }
        }
        if(a.split){
            wrong+=alternate!=winner;
            ++checked_rows;shift+=initial!=threshold;delta=max(delta,abs(initial-threshold));
            inequality+=!(mask[alternate]&2);
        }
        assert(mask[winner]&2);
        price(sampling,{i},uses);
      }
      int len=INT_MAX;
      for(int s=fold;s<int(d.label.size());s+=2)len=min(len,d.length[s]);
      for(int p=1;p<len;p++){
         vector<int> batch;
         for(int s=fold;s<int(d.label.size());s+=2)batch.push_back(d.origin[s]+p);
         price(sampling,batch,uses);
      }
      cout.flush();
      cerr<<a.name<<','<<sampling<<','<<fold<<','<<checked<<','<<corrections<<','<<u<<','<<v<<','<<checked_rows<<','<<shift<<','<<delta<<','<<wrong<<','<<inequality<<'\n';
    }
 }
};
int main(int argc,char**argv){
 assert(argc==8);Data d(argv);
 int lite=atoi(argv[7]);
 cout.precision(10);
 cout<<"scheme,T,fold,batch,tile,series,pos,base,extra,nextra,nexact,ideal,wire,spill,resident\n";
 cerr<<"scheme,T,fold,held,wrong_first,ratio1,ratio2,sparse_rows,sparse_diff,absmax,sparse_winner_diff,sparse_outside\n";
 vector<Scheme> models{
    {"act16g64b4plus",16,4,true,false,false},
    {"act32g64b4plus",32,4,true,false,false},
    {"act16g64b4",16,4,false,false,false},
    {"act16g64b5",16,5,false,false,false},
    {"fit16g64b4",16,4,false,true,false},
    {"power0g64b4",0,4,false,true,true},
    {"fit0g64b4",0,4,false,true,false}
 };
 for(auto &a:models){
    if(lite==1&&a.name=="fit0g64b4")continue;
    if(lite==2&&!a.split)continue;
    for(int f=0;f<2;f++){Pilot p(d,a,f);p.run();}
 }
}
