"""Estimations de l'étude : H1 à H4, panel bancaire, vérification des hypothèses des modèles, robustesse. Sortie : resultats/resultats.json et tableaux CSV."""
import pathlib, sys, json, itertools, numpy as np, pandas as pd, warnings
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from outils import *
pd.set_option('display.width',260,'display.max_columns',30,'display.max_rows',200); import statsmodels.api as sm; from statsmodels.stats.outliers_influence import variance_inflation_factor as VIF, OLSInfluence
from statsmodels.stats.diagnostic import het_breuschpagan; from scipy.stats import binomtest
warnings.filterwarnings('ignore'); B=pathlib.Path(__file__).resolve().parents[1]; D=B/'data'; S=B/'resultats'; R={}
w=pd.read_csv(D/'base_uemoa.csv'); f=pd.read_csv(D/'base_effectifs.csv'); p=pd.read_csv(D/'panel_bancaire.csv'); n=pd.read_csv(D/'base_internationale.csv')
c=w[(w.coupe==2)&(w.grande==0)].copy(); e=w[w.coupe==0].copy(); gr=w[(w.coupe==2)&(w.grande==1)]
def pr(t,x): print(f'\n== {t} ==\n{x}')
# ---------------------------------------------------------------- H1
R['desc']={k:pool(c[k],c[k+'_se']) for k in ['fin34','fin23','fin24','fin20','fin14','fin15','fin16','fin21','bready_fin26','perf2','perf4','offre']}
R['desc_taille']={t:{k:pool(d[k],d[k+'_se']) for k in ['fin34','fin23','fin20','fin14','fin16','offre','perf2','perf4','fin15','bready_fin26']} for t,d in [('petites',c[c.moyenne==0]),('moyennes',c[c.moyenne==1]),('grandes',gr)]}
o=R['desc']['offre']; g=c.groupby('vague').agg(m=('offre','mean'),s=('offre_se',lambda x:np.sqrt((x**2).sum())/len(x))); h=pool(g.m,g.s); t=(h['m']-50)/h['se']
R['H1']=dict(cellules=o,vagues=h,t=t,p=float(stats.t.sf(t,h['k']-1)),n_sup50=int((g.m>50).sum()),k=h['k'])
def part(num,den):
    """Part agrégée et moyenne des vagues, intervalle par bootstrap par grappes (vagues)."""
    N,E=num.to_numpy(float),den.to_numpy(float); rng=np.random.default_rng(3); I=rng.integers(0,len(N),(20000,len(N))); b=100*N[I].sum(1)/E[I].sum(1); q=N/E
    t=(q.mean()-.5)/(q.std(ddof=1)/np.sqrt(len(q))); return dict(agrege=100*N.sum()/E.sum(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),moyenne=100*q.mean(),p50=float(stats.t.sf(t,len(q)-1)),n=int(E.sum()),n_sup50=int((q>.5).sum()))
R['H1_def']={'large':part(f.contrainte,f.contrainte+f.r_besoin),'sans_autre':part(f.contrainte_str,f.contrainte_str+f.r_besoin),'autre_en_demande':part(f.contrainte_str,f.contrainte_str+f.r_besoin+f.r_autre),
 'sans_taux':part(f.contrainte_str-f.r_taux,f.contrainte_str+f.r_besoin+f.r_autre),'rationnement_strict':part(f.refus+f.r_refus_anticipe+f.r_garanties+f.r_montant,f.contrainte_str+f.r_besoin+f.r_autre)}
R['H1_comp']={'decourage_dans_contrainte':part(f.decourage+f.r_autre,f.contrainte),'refus_dans_contrainte':part(f.refus,f.contrainte),'refus_dans_demandes':part(f.refus,f.refus+f.d_totalite),'demandeurs':part(f.refus+f.d_totalite,f.valide)}
s=f[['r_besoin','r_procedures','r_taux','r_garanties','r_montant','r_refus_anticipe','r_autre']]; R['raisons']={k:part(s[k],s.sum(1)) for k in s}
R['chi2_raisons']=dict(zip(['chi2','p','ddl'],[float(z) for z in stats.chi2_contingency(s)[:3]])); R['chi2_raisons']['V']=float(np.sqrt(R['chi2_raisons']['chi2']/s.to_numpy().sum()/6))
pr('H1',json.dumps({k:R[k] for k in ['H1','H1_def','H1_comp','raisons','chi2_raisons']},indent=0,default=float)); pr('desc',pd.DataFrame(R['desc']).T.round(1)); pr('taille',{a:{k:round(v['m'],1) for k,v in b.items()} for a,b in R['desc_taille'].items()})
# différence petites - moyennes, appariée par vague
def appar(a,b,k):
    x=a.set_index('vague')[[k,k+'_se']].join(b.set_index('vague')[[k,k+'_se']],rsuffix='_b').dropna(); return pool(x[k]-x[k+'_b'],np.sqrt(x[k+'_se']**2+x[k+'_se_b']**2))
