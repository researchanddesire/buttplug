import json,collections,re,sys
d=json.load(open(sys.argv[1]))
print('violations', dict(collections.Counter(v['type'] for v in d['violations'])))
u=d['unconnected_items']; cnt=collections.Counter()
for v in u:
    m=re.search(r'\[([^\]]+)\]',v['items'][0]['description']); cnt[m.group(1) if m else '?']+=1
print('unconnected',len(u), cnt.most_common(15))
for v in d['violations']:
    if v['type']!='starved_thermal': print(' ',v['type'],'|',v['description'][:70],'|',[i['description'][:55] for i in v['items']])
if len(sys.argv)>2:
    for v in u[:40]: print(' U', [i['description'][:60] for i in v['items']])
