from pathlib import Path
import subprocess
src=Path('information.cc').read_text()
for a,b in [
 ('using Costs=array','static Pair operator*(Pair a,Pair b){return {a.fit*b.fit,a.test*b.test};}\nusing Costs=array'),
 ('double p,double acc){','double p,double acc,double real){'),
 (' Costs warm{},reset{},one{},forget{};', ''' double actual=real*p+(1-real)*(1-p);
 double post[2]={(1-real)*p/(1-actual),real*p/actual};
 Costs warm{},reset{},one{},forget{};'''),
 ('double w=1;double reach[N][N+1]{};','Pair w{1,1};Pair reach[N][N+1]{};'),
 ('reach[i][i]=1;','reach[i][i]={1,1};'),
 ('w*=y?yes:1-yes;','w=w*Pair{y?yes:1-yes,y?actual:1-actual};'),
 ('*posterior[y];','*Pair{posterior[y],post[y]};'),
 ('if(w==0)','if(w.fit==0)'),
 ('p,quality,n','p,quality,real,n'),
 ('for(int i:{0,1,2,3,5})','for(int i:{1,2})'),
 ('for(int point:{0,L/4,L/2,L*3/4})','for(int point:{L/4,L/2,L*3/4})'),
 ('for(double q:{.5,.7,.85,.95,1.})','for(double q:{.7,.85,.95})for(double actual:{.5,.7,.85,.95})'),
 ('solve(early,late,p,q)','solve(early,late,p,q,actual)'),
 ("<<p<<','<<q<<','<<sz","<<p<<','<<q<<','<<actual<<','<<sz")]:
 assert src.count(a)==1,(a,src.count(a));src=src.replace(a,b)
p=Path('work/stress.cc');p.write_text(src)
subprocess.run(['c++','-I.','-std=c++20','-O3',str(p),'-o','work/stress'],check=True)
for stem in ('sage','olmo'):
 with open(stem+'_stress.csv','w') as f:subprocess.run(['work/stress',stem,'256'],check=True,stdout=f)