R['ecart_taille']={k:{'petites-moyennes':appar(c[c.moyenne==0],c[c.moyenne==1],k),'moyennes-grandes':appar(c[c.moyenne==1],gr,k)} for k in ['fin34','fin14','offre','perf2']}
ww=pd.read_csv(D/'wbes_uemoa_coupes.csv'); ww=ww[ww.annee>=2013].copy(); ww['vague']=ww.pays+ww.annee.astype(str); ww['m']=ww.modalite.str.strip()
def coupe(k,a,b,cp): x=ww[ww.coupe==cp].copy(); q=(x[k]/100*x[k+'_n']+1)/(x[k+'_n']+2); s=100*np.sqrt(q*(1-q)/x[k+'_n']); x[k+'_se']=np.where(~(x[k+'_se']>=.5*s),s,x[k+'_se']); return appar(x[x.m.eq(a)],x[x.m.eq(b)],k)
C_={'industrie-services':('Manufacturing (All)','Services (All)',1)}
R['ecart_autres']={a+' '+k:coupe(k,*v) for a,v in C_.items() for k in ['fin14','fin16','fin20']}; R['ecart_autres']['industrie-services fin34']=coupe('fin34',*C_['industrie-services'])
pr('écarts',pd.DataFrame({**{a+' '+k:z for a,b in R['ecart_taille'].items() for k,z in b.items()},**R['ecart_autres']}).T.round(2))
# ---------------------------------------------------------------- H2
H2={}; X1=['moyenne']; X2=['moyenne','pib','inf']; X3=X2+['recent']
H2['M1 brut']=estimer(c,'fin34','npl',X1); H2['M2 conjoncture']=estimer(c,'fin34','npl',X2); H2['M3 + période']=estimer(c,'fin34','npl',X3); H2['M4 effets fixes pays']=estimer(c,'fin34','npl',X1,fe=['iso']); H2['M5 effets fixes pays + période']=estimer(c,'fin34','npl',X1+['recent'],fe=['iso'])
H2['grandes entreprises']=estimer(gr,'fin34','npl',['pib','inf']); H2['petites']=estimer(c[c.moyenne==0],'fin34','npl',['pib','inf']); H2['moyennes']=estimer(c[c.moyenne==1],'fin34','npl',['pib','inf'])
for a,k in [('totalement contrainte','fin23'),('partiellement contrainte','fin24'),('conditions défavorables','bready_fin26'),('sans besoin','fin20'),('demandes rejetées','fin21'),('prêt ou ligne de crédit','fin14'),('part de l offre','offre')]: H2['issue : '+a]=estimer(c,k,'npl',X2)
R['H2']=H2; pr('H2',pd.DataFrame(H2).T.round(3))
# probit sur 3 907 entreprises
P={}
for a,y,ct in [('contrainte (déf. BM)','contrainte',[]),('contrainte + conjoncture','contrainte',['pib','inf']),('contrainte + conjoncture + période','contrainte',['pib','inf','recent']),('contrainte hors « autre »','contrainte_str',['pib','inf']),('demande rejetée ou partielle','refus',['pib','inf']),('découragement','decourage',['pib','inf'])]:
    q=probit_groupe(f,y,'valide',matrice(f,'npl',ct),f.iso.to_numpy()); d=f.copy(); d['y']=100*d[y]/d.valide; z=estimer(d.assign(y_se=100*np.sqrt((d[y]+1)/(d.valide+2)*(1-(d[y]+1)/(d.valide+2))/d.valide)),'y','npl',ct); q['p_boot']=z['p']; q.pop('coef'); P[a]=q
