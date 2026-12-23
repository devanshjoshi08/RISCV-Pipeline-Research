#pragma once
struct Ev {
    u32 start,end,ea,exit,ready;
    u64 old,now;
    bool store,roi;
};
static std::vector<Ev> events;
// At release allow a short value or index into a dictionary with one
// reference per in-flight entry. No eviction until all references expire.
static void summarize(const char* label,u64 live){
    std::stable_sort(events.begin(),events.end(),
                     [](const Ev& a,const Ev& b){return a.start<b.start;});
    for(int k:{1,4,8,16}) {
        u64 short16=0,extra=0,left=0,sq=0,self=0,ea=0,eligible=0,after=0;
        u64 refs=0,fills=0,over=0,maxbus=0,demand=0;
        u64 high[16]{};u32 last[16]{},prev=0;
        for(const auto& v:events){
            if(v.old<=65535 || v.old>=~u64(32767)){
                if(v.roi) short16+=v.end-v.start;
                continue;
            }
            int hit=-1,free=-1;
            for(int h=0;h<k;h++){
                if(last[h]>v.start&&high[h]==(v.old>>16)) {hit=h;break;}
                if(last[h]<=v.start)free=h;
            }
            if(v.roi){
                if(prev!=v.start)demand=0;
                maxbus=max(maxbus,++demand);
                prev=v.start;
                if(hit<0&&free<0)over++;else if(hit>=0)refs++;else fills++;
            }
            int slot=hit>=0?hit:free;
            if(slot>=0){
                high[slot]=v.old>>16;
                last[slot]=max(last[slot],v.end);
            }
            if(!v.roi)continue;
            eligible+=v.end-v.start;
            const bool ea_live=v.ea<v.exit&&v.ea<v.end;
            const u64 avail=ea_live?v.end-v.ea:0;
            ea+=avail;
            if(v.store)sq+=avail;
            const bool same=(v.old>>16)==(v.now>>16);
            u32 t=max(v.start,v.ready);
            if(same && t<v.end)self+=v.end-t;
            if(slot>=0)extra+=v.end-v.start;
            else {
                left+=avail;
                if(same && t<v.end)after+=v.end-t;
            }
        }
        std::cout<<label<<','<<k<<','<<live<<','<<short16<<','<<eligible<<','
            <<extra<<','<<ea<<','<<sq<<','<<left<<','<<self<<','<<after<<','
            <<refs<<','<<fills<<','<<over<<','<<maxbus<<'\n';
    }
}
