"""Compare freezing the score, epsilon or denoised-state estimate. The first iteration is shared."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
s=Path('infer.cc').read_text().split('int main(')[0]
def sub(old,new):
    global s
    assert s.count(old)==1
    s=s.replace(old,new)
sub('int t=S-1;', 'int t=S-1;double old_eps=1.;')
sub('int m=min(t,job.width);','int m=t==99?0:min(t,job.width);')
sub('State guess=job.eps?step.clean(x[i],prior):anchor;', '''
   State guess=job.eps?step.clean(x[i],prior):anchor;
   if(job.eps>=2)for(int d=0;d<M;d++){
    guess[d]=(x[i][d]-step.eps*step.eps*prior[d]/old_eps)*step.inv;
    if(job.eps==2)guess[d]=clamp(guess[d],-1.,1.);
   }''')
sub('prior=pred[chosen];','prior=pred[chosen];old_eps=steps[t-chosen].eps;')
s+="""
int main(){
 init();Net net;mt19937 order(571);
 printf("id,seed,width,eps,mode,prep_ns,model_ns,verify_ns,total_ns,calls,rows,corrections,backtrack,tries,accepted,sq,hash\\n");
 auto warm=run(net,Job{31,17,0,0,Seq});
 for(int id:{3,7,11,15,19,23,27,31}){
   vector<Job> panel;
   for(int w:{4,8})for(int method:{0,1,2,3})panel.push_back({id,1031+771*id,w,method,Collapse});
   shuffle(panel.begin(),panel.end(),order);
   for(auto j:panel)run(net,j).write(j);
 }
}"""
with TemporaryDirectory(dir='.') as td:
    exe=Path(td)/'held'
    subprocess.run(['c++','-O3','-std=c++20','-ffp-contract=off','-framework','Accelerate','-x','c++','-','-o',str(exe)],input=s,text=True,check=True)
    subprocess.run([str(exe)],check=True)
