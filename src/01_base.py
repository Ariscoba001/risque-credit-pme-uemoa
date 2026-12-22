"""Assemble les trois bases de l'étude : panel bancaire pays-année, cellules d'enquête UEMOA, échantillon international."""
import pathlib, numpy as np, pandas as pd
B=pathlib.Path(__file__).resolve().parents[1]; D=B/'data'
ISO={"Benin":"BEN","Burkina Faso":"BFA","Cote d'Ivoire":"CIV","Guinea-Bissau":"GNB","Mali":"MLI","Niger":"NER","Senegal":"SEN","Togo":"TGO"}
# --- 1. Panel bancaire : dernière valeur publiée, première valeur publiée, croissance calculée à l'intérieur d'un même rapport quand c'est possible
l=pd.read_csv(D/'panel_bancaire_long.csv').sort_values('rapport')
der=l.pivot_table(index=['iso','annee'],columns='variable',values='valeur',aggfunc='last')
pre=l[l.variable=='npl'].groupby(['iso','annee']).valeur.first().rename('npl_v1')
p=der.join(pre)
for v in ['credits','depots','titres_placement','emplois','credits_ct']:
    x=l[l.variable==v].pivot_table(index=['iso','annee'],columns='rapport',values='valeur')
    g=100*(np.log(x)-np.log(x.groupby(level=0).shift(1)))
    meme=g.apply(lambda r:r.dropna().iloc[-1] if r.notna().any() else np.nan,axis=1)
    crois=100*(np.log(der[v])-np.log(der[v].groupby(level=0).shift(1)))
    p['g_'+v]=meme.fillna(crois)
    if v=='credits': p['jonction']=(meme.isna()&crois.notna()).astype(int)
p['part_credits']=100*p.credits/p.emplois; p['part_titres']=100*p.titres_placement/p.emplois
p=p.reset_index()
m=pd.read_csv(D/'wdi.csv')[['iso','annee','pib','inf','cred','pibh']]
p=p.merge(m,on=['iso','annee'],how='left').sort_values(['iso','annee']); p['g_credits_reel']=p.g_credits-p.inf
p['spread']=p.rendement_prets-p.cout_ressources
for v in ['npl','npl_net','provisionnement','pib','inf','g_credits','g_depots','roe','part_titres','part_credits','coef_exploitation','spread']: p[v+'_l']=p.groupby('iso')[v].shift(1)
p.to_csv(D/'panel_bancaire.csv',index=False)
# --- 2. Cellules d'enquête UEMOA
def lisse(w):
    """Erreur-type plancher (binomiale lissée) pour les proportions proches de 0 ou 100 %."""
    for k in ['fin34','fin23','fin24','fin14','fin20','fin21','fin16','bready_fin26','perf4']:
        if k in w: q=(w[k]/100*w[k+'_n']+1)/(w[k+'_n']+2); s=100*np.sqrt(q*(1-q)/w[k+'_n']); w[k+'_se']=np.where(~(w[k+'_se']>=.5*s),s,w[k+'_se'])
    return w
w=pd.read_csv(D/'wbes_uemoa_coupes.csv'); w=lisse(w[w.fin34.notna()&(w.annee>=2013)].copy()); w['iso']=w.pays.map(ISO); w['vague']=w.iso+'_'+w.annee.astype(str)
b=p[['iso','annee','npl','npl_v1','npl_net','provisionnement','pib','inf','cred','pibh','g_credits','g_depots','part_titres','part_credits','roe']].copy(); b['annee']+=1
w=w.merge(b,on=['iso','annee'],how='left'); w['recent']=(w.annee>=2020).astype(int)
w['offre']=100*w.fin34/(w.fin34+w.fin20); q=w.offre/100
w['offre_se']=100*np.sqrt(((1-q)*w.fin34_se)**2+(q*w.fin20_se)**2)/(w.fin34+w.fin20)
w['moyenne']=w.modalite.str.startswith('Medium').astype(int); w['grande']=w.modalite.str.startswith('Large').astype(int); w['indus']=w.modalite.str.contains('Manuf|Food|Garm|Chem|Fabric').astype(int)
w.to_csv(D/'base_uemoa.csv',index=False)
# --- 3. Effectifs d'entreprises (réponses individuelles agrégées par vague)
f=pd.read_csv(D/'effectifs_module_credit.csv'); f['iso']=f.vague.str[:3]; f['annee']=f.vague.str[-4:].astype(int); f=f.merge(b,on=['iso','annee'],how='left')
f['refus']=f.d_partie+f.d_rejetee; f['conditions']=f.r_procedures+f.r_taux+f.r_garanties+f.r_montant; f['decourage']=f.conditions+f.r_refus_anticipe
f['valide']=f.r_besoin+f.decourage+f.r_autre+f.refus+f.d_totalite; f['contrainte']=f.decourage+f.r_autre+f.refus; f['contrainte_str']=f.decourage+f.refus; f['recent']=(f.annee>=2020).astype(int)
f.to_csv(D/'base_effectifs.csv',index=False)
# --- 4. Échantillon international (mêmes enquêtes, pays à revenu faible et intermédiaire)
n=pd.read_csv(D/'wbes_brut.csv'); n['iso']=n.pays.map(pd.read_csv(D/'codes_pays.csv').set_index('nom').iso); n=lisse(n[n.fin34.notna()].copy())
mm=pd.read_csv(D/'wdi.csv'); mm['annee']+=1; n=n.merge(mm,on=['iso','annee'],how='left')
c=b.set_index(['iso','annee']).npl; k=n.iso.isin(ISO.values()); n.loc[k,'npl']=[c.get(z,np.nan) for z in zip(n[k].iso,n[k].annee)]
n['vague']=n.iso+'_'+n.annee.astype(str); n['moyenne']=n.taille.str.startswith('Medium').astype(int); n['grande']=n.taille.str.startswith('Large').astype(int); n['lpibh']=np.log(n.pibh); n['uemoa']=k.astype(int)
n=n[n.revenu!='i_4']; n.to_csv(D/'base_internationale.csv',index=False)
if __name__=='__main__':
    print(p[p.iso!='UMOA'][['npl_l','g_credits','g_titres_placement','part_credits','part_titres','spread','fonds_propres','jonction','pib','inf']].describe().round(1).to_string())
    print(p[p.iso=='UMOA'][['annee','npl','npl_net','provisionnement','credits','g_credits','part_credits','part_titres','spread','jonction']].round(1).to_string())
    print(w[w.coupe==0][['vague','fin34','offre','offre_se','npl','npl_v1','pib','inf','perf2']].round(1).to_string())
    print(f[['vague','valide','contrainte','contrainte_str','refus','decourage','r_autre','r_besoin','d_totalite','npl']].to_string()); print(f.valide.sum(),f.contrainte.sum())
    e=n[(n.grande==0)&n.npl.notna()]; print('international',len(e),e.vague.nunique(),e.iso.nunique())
