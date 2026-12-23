#include "tree_helpers.inc"
int main(int argc,char**argv){
    assert(argc==4);Tree t(argv);
    Ind all(t.nodes);iota(all.begin(),all.end(),0);F ref=t.project(all,1024);
    cout<<"dim,rows,chunk,compared,diff,maxRatio,peak,nonzeroRows,peakUlp\n";
    for(int chunk:{1024,8192})for(int n:{1,2,3,4,5,6,7,8,12,16,24,31,32,63}){
        Ind rows(n);for(int i=0;i<n;i++)rows[i]=(i*11)%t.nodes;
        auto test=t.project(rows,chunk);
        int diff=0,nonzero=0;double peak=0,ratio=0;uint32_t gap=0;
        for(int j=0;j<n;j++){
            int count=0;
            for(int k=0;k<V;k++){
                float x=ref[rows[j]*V+k],y=test[j*V+k];
                double e=abs(double(x)-y);
                if(e){++diff;++count;peak=max(peak,e);ratio=max(ratio,e/t.gap(rows[j],k));}
                if(signbit(x)==signbit(y))gap=max(gap,uint32_t(abs(int64_t(bit_cast<uint32_t>(x))-bit_cast<uint32_t>(y))));
            }
            nonzero+=count>0;
        }
        cout<<D<<','<<n<<','<<chunk<<','<<n*V<<','<<diff<<','<<ratio<<','<<peak<<','<<nonzero<<','<<gap<<'\n';
    }
}
