from pathlib import Path
import subprocess,sys
d=Path('../../scratch/audit_disruptor')
src=Path('Trial.java').read_text()
src=src.replace('class Trial','class Cursor').replace('  Trial(','  Cursor(').replace('new Trial(','new Cursor(')
src=src.replace('new BusySpinWaitStrategy(),k.stride','new BusySpinWaitStrategy()')
src=src.replace('new int[]{1,17,16}', 'new int[]{1,2,3,4,5}')
old='''          long a=barrier.waitFor(j);
          if(a<j){e++;continue;}'''
new='''          long a;
          if(policy==4||policy==5){
            barrier.checkAlert();
            a=sq.getHighestPublishedSequence(j,Math.min(n-1,j+63));
            if(a<j){
              e++;if(policy==5)Thread.onSpinWait();continue;
            }
          }else{
            a=barrier.waitFor(j);
            if(a<j){
              e++;
              if(policy==2){
                while(!sq.isAvailable(j)){barrier.checkAlert();e++;Thread.onSpinWait();}
              }else if(policy==3){
                Thread.onSpinWait();
              }
              continue;
            }
          }'''
assert src.count(old)==1
src=src.replace(old,new).replace('long e=0,b=0,v=0,j=0;', 'long e=0,b=0,v=0,j=0; final int policy=k.stride;')
(d/'Cursor.java').write_text(src)
if len(sys.argv)<2:
    subprocess.run(['javac','-proc:none','-cp',str(d/'stock'),'-d',str(d/'stock'),str(d/'Cursor.java')],check=True)
