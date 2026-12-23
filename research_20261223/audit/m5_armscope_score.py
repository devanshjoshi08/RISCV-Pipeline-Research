from collections import Counter
import csv
for minlead in [1,4]:
 counts=Counter(); groups=Counter()
 for row in csv.reader(open('m5_armscope.csv')):
  if row[0]!='hit':continue
  n,a,b,c=row[1:5];f,g,lead,x,y,z,reloads,prior,same=map(int,row[5:])
  if lead<minlead:continue
  counts['ready']+=1
  if x<0 or x!=z:continue
  counts['same_file']+=1
  if f>96:continue
  counts['within_96']+=1
  if same:continue
  counts['unread']+=1
  if a==b:continue
  counts['different_store_PC']+=1
  groups[n,a,b,c]+=1
  if f<=64:counts['within_64']+=1
  if prior:continue
  counts['no_prior_load']+=1
  if f<=64:counts['strict_64']+=1
 print(minlead,counts)
 print(groups.most_common(4))
