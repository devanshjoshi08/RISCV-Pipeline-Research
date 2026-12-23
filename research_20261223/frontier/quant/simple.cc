#include "awq.hh"
struct Shape{int sizes[4];int n;string name;};
int main(){
 vector<Shape> shapes;
 for(int a=0;a<=2;a++)for(int b=a;b<=3;b++)for(int c=b;c<=4;c++)for(int d=c;d<=6;d++){
    int n=(1<<a)+(1<<b)+(1<<c)+(1<<d);
    if(n<16||a>0||c>3||b>1)continue;
    shapes.push_back({a,b,c,d,n,to_string(a)+to_string(b)+to_string(c)+to_string(d)});
 }
 string key; int n;
 cout<<"sample,shape,ideal,oraclefit,cost,fit,spillcost\n";
 while(cin>>key>>n){
    auto src=loadbytes(key,n*2);assert(n%512==0);
    int tiles=n/512;
    vector<vector<int>> local(shapes.size(),vector<int>(tiles)),best=local;
    for(int i=0;i<n;i+=128){
        array<int,257> h{}; int hi=0,lo=255;
        for(int j=0;j<128;j++) {
            int x=((src[2*(i+j)+1]&127)<<1)|(src[2*(i+j)]>>7);
            hi=max(hi,x);lo=min(lo,x);h[x]++;
        }
        auto ordered=h;
        sort(ordered.begin(),ordered.end(),greater<>());
        array<int,257>s{};for(int j=0;j<256;j++)s[j+1]=s[j]+h[j];
        auto count=[&](int l,int r){return s[clamp(r,0,256)]-s[clamp(l,0,256)];};
        for(int si=0;si<(int)shapes.size();si++){
            auto& z=shapes[si];
            int used=0,ideal=0;
            for(int w:z.sizes)for(int x=0;x<(1<<w);x++)ideal+=w*ordered[used++];
            if(ordered[used])ideal=1000;
            best[si][i/512]+=ideal;
            int lim=1000;
            int first=1<<z.sizes[0], second=1<<z.sizes[1],third=1<<z.sizes[2];
            // Top first+second + third symbols centered on B,B+1, extra capacity below.
            int right=max(6,first+second+(third+1)/2);
            for(int b=max(0,hi-right+1);b<=min(254,lo+z.n-right);b++){
                int a=count(b,b+first),ab=count(b,b+first+second);
                int extra=first+second+third;
                int abc=count(b-(extra-(first+second)+1)/2,b+first+second+third/2);
                if(third==1)abc=count(b,b+first+second+third);
                int bits=a*z.sizes[0]+(ab-a)*z.sizes[1]+(abc-ab)*z.sizes[2]+(128-abc)*z.sizes[3];
                lim=min(lim,bits);
            }
            local[si][i/512]+=lim;
        }
    }
    for(int si=0;si<(int)shapes.size();si++){
        cout<<key<<','<<shapes[si].name;
        int fail=0;
        for(auto& v:{best[si],local[si]}){
            int sum=0,ok=0;
            for(int q:v){sum+=min(q,512);ok+=q<=480;}
            fail=tiles-ok;
            cout<<','<<double(sum)/n<<','<<double(ok)/tiles;
        }
        cout<<','<<11.+6.*fail/tiles<<'\n';
    }
 }
}
