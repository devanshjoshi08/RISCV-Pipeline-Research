#include "awq.hh"
int main(int argc,char** argv){
    cout<<"sample,n,Hw,Hcenter,Hside,Hside_scale,Hside_last,Hu_w,Hu_center,Hu_side,core3,p4,p3,zero,Hgroup\n";
    string key; int ng,nout;
    while(cin>>key>>ng>>nout){
        auto rows=loadrows(key,ng,nout); int n=rows.size()*128;
        H hw{}, hc{},hz{}; H side[16]{}, scale[16][8]{}, last[16][17]{};
        vector<int> sc;for(auto& r:rows)sc.push_back(r.s);sort(sc.begin(),sc.end());
        double hgroup=0;
        for(auto& r:rows){
            H own{};
            int bucket=(lower_bound(sc.begin(),sc.end(),r.s)-sc.begin())*8/sc.size();
            int prev=16;
            hz[r.z]++;
            for(int raw:r.w){
                int c=(raw-r.z+8)&15;
                hw[raw]++;hc[c]++;side[r.z][raw]++;scale[r.z][bucket][raw]++;last[r.z][prev][raw]++;own[raw]++;
                prev=raw;
            }
            hgroup+=bits(own);
        }
        double bs=0,bss=0,bsl=0,hfs=0;
        for(int z=0;z<16;z++){
            bs+=bits(side[z]); hfs+=huffman(side[z]);
            for(auto& h:scale[z])bss+=bits(h);
            for(auto& h:last[z])bsl+=bits(h);
        }
        double p4=1.-accumulate(hc.begin()+4,hc.begin()+12,0.)/n,p3=p4+double(hc[4])/n;
        H out{};out[0]=n*p4+.5;out[1]=n-out[0];
        cout<<key<<","<<n;
        for(double b:{bits(hw),bits(hc),bs,bss,bsl,double(huffman(hw)),double(huffman(hc)),hfs,3*n+bits(out),p4*n,p3*n,double(hc[8]),hgroup}) cout<<","<<b/n;
        cout<<"\n";
    }
}
