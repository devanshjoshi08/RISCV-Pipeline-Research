#!/bin/sh
set -eu
cd "$(dirname "$0")"/..
mkdir -p .build/ann
cd .build/ann
for s in train t10k;do
  z=26421880
  if [ "$s" = t10k ];then z=4422102;fi
  if test ! -e "$s.gz";then
    curl -fSLs --max-filesize "$z" --max-time 90 "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/$s-images-idx3-ubyte.gz" -o "$s.gz"
  fi
done
shasum -a 256 -c <<'DIGEST'
3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84  train.gz
346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073  t10k.gz
DIGEST