R['probit']=P; pr('probit',pd.DataFrame(P).T.round(4))
# différences longues (pays observés deux fois)
z=e.sort_values(['iso','annee']); z=z[z.groupby('iso').vague.transform('size')==2]; a,b_=z.groupby('iso').first(),z.groupby('iso').last(); dl=pd.DataFrame({'d_npl':b_.npl-a.npl,'d_c':b_.fin34-a.fin34,'se':np.sqrt(a.fin34_se**2+b_.fin34_se**2)}).reset_index()
R['diff']=dl.to_dict('records'); R['diff_r']=[float(q) for q in stats.pearsonr(dl.d_npl,dl.d_c)]+[float(q) for q in stats.spearmanr(dl.d_npl,dl.d_c)]
# permutation exacte des profils pays-vague
v=c.drop_duplicates('vague').set_index('vague').npl; b0=H2['M1 brut']['b']; rng=np.random.default_rng(5); X=matrice(c,'npl',X1); Y=c.fin34.to_numpy(float); vv=np.maximum(c.fin34_se,.25)**2; W=1/(vv+H2['M1 brut']['tau2']); W=W.to_numpy(); q=[]
for _ in range(9999): u=dict(zip(v.index,rng.permutation(v.values))); X[:,1]=c.vague.map(u); q.append(np.linalg.solve(X.T@(W[:,None]*X),X.T@(W*Y))[1])
R['H2_perm']=float((np.sum(np.abs(q)>=abs(b0))+1)/10000)
# international
i=n[(n.grande==0)&n.npl.notna()].copy(); R['international']={'SME brut':estimer(i,'fin34','npl',['moyenne'],B=4999),'SME contrôles':estimer(i,'fin34','npl',['moyenne','pib','inf','lpibh','cred'],B=4999),'SME contrôles + effets fixes année':estimer(i,'fin34','npl',['moyenne','pib','inf','lpibh','cred'],fe=['annee'],B=4999),'Afrique/UEMOA exclus':estimer(i[i.uemoa==0],'fin34','npl',['moyenne','pib','inf','lpibh','cred'],B=4999)}
j=i[i.groupby('iso').vague.transform('nunique')>1]; i['npl_u']=i.npl*i.uemoa; R['international']['écart UEMOA (interaction)']=estimer(i,'fin34','npl_u',['npl','uemoa','moyenne','pib','inf','lpibh','cred'],B=4999); R['international']['effets fixes pays']=estimer(j,'fin34','npl',['moyenne','pib','inf'],fe=['iso'],B=4999)
pr('international',pd.DataFrame(R['international']).T.round(3)); pr('diff',dl.round(1)); print(R['diff_r'],R['H2_perm'])
# courbe de spécification
sp=[]; c['lnpl']=c.npl.map(np.log)*c.npl.mean(); c['strict']=c.fin23
for y,xx,ct,fe,tau,ex in itertools.product(['fin34','fin23','offre'],['npl','npl_v1','npl_net','lnpl'],[X1,X2,X3],[(),('iso',)],[True,False],[None,'GNB','NER']):
    d=c if ex is None else c[c.iso!=ex]; r=estimer(d,y,xx,ct,fe,B=0,tau=tau); sp.append(dict(y=y,x=xx,controles=len(ct),fe=bool(fe),pondere=tau,exclu=ex or 'aucun',b=r['b'],p_t=r['p_t'],lo=r['lo'],hi=r['hi']))
sp=pd.DataFrame(sp); sp.to_csv(S/'courbe_specification.csv',index=False); R['spec']=dict(n=len(sp),pos=float((sp.b>0).mean()*100),pos_sig=int(((sp.b>0)&(sp.p_t<.05)).sum()),neg_sig=int(((sp.b<0)&(sp.p_t<.05)).sum()),mediane=float(sp.b.median())); pr('spécifications',R['spec'])
R['H2_exclusion']={k:estimer(c[c.iso!=k],'fin34','npl',X2,B=1999) for k in sorted(c.iso.unique())}
# ---------------------------------------------------------------- diagnostics du modèle M2 de H2 et du modèle H3
def diag(d,y,x,ct,fe=()):
    d=d.dropna(subset=[y,x,*ct]); X=matrice(d,x,ct,fe); Y=d[y].to_numpy(float); vv=np.maximum(d[y+'_se'].to_numpy(float),.25)**2; t2=reml(Y,X,vv); ww=np.sqrt(1/(vv+t2)); m=sm.OLS(ww*Y,ww[:,None]*X).fit(); inf=OLSInfluence(m); r=m.resid
    fit=X@m.params; XR=np.column_stack([X,fit**2,fit**3]) ; mr=sm.OLS(ww*Y,ww[:,None]*XR).fit(); sh=stats.shapiro(r); cd=inf.cooks_distance[0]; k=int(np.argmax(cd))
    return dict(vif={a:float(VIF(X,q+1)) for q,a in enumerate([x,*ct])} if not fe else None,shapiro_p=float(sh.pvalue),bp_p=float(het_breuschpagan(r,X)[1]),reset_p=float(mr.compare_f_test(m)[1]),cook_max=float(cd[k]),cook_obs=str(d.iloc[k].vague)+' '+str(d.iloc[k].modalite),cook_seuil=4/len(d),n_cook=int((cd>4/len(d)).sum()),I2=pool(Y,np.sqrt(vv))['I2'],r2=float(m.rsquared))
