#include "block.hh"
template<int W>
int run(int t,int d,int group,unsigned seed,int sub){
    assert(W%group==0);
    Router<W> route(t+2,d,seed,sub);
    Codes code{t};
    string key;int n;
    cout<<"sample,n,w,t,d,group,seed,sub,range,over,rank,solved,mean,rawbpw,zip_local,ztail_local,zip_direct,zip15_direct,packed_same,solved_pages\n";
    while(cin>>key>>n){
        auto src=loadbytes(key,n*2);
        vector<uint8_t> e(n);
        for(int i=0;i<n;i++)e[i]=((src[2*i+1]&127)<<1)|(src[2*i]>>7);
        int range=0,over=0,rankfail=0,solved=0,active=0,max7=0,max15=0,outs7=0,outs15=0,packed=0,pages=0; bool page=true;
        array<int,W> sel{},b{};
        array<long,256> hist{};
        for(int i=0;i<n;i++)hist[e[i]]++;
        vector<int> a;
        for(int i=0;i<n;i+=W){
            bool out=false;a.clear();
            int zipmiss=0,widemiss=0;
            for(int j=0;j<W;j+=group) {
                int base=code.pivot(e.data()+i+j,group);
                out|=base<0;
                array<int,257> h{};
                for(int k=0;k<group;k++)h[1+e[i+j+k]]++;
                partial_sum(h.begin(),h.end(),h.begin());
                auto best=[&](int w){int m=0;for(int z=w;z<=256;z++)m=max(m,h[z]-h[z-w]);return group-m;};
                zipmiss+=best(7);widemiss+=best(15);
                for(int k=j;k<j+group;k++){
                    b[k]=base;
                    int r=code.rank(e[i+k],base);
                    if(!out)assert(r>=0&&r<code.count()&&code.decode(r,base)==e[i+k]);
                    sel[k]=min(3,r);
                    if(r>=3) {
                        int x=min(3,r-3);
                        for(int q=0;q<2;q++)a.push_back((k+q*W)*2+(x>>q&1));
                        if(r>=6)for(int q=0;q<t;q++)a.push_back((k+(q+2)*W)*2+((r-6)>>q&1));
                    }
                }
            }
            outs7+=zipmiss;outs15+=widemiss;
            max7=max(max7,zipmiss);max15=max(max15,widemiss);
            active+=a.size(); packed+=(!out&&a.size()<=W);
            Word<W> sol;
            int ok=out?-2:route.solve(a,sol);
            if(ok==-2)range++;
            if(ok==-1)over++;
            if(ok==0)rankfail++;
            page&=ok==1;
            if((i+W)%4096==0){pages+=page;page=true;}
            if(ok==1){
                solved++;
                for(int j=0;j<W;j++) {
                    int r=sel[j];
                    auto get=[&](int k){return route.mat[j+k*W].dot(sol);};
                    if(r==3){
                        int x=get(0)+2*get(1);
                        if(x==3)for(int q=0;q<t;q++)x+=get(q+2)<<q;
                        r+=x;
                    }
                    assert(code.decode(r,b[j])==e[i+j]);
                }
            }
        }
        double blocks=n/W;
        int all=range+over+rankfail+solved;assert(all==n/W);
        cout<<key<<','<<n<<','<<W<<','<<t<<','<<d<<','<<group<<','<<seed<<','<<sub<<','<<range<<','<<over<<','<<rankfail<<','<<solved/blocks<<','<<double(active)/n<<','<<16-(5.-8./group)*solved/blocks+1./W<<','<<11+8.*outs7/n+8./group<<','<<12+8.*outs15/n+8./group<<','<<11+8.*max7/W+8./group<<','<<12+8.*max15/W+8./group<<','<<packed/blocks<<','<<4096.*pages/n<<"\n";
    }
    return 0;
}
int main(int argc,char**argv) {
 int w=argc>1?atoi(argv[1]):512;
 int t=argc>2?atoi(argv[2]):4;
 int d=argc>3?atoi(argv[3]):5;
 int group=argc>4?atoi(argv[4]):128;
 unsigned seed=argc>5?atoi(argv[5]):53761u;
 int sub=argc>6?atoi(argv[6]):0;
 if(w==128)return run<128>(t,d,group,seed,sub);
 if(w==256)return run<256>(t,d,group,seed,sub);
 if(w==512)return run<512>(t,d,group,seed,sub);
 return 1;
}
