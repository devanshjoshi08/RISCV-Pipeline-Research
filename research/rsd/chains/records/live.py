"""Stage a new executable with explicit shifts and bounded keyed perceptron metadata."""
from pathlib import Path
import sys,subprocess
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent/'modern/portability'))
from patch import stage,change
src,out=[Path(v).resolve() for v in sys.argv[1:]]
stage(src,out,'zero')
h=out/'idioms/perceptron.h'
change(h,'std::unordered_map<uint64_t,PendingUpdate> pendingUpdates;',r'''std::unordered_map<uint64_t,PendingUpdate> pendingUpdates;
        unsigned issued=0,denied=0,callbacks=0,failed=0,peak=0;
        const unsigned cap=std::stoul(std::getenv("LIMIT"));
        public:
        void record_pressure() const {
            auto f=std::fopen("counts.txt","w");
            if (!f || denied<failed || callbacks>issued ||
                pendingUpdates.size()+denied-failed!=issued-callbacks)std::abort();
            std::fprintf(f,"%u %u %u %u %u %u\n",cap,issued,denied,callbacks,failed,peak);
            std::fclose(f);
        }''')
change(h,'if (!pendingUpdates.emplace(id,std::move(u)).second) std::abort();',r'''++issued;
            if(cap&&pendingUpdates.size()>=cap)++denied;
            else {
                if (!pendingUpdates.emplace(id,std::move(u)).second) std::abort();
                peak=std::max(peak,unsigned(pendingUpdates.size()));
            }''')
change(h,'assert(!pendingUpdates.empty());','++callbacks;')
change(h,'if(it==pendingUpdates.end()||it->second.branchPC!=pc) std::abort();',
       'if(it==pendingUpdates.end()){if(!cap)std::abort();++failed;return;}\n            if(it->second.branchPC!=pc)std::abort();')
change(out/'my_cond_branch_predictor.h','void terminate()\n        {\n        }','void terminate()\n        {\n            perceptron->record_pressure();\n        }')
with (out/'contest.log').open('wb') as log:
    subprocess.run(['c++','-O3','-std=c++17','-DNDEBUG','-DNO_IDIOT',
                    'cond_branch_predictor_interface.cc',*sorted((out/'idioms').glob('[a-z]*.cc')),
                    'lib/libcbp.a','-lz','-o','test'],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
