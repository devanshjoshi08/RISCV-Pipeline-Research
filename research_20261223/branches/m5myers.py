"""Build a distinct edit-distance service by reusing m5response's matched scheduler."""
from pathlib import Path
import random
s=Path('m5response.cc').read_text()
s='#include <bit>\n'+s
p=s.index('alignas(128) uint16_t tab')
q=s.index('template<int engine,int cut,int mode>')
s=s[:p]+r'''
struct Pattern{
   U match[256]{},mask;int shift;
};
alignas(128) Pattern pat[8];Pool pools[4];
int distance_ref(const string&x,const string&y){
 int d[129]{};
 for(int j=0;j<=int(y.size());j++)d[j]=j;
 for(int i=0;i<int(x.size());i++){
    int old=d[0];d[0]++;
    for(int j=1;j<=int(y.size());j++){
       int t=d[j];d[j]=min({d[j]+1,d[j-1]+1,old+(x[i]!=y[j-1])});old=t;
    }
 }
 return d[y.size()];
}
template<int engine> inline __attribute__((always_inline)) void scan(const Pattern&p,const B*q,unsigned n,U&pos,U&neg,int&score){
 for(unsigned j=0;j<n;j++){
    U eq=p.match[q[j]],x=eq|neg;
    if constexpr(engine==2)eq=x;
    U d=(((eq&pos)+pos)^pos)|eq;
    U a=neg|~(d|pos),b=d&pos;
    if constexpr(engine==0)score+=int((a>>p.shift)&1)-int((b>>p.shift)&1);
    a=2*a+1;
    if constexpr(engine==2)x=d;
    pos=2*b|~(x|a);neg=a&x;
 }
}
template<int engine> int exact(const Pattern&p,const B*q,unsigned n){
 U pos=~U(0),neg=0;int score=p.shift+1;
 scan<engine>(p,q,n,pos,neg,score);
 if constexpr(engine!=0)score=int(n)+popcount(pos&p.mask)-popcount(neg&p.mask);
 return score;
}
void dataset(){
 ifstream f("m5response.corpus"),pfile("m5myers.patterns");assert(f&&pfile);
 string patterns[8];
 for(int j=0;j<8;j++){
    auto&y=patterns[j];auto&p=pat[j];
    assert(getline(pfile,y));assert(y.size()>0&&y.size()<64);
    for(int k=0;k<int(y.size());k++)p.match[B(y[k])]|=U(1)<<k;
    p.shift=int(y.size())-1;p.mask=(U(1)<<y.size())-1;
 }
 for(int g=0;g<4;g++){
    auto&a=pools[g];
    for(int i=0;i<(g?128:512);i++){
       string row;assert(getline(f,row));
       a.lines.push_back({unsigned(a.data.size()),unsigned(row.size())});
       a.data.insert(a.data.end(),row.begin(),row.end());
       for(int j=0;j<8;j++){
          int v=distance_ref(row,patterns[j]);const auto&h=a.lines.back();
          auto*q=a.data.data()+h.pos;
          assert(exact<0>(pat[j],q,h.len)==v&&exact<1>(pat[j],q,h.len)==v&&exact<2>(pat[j],q,h.len)==v);
          a.answers.push_back(v);
       }
    }
 }
}
''' +s[q:]
p=s.index('    auto h=a.lines[');q=s.index('    atomic_ref<U>(*reinterpret_cast<U*>(ptr))')
s=s[:p]+r'''    auto h=a.lines[uint32_t(v)>>3];const auto&p=pat[v&7];
    const B*q=a.data.data()+h.pos;
    U pos=~U(0),neg=0;int score=p.shift+1;
    U ptr=reinterpret_cast<U>(resp);
    if constexpr(mode==0)scan<engine>(p,q,h.len,pos,neg,score);
    else{
       unsigned k=h.len>cut?h.len-cut:0;
       scan<engine>(p,q,k,pos,neg,score);
       U key=pos^rotl(neg,1);
       if constexpr(mode==1)asm volatile(""::"r"(key):"memory");
       else{
          U src=mode==2?v:key;
          asm volatile("eor %x0,%x0,%x1\neor %x0,%x0,%x1":"+&r"(ptr):"r"(src),"r"(key):"memory");
       }
       scan<engine>(p,q+k,h.len-k,pos,neg,score);
    }
    if constexpr(engine!=0)score=int(h.len)+popcount(pos&p.mask)-popcount(neg&p.mask);
    unsigned sum=score;
''' +s[q:]
s=s.replace('12,20,28,36','8,12,16,20').replace('2*M','3*M').replace('g()%pools[k].lines.size()','g()%pools[k].answers.size()').replace('394719','711965')
Path('m5myers.cc').write_text(s)
r=Path('m5response_report.py').read_text().replace('range(2)','range(3)').replace('12,20,28,36','8,12,16,20').replace('if c==20','if c==16').replace('cuts12/20/28/36','cuts8/12/16/20').replace('m5response.csv','m5myers.csv')
Path('m5myers_report.py').write_text(r)
sources=set()
for line in Path('m5corpus.txt').read_text().splitlines():
 if line.startswith('eligible'):break
 sources.update(Path(line.split()[0]).read_bytes().splitlines())
avoid=set(Path('m5response.corpus').read_bytes().splitlines()[:512])
eligible=sorted(row for row in sources-avoid if 18<=len(row)<=62 and row.strip())
patterns=random.Random(215357).sample(eligible,8)
Path('m5myers.patterns').write_bytes(b'\n'.join(patterns)+b'\n')

