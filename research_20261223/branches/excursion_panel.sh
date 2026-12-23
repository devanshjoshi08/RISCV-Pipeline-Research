set -eu
rest='^(?!(web_0|int_0|media_0|723.llvm|602.gcc|sierra.a.3|whiskey|dacapo-spring|nodeapp|renaissance-finagle-chirper)).*'
python3 excursion_run.py --label X --reuse --match "$rest" cbp0_0 spec26 gtrace_v2 server
python3 excursion_run.py --label X --reuse cbp1_0 spec
