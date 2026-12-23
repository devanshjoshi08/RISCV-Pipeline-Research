"""Score the direct impact of corrections before future scheduler feedback."""
from cbp_probe import replace_one as sub
extra=['roi_only','warm_fingerprint','warm_changes','roi_changes','first_changed','direct_gap_saved','direct_gap_lost','longest_direct']
def patch(p):
    s=p.read_text()
    s=sub(s,'if(live>0&&live<=NUM','if((!roi_only||macro>400000)&&live>0&&live<=NUM')
    s=sub(s,'inline bool predict(U seq,U pc,bool base){',r'''inline U roi_only=opt("ROI_ONLY"),warm_changes=0,roi_changes=0,first_changed=0;
inline U warm_fingerprint=0,direct_gap_saved=0,direct_gap_lost=0,longest_direct=0;
inline bool this_actual=false,this_issued=false;
inline FILE* stream(){
 static FILE* f=[](){
   const char* path=std::getenv("DBRANCHES");if(!path)return (FILE*)nullptr;
   auto* out=std::fopen(path,"wb");if(!out)std::abort();
   return out;
 }();
 return f;
}
inline void measure(U seq,U next,U done,bool miss){
 auto &q=get(seq);if(!q.conditional)return;
 if((this_actual!=this_issued)!=miss)std::abort();
 if(q.macro<=400000){
    for(auto v:{q.pc,q.macro,now,done,U(this_issued)})warm_fingerprint=warm_fingerprint*257ull+v;
 }
 if(q.base!=this_issued){
    if(q.macro<=400000)warm_changes++;else roi_changes++;
    if(!first_changed)first_changed=q.macro;
 }
 if(auto out=stream()){
    struct Record { U pc; uint32_t fetch,execute,macro,bits; };
    static_assert(sizeof(Record)==24);
    if(now>UINT32_MAX||done>UINT32_MAX||q.macro>UINT32_MAX)std::abort();
    Record v{q.pc,uint32_t(now),uint32_t(done),uint32_t(q.macro),uint32_t(this_actual+2*this_issued)};
    if(std::fwrite(&v,sizeof(v),1,out)!=1)std::abort();
 }
 if(q.macro<=400000)return;
 auto v=q.guess[EXEC].guess[FRESH];
 if(v.valid&&v.taken!=q.base){
    U extension=done>next?done-next:0;
    if(v.taken==this_actual)direct_gap_saved+=extension;else direct_gap_lost+=extension;
    longest_direct=std::max(longest_direct,extension);
 }
}
inline bool predict(U seq,U pc,bool base){''')
    s=sub(s,'inline void score(U seq,bool issued,bool actual){','inline void score(U seq,bool issued,bool actual){\n this_issued=issued;this_actual=actual;')
    s=sub(s,'DBASE '+' '.join(['%llu']*7)+'\\n','DBASE '+' '.join(['%llu']*15)+'\\n')
    s=sub(s,'(unsigned long long)(cycles-start));','(unsigned long long)(cycles-start),'+','.join('(unsigned long long)'+k for k in extra)+');')
    p.write_text(s)
def sim(s):
    s=sub(s,'   bool br_mispred = false;', '   const uint64_t nominal_next_fetch=fetch_cycle;\n   bool br_mispred = false;')
    return sub(s,'   if(is_branch)\n   {\n       bool predicted_taken = false;', '   bdp::measure(seq_no, nominal_next_fetch, exec_cycle, br_mispred);\n   if(is_branch)\n   {\n       bool predicted_taken = false;')
