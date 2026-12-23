from pathlib import Path
s=Path('m5myers.cc').read_text()
s=s.replace('void dataset(){','void dataset(bool transfer){').replace('ifstream f("m5response.corpus"),pfile("m5myers.patterns");','ifstream f(transfer?"m5myers_test.corpus":"m5response.corpus"),pfile(transfer?"m5myers_test.patterns":"m5myers.patterns");')
s=s.replace('int main(){\n dataset();mt19937 g(711965);','int main(int argc,char**){\n dataset(argc>1);mt19937 g(argc>1?713181:435656);')
a=s.index('       unsigned k=h.len>cut?')
b=s.index('    }\n    if constexpr(engine!=0)',a)
s=s[:a]+'''       unsigned remain=h.len%cut;
       if constexpr(mode>=2)if(h.len>=cut)remain+=cut;
       for(unsigned i=0;i<h.len-remain;i+=cut){
#pragma clang loop unroll(full)
          for(unsigned j=0;j<cut;j++)scan<engine>(p,q+i+j,1,pos,neg,score);
       }
       q+=h.len-remain;
       if constexpr(mode>=3){
          U key=pos^rotl(neg,1),src=mode==3?v:key;
          asm volatile("eor %x0,%x0,%x1\\neor %x0,%x0,%x1":"+&r"(ptr):"r"(src),"r"(key):"memory");
       }
       if constexpr(mode>=2)if(remain>=cut){
#pragma clang loop unroll(full)
          for(unsigned j=0;j<cut;j++)scan<engine>(p,q+j,1,pos,neg,score);
          q+=cut;remain-=cut;
       }
       scan<engine>(p,q,remain,pos,neg,score);
'''+s[b:]
s=s.replace('8,12,16,20','4,8,16').replace('size(cuts)*3','size(cuts)*4').replace('I%M-1:0)/3','I%M-1:0)/4').replace('(I%M-1)%3','(I%M-1)%4').replace('r-1)%3','r-1)%4').replace('r-1)/3','r-1)/4')
s=s.replace('for(int k=0;k<4;k++)for(int j=0;j<3*M;j++)','for(int k=0;k<1;k++)for(int j=0;j<3*M;j++)')
s=s.replace('t<12;t++','t<20;t++')
Path('m5block.cc').write_text(s)

