from residue_run import *
def create():
 d=ROOT/'temp/residue_check';d.mkdir(exist_ok=True)
 for name in ('residue.hh','residue_case.cc','residue_run.py'):
    s=Path(name).read_text()
    if name=='residue.hh':
       s=s.replace('inline State save(', '#include "residue_taps.hh"\ninline State save(').replace(' File f;std::array', ' File f;Fills pre;Periodic periodic;std::array')
       s=s.replace('f.record(t,F,get,token);','f.record(t,F,get,token);pre.record(t,F,get,token);periodic.record(t,F,token);')
       s=s.replace('assert(f.read(t-age)==check[(t-age)%C]);','assert(f.read(t-age)==check[(t-age)%C]);assert(pre.read(t-age)==check[(t-age)%C]);assert(periodic.read(t-age)==check[(t-age)%C]);')
    if name=='residue_case.cc':
       s=s.replace(' File f;', ' File f;Fills pre;Periodic periodic;')
       s=s.replace('f.record(t,states[t],get,token);','f.record(t,states[t],get,token);pre.record(t,states[t],get,token);periodic.record(t,states[t],token);')
       for arg in ('t','t-age'):
          ref=f'assert(f.read({arg})==states[{arg}]);'
          assert ref in s
          s=s.replace(ref,ref+ref.replace('f.read','pre.read')+ref.replace('f.read','periodic.read'))
       s=s.replace('auto s=f.read(t);','auto s=pre.read(t);')
    if name=='residue_run.py':
       s=s.replace('temp/residue','temp/residue_check').replace("('case','residue_case.cc')","('case',d/'residue_case.cc')").replace("residue_case.csv","residue_check_case.csv").replace("residue_trace.csv","residue_check_trace.csv")
       exec(compile(s,name,'exec'),{'__name__':'__main__'})
       continue
    (d/name).write_text(s)
if __name__=='__main__':create()
