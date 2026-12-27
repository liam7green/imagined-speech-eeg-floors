"""Aggregate X8 Modal outputs (run from experiments/x8_redteam: ../../.venv/bin/python agg.py)."""
import json,numpy as np,pandas as pd
R=json.load(open('results/ds003626_checks.json'))
print('errors',[r for r in R if 'error' in r])
al=pd.DataFrame([dict(subject=r['subject'],**a) for r in R for a in r['alignment']])
print(al.groupby('subject')[['n_trials','n_raw_cues','n_matched_within_2_samples','n_label_agree_among_matched','n_unmatched','n_unmatched_flagged_missing']].sum())
al.to_csv('results/ds003626_trigger_alignment.csv',index=False)
lat=pd.DataFrame([dict(subject=r['subject'],window=k,**v) for r in R for k,v in r['lateralisation'].items()])
print(lat.round(2).to_string()); lat.to_csv('results/ds003626_cue_lateralisation.csv',index=False)
c=pd.DataFrame([dict(subject=r['subject'],**x) for r in R for x in r['cells']])
c.to_csv('results/ds003626_independent_decoder_subject.csv',index=False)
def sf(v):
    v=np.asarray(v);n=len(v);m=v.mean();s=1-2*((np.arange(2**n)[:,None]>>np.arange(n))&1);return float(np.mean((s*v).mean(1)>=m-1e-12))
rows=[]
for (cond,w,mo),d in c.groupby(['condition','window','montage'],sort=False):
    v=d.info_unif.to_numpy();a=d.bal_acc.to_numpy()
    n=len(v);up=v.mean()+1.833*v.std(ddof=1)/np.sqrt(n)
    row=dict(condition=cond,window=w,montage=mo,n_subj=n,bal_acc=a.mean(),p_signflip_acc=sf(a-0.25),n_acc_gt_chance=int((a>0.25).sum()),info_unif=v.mean(),p_signflip_info=sf(v),upper95_t_info=up)
    if 'perm_p_acc' in d and d.perm_p_acc.notna().all():
        row['perm_mean_acc']=d.perm_mean_acc.mean(); row['n_subj_perm_p_acc<.05']=int((d.perm_p_acc<.05).sum())
        row['perm_mean_info']=d.perm_mean_info_unif.mean(); row['excess_info_over_perm']=(d.info_unif-d.perm_mean_info_unif).mean()
        # group perm-type: stouffer-free: fisher combination
        from math import log
        row['fisher_chi2_acc']=-2*np.log(d.perm_p_acc).sum()
    rows.append(row)
g=pd.DataFrame(rows); g.to_csv('results/ds003626_independent_decoder_group.csv',index=False)
pd.set_option('display.width',250); print(g.round(4).to_string())
F=json.load(open('results/feis_checks.json'))
print('feis errors',[r for r in F if 'error' in r])
f=pd.DataFrame([dict(subject=r['subject'],**x) for r in F for x in r['cells']]); f.to_csv('results/feis_subject_checks.csv',index=False)
rows=[]
for cell,d in f.groupby('cell'):
    v=d.excess_over_null.to_numpy(); u=d.info_unif.to_numpy()
    rng=np.random.default_rng(0);s=rng.choice([-1,1],size=(20000,len(v)))
    p=(1+np.sum((s*v).mean(1)>=v.mean()))/20001
    wo=d[d.subject!='19'].excess_over_null.to_numpy(); s2=rng.choice([-1,1],size=(20000,len(wo)));p2=(1+np.sum((s2*wo).mean(1)>=wo.mean()))/20001
    rows.append(dict(cell=cell,n=len(v),info_unif=u.mean(),acc=d.acc.mean(),excess_over_shuffle=v.mean(),p_signflip=p,n_subj_p_lt_05=int((d.p_shuffle<.05).sum()),excess_wo_sub19=wo.mean(),p_wo_sub19=p2,sub19_excess=float(d[d.subject=='19'].excess_over_null.iloc[0]) if (d.subject=='19').any() else np.nan))
gf=pd.DataFrame(rows); gf.to_csv('results/feis_group_checks.csv',index=False); print(gf.round(4).to_string())
print(f[f.p_shuffle<.05][['subject','cell','info_unif','excess_over_null','p_shuffle']].to_string())
