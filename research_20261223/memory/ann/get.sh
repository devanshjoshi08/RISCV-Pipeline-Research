#!/bin/sh
# Pinned public records only. Verify each file before using it.
set -eu
cd "$(dirname "$0")"/..
mkdir -p .build/ann
cd .build/ann
if test ! -e hnsw.tar.gz;then
  curl -fLSs --max-filesize 2000000 --max-time 60 'https://codeload.github.com/nmslib/hnswlib/tar.gz/refs/tags/v0.8.0' -o hnsw.tar.gz
fi
for part in base query;do
 n=65536
 if [ "$part" = query ];then n=512;fi
 bytes=$((n*516))
 if test ! -e "$part.fvecs";then
  curl -fLSs --max-filesize "$bytes" --max-time 90 --range "0-$((bytes-1))" "https://huggingface.co/datasets/qbo-odp/sift1m/resolve/bd8ccad6c2a0a0a3a7519f6d37c0e5a2d59fe55b/sift_${part}.fvecs" -o "$part.fvecs"
 fi
done
shasum -a 256 -c <<'DIGESTS'
65ee407a5f5bf9f30819d0a8de8e6f64c49a91e37d4ff62afe870ebc13f7979c  base.fvecs
157ae0cb3858e8d8d3dbc163a9a006917937cfee9830fa5b59b988efa20493cf  query.fvecs
cf61d7dd8dc9bfba7f4abe0ed26698e90ac9f49a0badb2e1b0f3ba89b72cf3bb  hnsw.tar.gz
DIGESTS
if test ! -d hnswlib-0.8.0;then
 tar -xzf hnsw.tar.gz hnswlib-0.8.0/LICENSE hnswlib-0.8.0/hnswlib
fi
