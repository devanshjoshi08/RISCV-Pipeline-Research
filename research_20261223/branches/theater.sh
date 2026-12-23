set -eu
test -f temp/residue/seznec_cbp2025.h || python3 residue_run.py
p="${HOMEBREW_PREFIX:-/opt/homebrew}"
"${CXX:-c++}" -std=c++20 -fwrapv -O3 -Itemp/residue -I"$p/include" -L"$p/lib" theater.cc -lz -llzma -lzstd -o temp/theater
temp/theater > theater.csv
cat theater.csv
echo "K,$(head -1 theater.csv)" > theater_alt.csv
echo "8,$(tail -1 theater.csv)" >> theater_alt.csv
for k in 16 32
do
    "${CXX:-c++}" -std=c++20 -O3 -fwrapv -DBUNDLE"$k" -Itemp/residue -I"$p/include" -L"$p/lib" theater.cc -lz -llzma -lzstd -o temp/theater"$k"
    temp/theater"$k" > temp/theater"$k".csv
    echo "$k,$(tail -1 temp/theater"$k".csv)" >> theater_alt.csv
done
cat theater_alt.csv
