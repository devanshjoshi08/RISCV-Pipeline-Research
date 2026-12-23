set -eu
# 11 pilot, 61 additional. History coalesced to one update per occupied
# aligned 32-byte fetch packet ending at any taken transfer. Outcome held
# fixed for all unseen branch targets. No lookups on hidden branches in NR.
mask=$((2+128+(1<<22)+(1<<30)+(1<<31)))
python3 hidden_run.py --label X --mask "$mask" --pack 2 server gtrace_v2 spec26 cbp0_0 cbp1_0 spec
