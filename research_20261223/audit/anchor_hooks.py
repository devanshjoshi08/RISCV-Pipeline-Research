from cbp_probe import HERE,replace_one as sub
def patch(file):
    s=file.read_text()
    for before,after in [
       (' unsigned kind=0,r1=0,r2=0;', ' unsigned kind=0,r1=0,r2=0;\n U px=0,py=0,mx=0,my=0,tx=0,ty=0;'),
       (' Delta delta{};\n};',' Delta delta{};\n U pc=0,macro=0,when=0;\n};'),
       ('pc,2,unsigned(s[0]),unsigned(s[1])};','pc,2,unsigned(s[0]),unsigned(s[1]),a.pc,b.pc,a.macro,b.macro,a.when,b.when};'),
       ('inline void fetch(U seq,unsigned piece,U pc,U cycle){',(HERE/'anchor_hooks.h').read_text()+'\ninline void fetch(U seq,unsigned piece,U pc,U cycle){\n current=cycle;'),
       ('q.d=std::make_shared<Cell>();ren[dreg]=q.d;', 'q.d=std::make_shared<Cell>();q.d->pc=q.pc;q.d->macro=q.macro;ren[dreg]=q.d;'),
       (' known_alt=idiom=false;', ' known_alt=idiom=false;at_query(q,r.h[EXEC]);'),
       ('*q.d={true,*e.dst_reg_value,result};', '*q.d={true,*e.dst_reg_value,result,q.pc,q.macro,cycle};'),
       ('q.observed=result;note(q,EXEC,cycle,e.taken.value(),result);', 'q.observed=result;note(q,EXEC,cycle,e.taken.value(),result);labeled(q,cycle,e.taken.value(),result);'),
       ('arch[r]={true,*e.dst_reg_value,result};','arch[r]={true,*e.dst_reg_value,result,q.pc,q.macro,cycle};')
    ]:s=sub(s,before,after)
    file.write_text(s)
