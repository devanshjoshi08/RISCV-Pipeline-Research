from pathlib import Path
import subprocess,sys
d=Path('../../scratch/audit_disruptor')
src=(d/'Cursor.java').read_text().replace('class Cursor','class Probe').replace('  Cursor(','  Probe(')
src=src[:src.index('  void race(')]
src=src.replace('final Sequence gate;', 'final Sequence gate; volatile int progress=0; volatile boolean observed=false;')
src=src.replace('          long a;', '          progress=Math.max(progress,1); long a;')
src=src.replace('while(!sq.isAvailable(j)){barrier','while(!sq.isAvailable(j)){progress=3;barrier')
src=src.replace('if(a<j){','if(a<j){progress=Math.max(progress,2);')
src=src.replace('catch(Exception t)', 'catch(AlertException t){ observed=true;return; }catch(Exception t)')
src+='''
  public static void main(String[] args)throws Exception{
    int passed=0;
    for(int w:new int[]{1,2,3,4,5})for(int phase=0;phase<3;phase++){
      Probe p=new Probe(new Job(1024,0,1,0,w),1000);
      if(phase==1)p.sq.next();
      if(phase==2){
        long x=p.sq.next(),y=p.sq.next(),z=p.sq.next();
        p.payload[0]=99;p.sq.publish(x);p.payload[2]=17;p.sq.publish(z);
      }
      Consumer c=p.new Consumer(0);c.setDaemon(true);c.start();p.ready.await();p.start=true;
      int threshold=phase==0?1:(w==2?3:2);long limit=System.nanoTime()+2000000000L;
      while(c.progress<threshold){
        if(System.nanoTime()>limit)throw new AssertionError(w+" "+phase);
        Thread.onSpinWait();
      }
      if(c.gate.get()!=(phase==2?0:-1))throw new AssertionError();
      p.barrier.alert();c.join(2000);
      if(c.isAlive()||!c.observed)throw new AssertionError();
      p.barrier.clearAlert();
      if(p.barrier.isAlerted())throw new AssertionError();
      passed++;
    }
    System.out.println("alert checks "+passed);
  }
}
'''
(d/'Probe.java').write_text(src)
if len(sys.argv)<2:
    subprocess.run(['javac','-proc:none','-cp',str(d/'stock'),'-d',str(d/'stock'),str(d/'Probe.java')],check=True)
    subprocess.run(['java','-cp',str(d/'stock'),'Probe'],check=True)
