from pathlib import Path
s=Path('m5_freq.cc').read_text().replace('Counts stats[2]{};', '''Counts stats[2]{};
 struct Info{U a;int size,cls;};std::vector<Info> info(n+1);
''')
s=s.replace('for(int k=0;k<a.nout;k++)last[a.out[k]]=i;', '''int cls=-1;
    if(a.kind==2&&a.size==8&&a.nin==2+a.offset)cls=a.in[1+a.offset]>=32&&a.in[1+a.offset]<64;
    if(a.kind==1&&a.size==8&&a.nout==1)cls=a.out[0]>=32&&a.out[0]<64;
    info[i]={ld,read,cls};
    for(int k=0;k<a.nout;k++)last[a.out[k]]=i;''')
s=s.replace('t.ex8++;t.ex8late+=gap>3;', '''if(!intel&&k==1&&far->all<=issue){
       int intervening=0,before=0,sameclass=0;
       for(int q=far->id+1;q<i;q++){
         auto&ev=info[q];
         if(ev.size&&ev.a<ld+8&&ld<ev.a+ev.size){
           intervening++;before+=q<near->id;sameclass+=q<near->id&&ev.cls==info[i].cls;
         }
       }
       std::cout<<"hit,"<<argv[2]<<','<<std::hex<<g.recs[far->id].pc<<','<<g.recs[near->id].pc<<','<<r.pc<<std::dec;
       for(int z:{i-far->id,i-near->id,gap,info[far->id].cls,info[near->id].cls,info[i].cls,intervening,before,sameclass})std::cout<<','<<z;
       std::cout<<'\\n';
     }
     t.ex8++;t.ex8late+=gap>3;''')
Path('m5_armscope.cc').write_text(s)
s=Path('m5_freq.py').read_text().replace('m5_freq','m5_armscope').replace(",('spec26_prefix.csv','spec26')","")
exec(s)
