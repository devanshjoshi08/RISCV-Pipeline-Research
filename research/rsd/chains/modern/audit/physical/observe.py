"""Observe physical target identities in the unchanged FIFO algorithm. Scratch build only."""
import gzip,hashlib,subprocess,sys,tarfile
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
calendar,tar,window,work=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert hashlib.sha256(tar.read_bytes()).hexdigest()=='7d59ed358f489bb13700ff972d09680680506d801599dfb4767479cf3ece3236'
assert hashlib.sha256(gzip.decompress(window.read_bytes())).hexdigest()=='1db048160d09e1c4e3a68701599b84a27fe1fdff4bb58711244aebd58bd69988'
work.mkdir()
src=work/'cbp2025-pip'
with tarfile.open(tar) as bundle:bundle.extractall(work,filter='data')
(src/'lib').symlink_to(calendar/'lib',target_is_directory=True)
def edit(filename,changes):
    path=src/filename
    t=path.read_text()
    for old,new in changes:
        assert t.count(old)==1,old
        t=t.replace(old,new)
    path.write_text(t)
edit('my_cond_branch_predictor.h',[
 ('onSpecBranch(PC,taken','onSpecBranch(seq_no,PC,taken'),
 ('onBranchCommit(tage_ok','onBranchCommit(seq_no,tage_ok')])
edit('idioms/perceptron.h',[
 ('uint8_t getMagnitude(size_t idx) const {', '''size_t auditAddress(size_t idx) const {
            return 2*getUnsignedIndex(idx) + idx % N_SIGNS;
        }
        uint8_t getMagnitude(size_t idx) const {'''),
 ('void setCoefficient(double coef) { coefficient = coef; }', '''size_t auditAddress(size_t idx) const {return weights.auditAddress(idx);}
        void setCoefficient(double coef) { coefficient = coef; }'''),
 ('virtual void setCoefficient(double c) = 0;', '''virtual size_t auditAddress(size_t idx) const = 0;
        virtual void setCoefficient(double c) = 0;'''),
 ('FeatureWrapper(Args&&... args) : feature(std::forward<Args>(args)...) {}', '''FeatureWrapper(Args&&... args) : feature(std::forward<Args>(args)...) {}
    size_t auditAddress(size_t idx) const override {return feature.auditAddress(idx);}'''),
 ('void onSpecBranch(uint64_t pc','void onSpecBranch(uint64_t seq, uint64_t pc'),
 ('void onBranchCommit(bool','void onBranchCommit(uint64_t seq, bool'),
 ('std::deque<PendingUpdate> pendingUpdates;', '''std::deque<PendingUpdate> pendingUpdates;
        std::deque<uint64_t> audit_fifo;
        std::unordered_map<uint64_t, std::vector<size_t>> audit_by_id;'''),
 ('pendingUpdates.push_back(std::move(u));','''if(!audit_by_id.emplace(seq,u.featureIndices).second) std::abort();
            audit_fifo.push_back(seq);
            pendingUpdates.push_back(std::move(u));'''),
 ('if (prediction != taken || should_train) {','''if(audit_fifo.empty()) std::abort();
            uint64_t front=audit_fifo.front();
            audit_fifo.pop_front();
            const auto &own=audit_by_id.at(seq);
            if (own.size()!=up.featureIndices.size() || own.size()!=11) std::abort();
            unsigned differ=0;
            for(size_t i=0;i<own.size();++i) differ+=own[i]!=up.featureIndices[i];
            uint16_t masks[3]={}; // different raw index, magnitude row, sign selector
            for(size_t i=0;i<own.size();++i){
                const auto x=own[i], y=up.featureIndices[i];
                const auto a=features[i]->auditAddress(x), b=features[i]->auditAddress(y);
                const size_t mask=i<9?8191:4095;
                if(a!=(x&mask) || b!=(y&mask)) std::abort();
                if(x!=y) masks[0]|=1U<<i;
                if(a/2!=b/2) masks[1]|=1U<<i;
                if(a%2!=b%2) masks[2]|=1U<<i;
            }
            static FILE *g=fopen("masks.bin","wb");
            if(!g || fwrite(masks,sizeof masks,1,g)!=1) std::abort();
            audit_by_id.erase(seq);
            static FILE *f=fopen("pops.bin","wb");
            uint64_t row[]={seq,front,up.branchPC,taken,differ,(prediction!=taken || should_train)};
            if(!f || fwrite(row,sizeof row,1,f)!=1) std::abort();
            if (prediction != taken || should_train) {''')])
with (work/'build.log').open('wb') as log:
    subprocess.run(['c++','-std=c++17','-O3','-DNDEBUG','cond_branch_predictor_interface.cc',
       *sorted((src/'idioms').glob('[a-z]*.cc')),'lib/libcbp.a','-lz','-o',work/'observe'],cwd=src,check=True,stdout=log,stderr=subprocess.STDOUT)
with (work/'sim.log').open('wb') as log:
    subprocess.run([work/'observe','-E','400000',window],cwd=work,check=True,stdout=log,stderr=subprocess.STDOUT)
print('Done',work)
