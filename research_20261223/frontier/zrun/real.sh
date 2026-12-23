#!/bin/sh
set -eu
echo 'name,level,raw,encoded,blocks,full,sequences,literals,repeats,hufheader,fseheader,newhuf,newfse,treerep,seqrep,stream,margin'
for level in "$@";do
 for name in dickens osdb mozilla samba sao xml;do
   unzip -p work/silesia.zip "$name" | work/real "$name" "$level" 8
 done
 cat ../select/cache/q.tokenizer.json | work/real tokenizer "$level" 8
 zstd -dc ../../scratch/traces/spec26/708.sqlite_r.sp0.0-16.zstprefix 2>/dev/null | work/real sql "$level" 8
done
