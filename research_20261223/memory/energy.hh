#pragma once
// Min-overlap inequality for a fixed job's timing window.
// See https://albanderrien.fr/files/2013_CPDP_AlbanDerrien_Characterization.pdf
struct Job {
   int release,latest,duration;
   int overlap(int a,int w)const{
      return max(0,min({duration,w,release+duration-a,a+w-latest}));
   }
};
struct Peak {int length=0,time=0;long long energy=0;};
static Peak fixed_window(const vector<Job>& jobs,int w){
   // f(a)=max(0,min(h,a-left,right-a)); four slope changes per job.
   vector<pair<int,int>> changes;changes.reserve(4*jobs.size());
   for(auto& j:jobs){
       int left=j.latest-w,right=j.release+j.duration;
       int h=min({j.duration,w,(right-left)/2});
       if(h<=0)continue;
       changes.emplace_back(left,1);changes.emplace_back(left+h,-1);
       changes.emplace_back(right-h,-1);changes.emplace_back(right,1);
   }
   sort(changes.begin(),changes.end());
   Peak p{w,0,0};int last=0,delta=0;
   long long height=0;
   for(auto [t,d]:changes){
      height+=(long long)delta*(t-last);delta+=d;last=t;
      if(height>p.energy){p.energy=height;p.time=t;}
   }
   assert(!height&&!delta);
   long long direct=0;for(auto& j:jobs)direct+=j.overlap(p.time,w);
   assert(direct==p.energy);
   return p;
}
static Peak bound(const vector<Job>& jobs,int unit){
    Peak p=fixed_window(jobs,1);assert(p.energy==unit);
    for(int w:{4,16,32,64,128,192,256,384,512,768,1024,2048,4096,8192}){
        Peak a=fixed_window(jobs,w);
        if(a.energy*p.length>p.energy*a.length)p=a;
    }
    return p;
}
