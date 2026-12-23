from pathlib import Path
import csv,os,subprocess
def main():
 subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','rank_carry.cc','-o','temp/rank_carry'],check=True)
 ref={r['case']:r for r in csv.DictReader(open('heap_belief.csv'))if r['capacity']=='1'and r['rule']=='post50'}
 with open('rank_carry.csv','w')as f:
    print('case,total,n,ng,miss,fix,harm,saved',file=f)
    for case,row in ref.items():
       binary='temp/ng_site/'+case+'.lag64.csv'
       line=subprocess.check_output(['temp/rank_carry',binary],text=True).strip()
       print(case,line)
       assert line.split(',')[1:]==[row[k] for k in ('n','ng','miss','fix','harm','saved')]
       print(case,line,sep=',',file=f)
if __name__=='__main__':main()
