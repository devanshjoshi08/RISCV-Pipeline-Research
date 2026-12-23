#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,sequences,width,mode,nonfull,maxlen,outside,shortoutside,tags,written,pending,deferred,symbol,maxpending,heads,base,stage,fix,pipeline,batch_speed,pipe_speed'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/replay "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/replay tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/replay sql "$level" 8
done
