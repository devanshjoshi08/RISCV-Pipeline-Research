from pathlib import Path
p=Path(__file__).parent
s=(p/'graph.cc').read_text()
a=s.index('constexpr int lens');b=s.index('constexpr int nl')
s=s[:a]+'''constexpr int lens[]={12,24,36,44,48,56,64,80,96,128};
constexpr int tails[]={-1,16,24,36};
constexpr int policy[]={-5,-4,-3,-2,-1,0,12,16,20,24,28,32,36,40,44,48,56,64,72,80,96,112,128};
constexpr int np=size(policy);
'''+s[b:]
s=s.replace('int trial,layout,fn;', 'int trial,layout,fn,policy;double hit=0,avg=0;')
s=s.replace('        for(int layout=0;layout<2;layout++)','        for(int layout=0;layout<1;layout++)')
s=s.replace('jobs.push_back({int(t),layout,f});','''for(int c:policy){
                if(tails[f%nt]!=-1&&c!=-1&&c!=-2)continue;
                jobs.push_back({int(t),layout,f,c});
            }''')
a=s.index('        I begin=0;U sum=0;Clock::time_point start;')
b=s.index('        j.ns=',a)
s=s[:a]+r'''        I begin=0;U sum=0;Clock::time_point start;
        j.s0=cpu();
        int w=j.policy>=0?j.policy:28;
        int first=0,total=0;
        for(int k=0;k<rounds;k++,seq++){
            if(k==warm){first=total=0;start=Clock::now();}
            U message=((2*seq+1)<<32)|begin;
            reqA.store(message,memory_order_release);
            U word;
            auto ptr=reply[j.layout];
            if(j.policy>=0||j.policy==-2||j.policy==-3){
                U x=begin;
                if(j.policy!=-3)
                    asm volatile("dsb ish\n ldr %0,[%1]":"=r"(x):"r"(req):"memory");
                int count=w;
                if(w>0)asm volatile(
                    "1: mul %0,%0,%2\n mul %0,%0,%2\n"
                    "mul %0,%0,%2\n mul %0,%0,%2\n"
                    "subs %w1,%w1,#1\n b.ne 1b"
                    :"+&r"(x),"+&r"(count):"r"(U(214013)):"cc","memory");
                asm volatile("eor %0,%1,%2\n eor %0,%0,%2":"=&r"(ptr):"r"(ptr),"r"(x):"memory");
            }
            // Resolve all successive reads through the same opaque pointer.
            atomic_ref<U> response(*ptr);
            word=response.load(memory_order_acquire);
            bool hit=(word>>32)==2*seq+2;
            int gap=1;
            while((word>>32)!=2*seq+2){
                if(j.policy==-4)asm volatile("yield":::"memory");
                if(j.policy==-5){
                    int g=gap;gap=min(32,2*g);
                    asm volatile("1: subs %w0,%w0,#1\n b.ne 1b":"+r"(g)::"cc","memory");
                }
                word=response.load(memory_order_acquire);
            }
            first+=hit;total+=w;
            if(j.policy==-2||j.policy==-3)w=clamp(w+(hit?-1:5),1,160);
            sum+=I(word);begin=(I(word)+41)&mask;
        }
        j.hit=double(first)/measure;j.avg=double(total)/measure;
''' +s[b:]
s=s.replace('atomic_ref<U> reqA(*req),ack(*reply[j.layout]);','atomic_ref<U> reqA(*req);')
s=s.replace('steps,tail,ns','steps,tail,policy,hit,avg,ns').replace('%d,%.5f,%u','%d,%d,%.5f,%.5f,%.5f,%u').replace('tails[j.fn%nt],j.ns','tails[j.fn%nt],j.policy,j.hit,j.avg,j.ns')
s=s.replace('constexpr int np=size(policy);','')
(p/'pacer.cc').write_text(s)
