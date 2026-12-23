import csv,sys
rows=list(csv.DictReader(open(sys.argv[1])))
a={(r['writer'],r['reader'],r['op'],r['timing']):r for r in rows}
print('B_reader counts LDR jitter, L1, L2, NOP, near,far,nearhit,farhit')
for i in [3,0,2]:
    for j in [1,7,19,13,3,9,5,17,11]:
        def get(k='load',t='early',f='dt'):
            return round(float(a[str(i),str(j),k,t][f]),2)
        print(i,j,int(get(f='count')),get(),get(f='lo'),get(f='hi'),get('pld1'),get('pld2'),get('nop'),get(f='near'),get(f='far'),get(f='hnear'),get(f='hfar'))
