import com.lmax.disruptor.*;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Random;
import java.util.concurrent.CountDownLatch;
public final class Trial {
  record Job(int size,int p,int c,int depth,int stride) {}
  final Job k;
  final int n, mask;
  final MultiProducerSequencer sq;
  final Sequence[] gates;
  final SequenceBarrier barrier;
  final long[] payload;
  final CountDownLatch ready;
  volatile boolean start;
  Trial(Job k, int n) {
    this.k=k; this.n=n; this.mask=k.size-1;
    sq=new MultiProducerSequencer(k.size,new BusySpinWaitStrategy(),k.stride);
    payload=new long[k.size];
    gates=new Sequence[k.c];
    for(int i=0;i<gates.length;i++) gates[i]=new Sequence();
    sq.addGatingSequences(gates);
    barrier=sq.newBarrier();
    ready=new CountDownLatch(k.p+k.c);
  }
  static long work(long x,int d) {
    long y=x^0x137a2701e9275d35L;
    for(int j=0;j<d;j++) {
      y^=y>>>28;
      y*=0x7e67e8ac638b65cfL;
    }
    return y;
  }
  void go() {
    ready.countDown();
    while(!start) Thread.onSpinWait();
  }
  class Publisher extends Thread {
    long finish;
    long sum;
    public void run(){
      int d=k.depth, r=n/k.p;
      long z=0;
      go();
      for(int i=0;i<r;i++) {
        long slot=sq.next();
        long y=work(slot,d);
        payload[(int)slot&mask]=y;
        sq.publish(slot);
        z+=y;
      }
      finish=System.nanoTime();
      sum=z;
    }
  }
  class Consumer extends Thread {
    final Sequence gate;
    long batches,empty,sum,finish;
    Consumer(int i){gate=gates[i];}
    public void run(){
      long e=0,b=0,v=0,j=0;
      go();
      try {
        while(j<n) {
          long a=barrier.waitFor(j);
          if(a<j){e++;continue;}
          do{v+=payload[(int)(j++)&mask];}while(j<=a);
          gate.set(a);
          b++;
        }
      } catch(Exception t){throw new IllegalStateException(t);}
      finish=System.nanoTime(); batches=b;empty=e;sum=v;
    }
  }
  void race(int seed,int rep) throws InterruptedException {
    Publisher[] p=new Publisher[k.p];
    Consumer[] c=new Consumer[k.c];
    for(int i=0;i<k.c;i++){c[i]=new Consumer(i);c[i].start();}
    for(int i=0;i<k.p;i++){p[i]=new Publisher();p[i].start();}
    ready.await();
    long begin=System.nanoTime(); start=true;
    long done=0,sum=0,batch=0,empty=0;
    for(var t:p){t.join();sum+=t.sum;done=Math.max(done,t.finish);}
    for(var t:c){
      t.join(); if(t.sum!=sum||t.gate.get()!=n-1)throw new AssertionError();
      batch+=t.batches;empty+=t.empty;done=Math.max(done,t.finish);
    }
    if(sq.getCursor()!=n-1||sq.remainingCapacity()!=k.size)throw new AssertionError();
    System.out.println(seed+","+rep+","+k.size+","+k.p+","+k.c+","+k.depth+","+k.stride+","+n+","+(done-begin)+","+batch+","+empty+","+sum);
  }
  public static void main(String[] args) throws InterruptedException {
    int seed=Integer.parseInt(args[0]), reps=Integer.parseInt(args[1]), n=Integer.parseInt(args[2]);
    Random rnd=new Random(seed);
    var list=new ArrayList<Job>();
    for(int s:new int[]{1024,8192})for(int p:new int[]{1,2})for(int c:new int[]{1,2})
      for(int d:new int[]{0,48})for(int step:new int[]{1,17,16})
        list.add(new Job(s,p,c,d,step));
    System.out.println("seed,rep,size,p,c,d,step,n,ns,batches,empty,sum");
    for(int rep=-2;rep<reps;rep++){
      Collections.shuffle(list,rnd);
      for(var key:list)new Trial(key,rep<0?Math.min(n,131072):n).race(seed,rep);
    }
  }
}
