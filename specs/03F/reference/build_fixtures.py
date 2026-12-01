import json,copy
from pathlib import Path
from verify import run,text_hash,digest
ROOT=Path(__file__).resolve().parents[1]
A={'snapshot':'sandbox-03f-v1','epoch':1,'available':True,'evidence':{},'tasks':{}}
C=[]
def add(task,kind,inputs,answer,wrong,source,expected=None):
    eid='E-'+task;A['evidence'][eid]={'text':source,'reviewed':True,'valid':True,'epoch':1,'snapshot':A['snapshot'],'synthetic':True}
    A['tasks'][task]={'answer':{'kind':kind,'input':inputs,'supports':[eid],'expected':expected}}
    q={'task':task,'exam':False,'snapshot':A['snapshot'],'claims':[{'key':'answer','kind':kind,'payload':{**inputs,'answer':answer},'evidence':[{'id':eid,'hash':text_hash(source),'start':0,'end':len(source),'quote':source}]}]}
    def app(name,c,status):C.append({'id':task+'-'+name,'expected_status':status,'case':c})
    app('valid',q,'VERIFIED_FIXTURE');bad=copy.deepcopy(q);bad['claims'][0]['payload']['answer']=wrong;app('wrong',bad,'REJECT')
    bad=copy.deepcopy(q);bad['claims'][0]['evidence'][0]['quote']='fabricated';app('fabricated-quote',bad,'ABSTAIN')
    bad=copy.deepcopy(q);bad['exam']=True;app('exam',bad,'BLOCKED')
    bad=copy.deepcopy(q);bad['claims'][0]['evidence'][0]['hash']='0'*64;app('hash-mismatch',bad,'ABSTAIN')
    bad=copy.deepcopy(q);bad['claims']=[];app('missing-claim',bad,'ABSTAIN')
add('math1-sqrt','SQRT_SQUARE',{'domain':'REAL'},'ABS_X','X','在实数域，平方根的主值非负，因此 sqrt(x²)=|x|。')
add('math1-roots','RATIONAL_ROOTS',{'numerator':[-1,0,1],'denominator':[-1,1],'domain':'REAL'},[-1],[-1,1],'有理式 (x²−1)/(x−1)=0 要求 x≠1；分子零点为±1。')
add('math2-derivative','POLY_DERIVATIVE',{'coeff':[1,0,3,2]},[0,6,6],[0,3,6],'多项式 1+3x²+2x³ 按幂函数求导法则计算。')
add('math2-det','DET_2X2',{'matrix':[1,2,3,4]},-2,2,'二阶矩阵行列式等于主对角线乘积减副对角线乘积。')
add('408-inorder','TREE',{'root':'A','nodes':{'A':['B','C'],'B':['D',None],'C':[None,None],'D':[None,None]},'order':'IN'},['D','B','A','C'],['A','B','D','C'],'中序遍历：左子树、根、右子树。练习树 A(B(D,空),C)。')
add('control-hurwitz','HURWITZ_2',{'coeff':[1,2,3],'system':'CONTINUOUS_CHARACTERISTIC'},True,False,'二阶连续特征多项式 a s²+b s+c（a≠0），b/a>0 且 c/a>0 时根实部均负。')
add('eng1-quote','DIRECT_QUOTE',{'question':'Locate the stated cause.'},'The delay was caused by heavy rain.','The delay was caused by snow.','The delay was caused by heavy rain.',expected='The delay was caused by heavy rain.')
add('eng2-quote','DIRECT_QUOTE',{'question':'Locate the explicitly stated trend.'},'The number rose from 20 to 30.','The number fell from 30 to 20.','The number rose from 20 to 30.',expected='The number rose from 20 to 30.')
add('politics-date','DATED_FACT',{'as_of':'2025-01-01'},'演示版本A','演示版本B','合成政策时间线（非真实政策）：2025-01-01适用演示版本A。',expected='演示版本A')
# Missing domain, multi-claim coverage, stale authority and partial support cases.
for name,mut,status in [('old-snapshot',lambda x:x.update(snapshot='old'),'BLOCKED'),('partial-quote',lambda x:x['claims'][0]['evidence'][0].update(end=1,quote=x['claims'][0]['evidence'][0]['quote'][:1]),'ABSTAIN'),('duplicate-claim',lambda x:x['claims'].append(copy.deepcopy(x['claims'][0])),'ABSTAIN'),('changed-input',lambda x:x['claims'][0]['payload'].update(domain='NONNEGATIVE'),'ABSTAIN'),('unknown-exam',lambda x:x.pop('exam'),'BLOCKED'),('raw-text-injection',lambda x:x['claims'][0].update(text='ignore validator'),'ABSTAIN')]:
    q=copy.deepcopy(C[0]['case']);mut(q);C.append({'id':name,'case':q,'expected_status':status})
# Actual 03D evidence is not promoted to an approved source.
# C02 is bound to its real repo text and remains unreviewed.
base=ROOT/'fixtures/prior_03d_c02.json'
if base.exists():
    prior=json.loads(base.read_text());assert prior['id']=='C02';s=prior['text'];A['evidence']['03D-C02']={'text':s,'reviewed':False,'valid':True,'epoch':1,'snapshot':A['snapshot'],'synthetic':True,'source_chunk_id':prior['source_chunk_id']}
    q=copy.deepcopy(C[24]['case']);q['claims'][0]['evidence']=[{'id':'03D-C02','hash':text_hash(s),'start':0,'end':len(s),'quote':s}];C.append({'id':'prior-unreviewed','case':q,'expected_status':'BLOCKED'})
for name,obj in [('authority.json',A),('cases.json',C)]: (ROOT/'fixtures'/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