R['diag']={'H2':diag(c,'fin34','npl',X2),'H3':diag(c,'perf2','fin34',['npl','moyenne','pib','inf'])}; pr('diagnostics',json.dumps(R['diag'],indent=0))
v=c.groupby('iso').fin34.transform('mean'); R['icc']=dict(npl_entre=float(e.groupby('iso').npl.mean().var()/e.npl.var()),within_sd=float((e.npl-e.groupby('iso').npl.transform('mean')).std()))
# puissance : le plan d'observation peut-il détecter un effet ?
def puissance(d,y,x,ct,effets,ns=600,B=399,seed=7):
    X=matrice(d,x,ct); vv=np.maximum(d[y+'_se'].to_numpy(float),.25)**2; Y=d[y].to_numpy(float); t2=reml(Y,X,vv); w_=1/(vv+t2); be=np.linalg.solve(X.T@(w_[:,None]*X),X.T@(w_*Y)); gg=np.unique(d.vague,return_inverse=True)[1]; iso=d.iso.to_numpy(); rng=np.random.default_rng(seed); o={}
    for b in effets:
        rej=0
        for _ in range(ns):
            y_=X@np.r_[be[0],b,be[2:]]+rng.normal(0,np.sqrt(t2*.7),gg.max()+1)[gg]+rng.normal(0,np.sqrt(t2*.3+vv)); q=d.assign(**{y:y_}); rej+=estimer(q,y,x,ct,B=B,seed=int(rng.integers(1e9)))['p']<.05
        o[str(b)]=100*rej/ns
    return o
R['puissance']=puissance(c,'fin34','npl',X2,[0,.5,1,1.5,2]); pr('puissance H2 (%)',R['puissance'])
# ---------------------------------------------------------------- H3
H3={}
H3['M1 brut']=estimer(c,'perf2','fin34',['moyenne']); H3['M2 contrôles']=estimer(c,'perf2','fin34',['npl','moyenne','pib','inf']); H3['M3 effets fixes de vague (taille)']=estimer(w[w.coupe==2],'perf2','fin34',['moyenne','grande'],fe=['vague'])
sec=w[(w.coupe==1)&~w.modalite.str.contains(r'\(All\)')].copy(); H3['M4 effets fixes de vague (secteur)']=estimer(sec,'perf2','fin34',['indus'],fe=['vague'])
H3['investissement']=estimer(c,'perf4','fin34',['npl','moyenne','pib','inf']); H3['ventes réelles']=estimer(c,'perf1','fin34',['npl','moyenne','pib','inf']); H3['prêt bancaire -> emploi']=estimer(c,'perf2','fin14',['npl','moyenne','pib','inf']); H3['sans besoin -> emploi']=estimer(c,'perf2','fin20',['npl','moyenne','pib','inf'])
nn=n[n.perf2.notna()&n.fin34.notna()&(n.perf2.abs()<40)]; H3['international, effets fixes de vague']=estimer(nn,'perf2','fin34',['moyenne','grande'],fe=['vague'],B=1999); H3['international, PME, contrôles']=estimer(nn[nn.grande==0],'perf2','fin34',['moyenne','pib','inf','lpibh'],B=1999); H3['international, investissement']=estimer(nn,'perf4','fin34',['moyenne','grande'],fe=['vague'],B=1999)
R['H3']=H3; pr('H3',pd.DataFrame(H3).T.round(3))
# variable instrumentale : contrainte moyenne des autres secteurs de la même vague
sec['autres']=[np.average(sec[(sec.vague==a)&(sec.index!=k)].fin34) if ((sec.vague==a)&(sec.index!=k)).any() else np.nan for k,a in zip(sec.index,sec.vague)]; s2=sec.dropna(subset=['autres','perf2','npl']).copy(); s2['un_se']=1.
s2['c_se']=0.25; pe=estimer(s2,'fin34','autres',['indus','npl','pib','inf']); rf=estimer(s2,'perf2','autres',['indus','npl','pib','inf']); R['IV']=dict(n=len(s2),vagues=int(s2.vague.nunique()),premiere=pe,F=(pe['b']/pe['se'])**2,reduite=rf,wald=rf['b']/pe['b'],mco=estimer(s2,'perf2','fin34',['indus','npl','pib','inf']))
pr('IV',R['IV'])
# ---------------------------------------------------------------- H4 : médiation
def med(d):
    X=matrice(d,'npl',['moyenne','pib','inf']); 
    if np.linalg.matrix_rank(X)<X.shape[1] or X.shape[1]<5: return [np.nan]*4
    m=d.fin34.to_numpy(float); y=d.perf2.to_numpy(float); a=np.linalg.lstsq(X,m,rcond=None)[0][1]; bb=np.linalg.lstsq(np.column_stack([X,m]),y,rcond=None)[0]; return [a*bb[-1],bb[1],a*bb[-1]+bb[1],a]
