import csv
d=list(csv.DictReader(open('truncate.csv')))
for tag in ['music-t','voice-t']:
 train={(int(r['k']),float(r['tau'])):float(r['joint'])for r in d if r['cohort']=='train'and r['tag']==tag}
 valid={(int(r['k']),float(r['tau'])):float(r['joint'])for r in d if r['cohort']=='screen'and r['tag']==tag}
 best=max(train,key=train.get)
 print(tag,best,train[50,1],train[best],valid.get((50,1)),valid.get(best))
