#include "blind.hh"
using namespace blind;
void write(Bytes& y,U x,U n){for(U k=0;k<n;k++)y.push_back(x>>(8*k));}
U read(const Bytes& y,U& p,U n){U x=0;for(U k=0;k<n;k++)x|=U(y.at(p++))<<(8*k);return x;}
struct Slot{
 Summary st;
 Bytes a;
 U output=0,gap=0,ncmd=0,margin=0,tail=0;
 void prepare(Block b,const Bytes& raw,U width){
  auto lit=[&](U n){const auto first=raw.begin()+b.start+output;a.insert(a.end(),first,first+n);output+=n;};
  ncmd=b.last-b.first;
  for(U i=b.first;i<b.last;i+=width){
   U n=min(width,b.last-i);Bytes ext;
   for(U j=i;j<i+n;j++){
    auto [l,m,d,c]=op[j];U z=st.consume(c,c?0:d).name();
    write(a,min(z,2097151u)|(min(l,31u)<<21)|(min(m-3,63u)<<26),4);
    if(z>=2097151)write(ext,z,4);
    if(l>=31)write(ext,l,3);
    if(m>=66)write(ext,m,3);
   }
   a.insert(a.end(),ext.begin(),ext.end());
   for(U j=i;j<i+n;j++){
    lit(op[j].literal);output+=op[j].match;
    if(output>a.size())gap=max(gap,output-U(a.size()));
   }
  }
  tail=b.stop-b.start-output;lit(tail);
  assert(gap+a.size()>=output);
  margin=gap+U(a.size())-output;
 }
 void expand(Bytes& prev,U start,array<U,3>& rep,U width){
  U C=U(a.size()),p=0,y=0;
  // Fix local output byte zero at physical address C in a ring with
  // circumference C+gap. Encoded bytes occupy physical [0,C).
  a.resize(C+gap);
  auto address=[&](U i){return (C+i)%a.size();};
  for(U i=0;i<ncmd;i+=width){
   U n=min(width,ncmd-i);
   U header[32],l[32],m[32],d[32];assert(n<=32);
   for(U j=0;j<n;j++)header[j]=read(a,p,4);
   for(U j=0;j<n;j++){
    U z=header[j]&2097151;
    l[j]=(header[j]>>21)&31;m[j]=(header[j]>>26)+3;
    if(z==2097151)z=read(a,p,4);
    if(l[j]==31)l[j]=read(a,p,3);
    if(m[j]==66)m[j]=read(a,p,3);
    d[j]=resolve(z,rep);
   }
   for(U j=0;j<n;j++){
    for(U h=0;h<l[j];h++){
     assert(y<=p+gap);unsigned char v=a[p++];a[address(y++)]=v;
    }
    assert(y+m[j]<=p+gap&&d[j]<=start+y&&d[j]>0);
    for(U h=0;h<m[j];h++){
     unsigned char v=d[j]<=y?a[address(y-d[j])]:prev[start+y-d[j]];
     a[address(y++)]=v;
    }
   }
  }
  for(U h=0;h<tail;h++){
   assert(y<=p+gap);unsigned char v=a[p++];a[address(y++)]=v;
  }
  assert(p==C&&y==output);
  for(U h=0;h<output;h++)prev[start+h]=a[address(h)];
  rep=st.bind(rep);
 }
};
#ifndef USE_STRIP
int main(int argc,char**argv){
 assert(argc==4);auto x=stdin_data(U(atoi(argv[3]))<<20);int lv=atoi(argv[2]);
 Frame f(x,lv);Census c;c.inspect(x);
 for(U width:{1,8}){
  U pos=0,peak=0,peakx=0;U64 stream=0,guard=0;
  Bytes y(x.size());array<U,3> r={1,4,8};
  for(U j=0;j<blocks.size();j+=8){
   U n=min(8u,U(blocks.size())-j);
   vector<Slot> state(n);
   for(U u=n;u>0;u--)state[u-1].prepare(blocks[j+u-1],x,width);
   for(auto& s:state){
    stream+=s.a.size();guard+=s.margin;peak=max(peak,s.margin);
    if(s.output+s.margin>131072)peakx=max(peakx,s.output+s.margin-131072);
    s.expand(y,pos,r,width);pos+=s.output;
   }
  }
  assert(y==x&&pos==x.size());
  cout<<argv[1]<<","<<lv<<","<<x.size()<<","<<f.compressed.size()<<","<<blocks.size()<<","<<op.size()<<","<<width<<","<<stream<<","<<guard<<","<<peak<<","<<peakx<<"\n";
 }
}
#endif