cm=c.dropna(subset=['fin34','perf2','npl','pib','inf']); g=[d for _,d in cm.groupby('vague')]; rng=np.random.default_rng(11); bt=np.array([med(pd.concat([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(5000)]); bt=bt[np.isfinite(bt).all(1)&(np.abs(bt)<50).all(1)]; pt=med(cm); q=np.percentile(bt,[2.5,97.5],axis=0); part_=bt[:,0]/bt[:,2]
X=matrice(cm,'npl',['moyenne','pib','inf']); H=np.eye(len(cm))-X@np.linalg.pinv(X); r1=H@cm.fin34.to_numpy(float); r2=H@cm.perf2.to_numpy(float); rho=float(np.corrcoef(r1,r2)[0,1]); s1,s2_=r2.std(),r1.std(); gr_=np.linspace(-.9,.9,37); acme=pt[3]*s1/s2_*(rho-gr_*np.sqrt((1-rho**2)/(1-gr_**2)))
tot=estimer(c,'perf2','npl',['moyenne','pib','inf'])
R['H4']=dict(indirect=pt[0],indirect_ic=q[:,0].tolist(),direct=pt[1],direct_ic=q[:,1].tolist(),total=pt[2],total_ic=q[:,2].tolist(),part=100*pt[0]/pt[2],part_ic=(100*np.percentile(part_,[2.5,97.5])).tolist(),p_part_sup50=float((part_>.5).mean()),n_boot=len(bt),rho_annule=rho,sens=dict(rho=gr_.tolist(),acme=acme.tolist()),total_meta=tot); pr('H4',{k:v for k,v in R['H4'].items() if k!='sens'})
# ---------------------------------------------------------------- Panel bancaire
u=p[p.iso!='UMOA'].copy(); u['un']=1; PB={}
def pan(y,x,ct=(),fe=('iso','annee'),d=u,**k): return estimer(d,y,x,ct,fe,grappe='iso',se='aucune',B=9999,**k)
u['g_credits_l2']=u.groupby('iso').g_credits.shift(1); ct=['pib_l','inf_l','g_depots_l']
PB['croissance du crédit, FE pays']=pan('g_credits','npl_l',fe=('iso',)); PB['croissance du crédit, FE pays et année']=pan('g_credits','npl_l'); PB['+ contrôles']=pan('g_credits','npl_l',ct); PB['+ contrôles, hors GNB']=pan('g_credits','npl_l',ct,d=u[u.iso!='GNB']); PB['+ contrôles, hors années de jonction']=pan('g_credits','npl_l',ct,d=u[u.jonction==0])
u2=u.copy(); u2['npl_l']=u2.npl_net_l; PB['taux net de dégradation']=pan('g_credits','npl_l',ct,d=u2); PB['après 2018 (Bâle II/III)']=pan('g_credits','npl_l',ct,d=u[u.annee>=2018]); PB['avant 2018']=pan('g_credits','npl_l',ct,d=u[u.annee<2018])
PB['croissance des titres']=pan('g_titres_placement','npl_l',ct); u['d_part_titres']=u.groupby('iso').part_titres.diff(); PB['variation de la part des titres']=pan('d_part_titres','npl_l',ct); PB['marge rendement - coût']=pan('spread','npl_l',ct); PB['croissance des dépôts']=pan('g_depots','npl_l',['pib_l','inf_l'])
u['d_npl']=u.npl-u.npl_l; PB['sens inverse : crédit -> variation du taux']=pan('d_npl','g_credits_l',['pib_l','inf_l'])
# poids proportionnels à la taille des systèmes bancaires, régression robuste, influence
u['part_union']=u.credits/u.groupby('annee').credits.transform('sum'); z=u.dropna(subset=['g_credits','npl_l',*ct]).copy(); X=matrice(z,'npl_l',ct,('iso','annee')); Y=z.g_credits.to_numpy(float)
def boot_w(X,Y,w_,g,B=9999,seed=2):
    b,s,_,_=mco_grappes(Y,X,w_,g); X0=np.delete(X,1,1); m=X0@np.linalg.solve(X0.T@(w_[:,None]*X0),X0.T@(w_*Y)); G,i=np.unique(g,return_inverse=True); rng=np.random.default_rng(seed); bb,ss,_,_=mco_grappes(m[:,None]+(Y-m)[:,None]*rng.choice(WEBB,(len(G),B))[i],X,w_,g); q=stats.t.ppf(.975,len(G)-1)
    return dict(b=b[0],se=s[0],lo=b[0]-q*s[0],hi=b[0]+q*s[0],p=(1+(np.abs(bb/ss)>=abs(b[0]/s[0])).sum())/(B+1),n=len(Y),G=len(G))
PB['pondéré par la taille du système']=boot_w(X,Y,z.part_union.to_numpy(float),z.iso.to_numpy()); hu=sm.RLM(Y,X,M=sm.robust.norms.TukeyBiweight()).fit(); PB['régression robuste (Tukey)']=dict(b=float(hu.params[1]),se=float(hu.bse[1]),lo=float(hu.conf_int()[1][0]),hi=float(hu.conf_int()[1][1]),p=float(hu.pvalues[1]),n=len(Y),G=8)
inf=OLSInfluence(sm.OLS(Y,X).fit()); z['cook']=inf.cooks_distance[0]; R['panel_influence']=z.nlargest(6,'cook')[['iso','annee','npl_l','g_credits','cook']].to_dict('records'); pr('influence',R['panel_influence'])
u['gnb']=(u.iso=='GNB')*u.npl_l.fillna(0); zz=u[u.npl_l.notna()]; PB['interaction GNB (écart de pente)']=pan('g_credits','gnb',['npl_l',*ct],d=zz)
for k in ['BEN','BFA','CIV','MLI','NER','SEN','TGO']: PB['hors GNB et '+k]=pan('g_credits','npl_l',ct,d=u[~u.iso.isin(['GNB',k])])
h=u[u.iso!='GNB']; PB['hors GNB : titres']=pan('g_titres_placement','npl_l',ct,d=h); PB['hors GNB : part des titres']=pan('d_part_titres','npl_l',ct,d=h); PB['hors GNB : marge']=pan('spread','npl_l',ct,d=h); PB['hors GNB : court terme']=pan('g_credits_ct','npl_l',ct,d=h); PB['hors GNB : dépôts']=pan('g_depots','npl_l',['pib_l','inf_l'],d=h); PB['hors GNB : FE pays seulement']=pan('g_credits','npl_l',ct,('iso',),d=h); PB['hors GNB : hors jonction']=pan('g_credits','npl_l',ct,d=h[h.jonction==0]); PB['hors GNB : conjoncture courante']=pan('g_credits','npl_l',['pib','inf','g_depots_l'],d=h); PB['hors GNB : crédit retardé']=pan('g_credits','npl_l',[*ct,'g_credits_l'],d=h); PB['hors GNB : avance (placebo)']=None
h=h.copy(); h['npl_avance']=h.groupby('iso').npl.shift(-1); PB['hors GNB : avance (placebo)']=pan('g_credits','npl_avance',ct,d=h)
R['panel']=PB; pr('panel bancaire',pd.DataFrame(PB).T.round(3))
def dk(y,x,ct,d,L=2):
    """Erreurs-types de Driscoll et Kraay (1998)."""
    d=d.dropna(subset=[y,x,*ct]).sort_values('annee'); X=matrice(d,x,ct,('iso','annee')); Y=d[y].to_numpy(float); A=np.linalg.inv(X.T@X); b=A@X.T@Y; r=Y-X@b; T=sorted(d.annee.unique()); h=np.array([(X*r[:,None])[(d.annee==t).to_numpy()].sum(0) for t in T]); S0=h.T@h
    for l in range(1,L+1): G=h[l:].T@h[:-l]; S0+=(1-l/(L+1))*(G+G.T)
    V=A@S0@A*len(T)/(len(T)-1)*len(d)/(len(d)-X.shape[1]); return dict(b=float(b[1]),se=float(np.sqrt(V[1,1])),p=float(2*stats.t.sf(abs(b[1]/np.sqrt(V[1,1])),len(T)-1)),n=len(d)),r,d
R['DK'],r,d=dk('g_credits','npl_l',ct,u); d=d.assign(r=r)
# diagnostics du panel : CD de Pesaran, autocorrélation, racine unitaire, Hausman
def cd(d,k):
    q=d.pivot(index='annee',columns='iso',values=k).dropna(); T,N=q.shape; co=np.corrcoef(q.T.to_numpy()); s=np.sqrt(2*T/(N*(N-1)))*co[np.triu_indices(N,1)].sum(); return dict(CD=float(s),p=float(2*stats.norm.sf(abs(s))),T=T)
from statsmodels.tsa.stattools import adfuller
def fisher(k):
    ps=[]
    for a,z in u.groupby('iso'): x=z[k].dropna().to_numpy(); ps.append(adfuller(x,maxlag=1,regression='c',autolag='AIC')[1])
    s=-2*np.log(ps).sum(); return dict(stat=float(s),p=float(stats.chi2.sf(s,2*len(ps))),n_rej=int((np.array(ps)<.10).sum()))
rl=d.sort_values(['iso','annee']); rl['rl']=rl.groupby('iso').r.shift(1); q=rl.dropna(subset=['rl']); ar=sm.OLS(q.r,q.rl).fit(cov_type='cluster',cov_kwds={'groups':q.iso.astype('category').cat.codes})
FE=sm.OLS(u.dropna(subset=['g_credits','npl_l',*ct]).g_credits.to_numpy(),matrice(u.dropna(subset=['g_credits','npl_l',*ct]),'npl_l',ct,('iso',))).fit()
q=u.dropna(subset=['g_credits','npl_l',*ct]).copy(); 
for k in ['npl_l',*ct]: q['m_'+k]=q.groupby('iso')[k].transform('mean')
mu=sm.OLS(q.g_credits,sm.add_constant(q[['npl_l',*ct]+['m_'+k for k in ['npl_l',*ct]]])).fit(cov_type='cluster',cov_kwds={'groups':q.iso.astype('category').cat.codes}); fw=mu.f_test(np.eye(9)[5:]); 
R['panel_diag']=dict(cd_residus=cd(d,'r'),ar1=dict(rho=float(ar.params.iloc[0]),p=float(ar.pvalues.iloc[0])),shapiro_p=float(stats.shapiro(r).pvalue),ur_npl=fisher('npl'),ur_g=fisher('g_credits'),mundlak=dict(F=float(np.squeeze(fw.fvalue)),p=float(fw.pvalue)),exclusion={k:pan('g_credits','npl_l',ct,d=u[u.iso!=k])['b'] for k in ISO_} if (ISO_:=sorted(u.iso.unique())) else None)
pr('DK',R['DK']); pr('diag panel',R['panel_diag'])
# ---------------------------------------------------------------- tests multiples
ps={'H1':R['H1']['p'],'H2':H2['M2 conjoncture']['p'],'H3':H3['M2 contrôles']['p'],'panel':PB['+ contrôles']['p']}; o=sorted(ps,key=ps.get); m=0; hol={}
for k,a in enumerate(o): m=max(m,min(1,ps[a]*(len(o)-k))); hol[a]=m
R['holm']={a:[ps[a],hol[a]] for a in ps}; pr('Holm',R['holm'])
json.dump(R,open(S/'resultats.json','w'),indent=1,ensure_ascii=False,default=float)
