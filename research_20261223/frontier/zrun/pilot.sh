#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,sequences,literal,matched,cross_bytes,cross_count,overlap,rep,repminus,bind,carry,max_bind,width,depth,within,local_stalled,stalled,late_bytes,max_delay,elapsed,work,floor,speed,ideal'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/pilot "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/pilot tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/pilot sql "$level" 8
done
