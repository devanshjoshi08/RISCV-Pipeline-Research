set -eu
pick='^(web_0|int_0|media_0|723.llvm|602.gcc|sierra.a.3|whiskey|dacapo-spring|nodeapp|renaissance-finagle-chirper)'
python3 excursion_run.py --match "$pick" cbp0_0 spec26 gtrace_v2 server
