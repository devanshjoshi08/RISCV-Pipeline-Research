from pathlib import Path
p=Path(__file__).parent
s=(p/'stream.cc').read_text()
s=s.replace('constexpr int delay[]={0,96,192,272,336,400,464,528,608,704,832,992,1216};','''constexpr int delay[]={0};
extern "C" int64_t claim_frame(const Byte*,size_t,Supplier);''')
s=s.replace('int t,stream,length,work,side,d,offset;', 'int t,stream,length,work,side,d,offset,write,extra;')
s=s.replace('b[6]=seq*89;', 'b[6]=0;')
s=s.replace('c->last=combine(buf,get_reserved(h));','''U extra;
    asm volatile("ldr %0,[%1]":"=r"(extra):"r"(buf+c->pick):"memory");
    c->last=combine(buf,get_reserved(h))+extra;''')
a=s.index('        for(int stream:');b=s.index('        shuffle(jobs',a)
s=s[:a]+'''        for(int stream:{0,1})for(int work:{0,1})for(int off=0;off<8;off++)
        for(int wr:{-1,48,64})for(int rd:{48,64,88})
            jobs.push_back({int(t),stream,96,work,0,0,int((seed+t*17)%48)*256+32*off,wr,rd});
'''+s[b:]
s=s.replace('Context c;c.pick=z.side;','Context c;c.pick=id?z.side:z.extra;')
s=s.replace('int64_t pos=offer_frame((const Byte*)b,z.length,f,nullptr);','int64_t pos=z.write<0?offer_frame((const Byte*)b,z.length,f,nullptr):claim_frame((const Byte*)b,z.write,f);')
s=s.replace('thread a(reader,0),c(reader,1);','thread a(reader,0);').replace('for(int k:{0,16})','for(int k:{0})').replace('a.join();c.join();','a.join();')
s=s.replace('trial,stream,payload,work,side,delay','trial,stream,payload,work,writer,reader').replace('z.work,z.side,delay[z.d]', 'z.work,z.write,z.extra')
(p/'claim.cc').write_text(s)
