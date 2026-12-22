"""Graphiques du mémoire."""
import pathlib, json, os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
try: exec(open(os.environ["CS_PLUGINS"]+"/claude-science/skills/sci-core-figure-style/kernel.py","rb").read())
except (KeyError,OSError):
    apply_figure_style=check_figure=lambda *a,**k:None
B=pathlib.Path(__file__).resolve().parents[1]; D=B/'data'; F=B/'rapport'/'figures'; F.mkdir(parents=True,exist_ok=True)
R=json.load(open(B/'resultats/resultats.json')); w=pd.read_csv(D/'base_uemoa.csv'); f=pd.read_csv(D/'base_effectifs.csv'); p=pd.read_csv(D/'panel_bancaire.csv'); sp=pd.read_csv(B/'resultats/courbe_specification.csv')
apply_figure_style(font='Liberation Serif',sizes=(10,9,8.5)); plt.rcParams.update({'axes.formatter.use_locale':False,'font.family':'serif','font.serif':['Liberation Serif']})
BL,CL,OR,GR='#1F4E79','#7FA8CF','#C55A11','#6B6B6B'
N={'BEN':'Bénin','BFA':'Burkina Faso','CIV':"Côte d'Ivoire",'GNB':'Guinée-Bissau','MLI':'Mali','NER':'Niger','SEN':'Sénégal','TGO':'Togo'}; nom=lambda v:N[v[:3]]+' '+v[-4:]
def fin(fig,n): fig.savefig(F/n); print(n); check_figure(fig,str(F/n),final_width_in=6.3,min_pt=7,pictures=False); plt.close(fig)
vg=lambda ax,x=True: [getattr(ax,'xaxis' if x else 'yaxis').set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,_:f'{v:g}'.replace('.',',').replace('-','−')))]
# 1. taux brut par pays
fig,A=plt.subplots(2,4,figsize=(6.3,3.7),sharex=True,sharey=True,layout='constrained'); u=p[p.iso=='UMOA']
for ax,(k,n) in zip(A.flat,N.items()):
    q=p[p.iso==k]; ax.plot(u.annee,u.npl,color='#A9A9A9',ls='--',lw=1.2); ax.plot(q.annee,q.npl,color=BL,lw=1.8); s=w[(w.coupe==0)&(w.iso==k)]; ax.plot(s.annee-1,s.npl,'o',color=OR,ms=5); ax.set_title(n); ax.set_ylim(0,45); ax.set_xticks([2012,2018,2025],["2012","2018","2025"]); ax.set_xlim(2011,2026); ax.grid(axis='y',color='#E5E5E5',lw=.6)
fig.supylabel('Taux brut de dégradation (%)',fontsize=10)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([],[],color=BL,lw=1.8,label='Pays'),Line2D([],[],color='#A9A9A9',ls='--',label="Ensemble de l'Union"),Line2D([],[],color=OR,marker='o',ls='',label="Année précédant une enquête")],loc='outside lower center',ncols=3); fin(fig,'g1_npl_pays.png')
# 2. crédit et titres
fig,A=plt.subplots(1,2,figsize=(6.3,2.7),layout='constrained'); ax=A[0]; ax.plot(u.annee,u.part_credits,color=BL,marker='o',ms=3.5); ax.plot(u.annee,u.part_titres,color=OR,marker='s',ms=3.5); ax.set_ylim(0,80); ax.set_ylabel('Part des emplois nets (%)'); ax.text(2016,69,'Crédits',color=BL); ax.text(2015.5,31,'Titres de placement',color=OR); ax.grid(axis='y',color='#E5E5E5',lw=.6); ax.set_xticks([2012,2016,2020,2025])
ax=A[1]; ax.plot(u.annee,u.npl,color=BL,marker='o',ms=3.5); ax.plot(u.annee,u.npl_net,color=CL,marker='s',ms=3.5,mec=BL); ax.set_ylim(0,20); ax.set_yticks([0,5,10,15,20]); ax.set_ylabel('Taux de dégradation (%)'); ax.text(2016.3,14.4,'Taux brut',color=BL); ax.text(2016.3,2.6,'Taux net',color='#3F6C96'); ax.grid(axis='y',color='#E5E5E5',lw=.6); ax.set_xticks([2012,2016,2020,2025]); fin(fig,'g2_banques.png')
# 3. situation des PME face au crédit
e=w[w.coupe==0].copy(); e['reste']=100-e.fin23-e.fin24-e.fin20; e=e.sort_values('fin34'); fig,ax=plt.subplots(figsize=(6.3,4.1),layout='constrained'); g=np.zeros(len(e))
for k,l,c,h in [('fin23','Totalement contrainte',BL,None),('fin24','Partiellement contrainte',CL,None),('reste','Autre situation (servie ou non classée)','#E3E3E3',None),('fin20','Sans besoin de crédit','#FFFFFF','////')]: ax.barh([nom(v) for v in e.vague],e[k],left=g,color=c,label=l,hatch=h,edgecolor='#808080' if h else 'white',lw=.6); g+=e[k].to_numpy()
for y,(a,b) in enumerate(zip(e.fin34,e.fin23)): ax.text(a-1.2,y,f'{a:.0f}',ha='right',va='center',fontsize=8.5,color='black')
ax.set_xlim(0,100); ax.set_xlabel("Part des entreprises (%), pondérée"); fig.legend(loc='outside lower center',ncols=2); fin(fig,'g3_situation.png')
# 4. raisons
s=R['raisons']; L={'r_besoin':'Pas besoin de crédit','r_procedures':'Procédures trop complexes','r_taux':"Taux d'intérêt défavorables",'r_garanties':'Garanties trop élevées','r_montant':'Montant ou durée insuffisants','r_refus_anticipe':'Refus anticipé','r_autre':'Autre raison'}; o=sorted(L,key=lambda k:s[k]['agrege']); fig,ax=plt.subplots(figsize=(6.3,2.8),layout='constrained')
for i,k in enumerate(o): c=GR if k in('r_besoin','r_autre') else BL; ax.plot([s[k]['lo'],s[k]['hi']],[i,i],color=c,lw=1.6); ax.plot(s[k]['agrege'],i,'o' if c==BL else 'D',color=c,ms=6); ax.text(s[k]['hi']+1,i,f"{s[k]['agrege']:.1f}".replace('.',',')+' %',va='center',fontsize=9)
ax.set_yticks(range(7),[L[k] for k in o]); ax.set_xlim(0,50); ax.set_xlabel("Part des entreprises n'ayant pas demandé de crédit (%), intervalle à 95 %"); ax.grid(axis='x',color='#E5E5E5',lw=.6); fin(fig,'g4_raisons.png')
# 5. part de l'offre
e=w[w.coupe==0].sort_values('offre'); fig,ax=plt.subplots(figsize=(6.3,3.9),layout='constrained'); y=np.arange(len(e)); ax.axvline(50,color=OR,ls='--',lw=1.2); ax.hlines(y,e.offre-1.96*e.offre_se,e.offre+1.96*e.offre_se,color=BL,lw=1.6); ax.plot(e.offre,y,'o',color=BL,ms=5); h=R['H1']['vagues']; ax.hlines(-1.5,h['lo'],h['hi'],color='black',lw=2); ax.plot(h['m'],-1.5,'D',color='black',ms=7); ax.set_yticks([-1.5,*y],['Moyenne des vagues (PME)',*[nom(v) for v in e.vague]]); ax.set_xlim(35,100); ax.set_ylim(-2.3,len(e)-.2); ax.text(50.7,len(e)-.75,'seuil de H1 : 50 %',color=OR,fontsize=9); ax.set_xlabel("Part de l'offre parmi les entreprises non servies (%)"); ax.grid(axis='x',color='#EEEEEE',lw=.6); fin(fig,'g5_offre.png')
# 6. H2
c=w[(w.coupe==2)&(w.grande==0)]; fig,A=plt.subplots(1,2,figsize=(6.3,3.1),layout='constrained'); ax=A[0]
for m,mk,co,l in [(0,'o',BL,'Petites (5-19)'),(1,'s',OR,'Moyennes (20-99)')]:
    d=c[c.moyenne==m]; ax.errorbar(d.npl,d.fin34,yerr=1.96*d.fin34_se,fmt='none',ecolor=co,alpha=.25,lw=1); ax.plot(d.npl,d.fin34,mk,color=co,ms=5,label=l); X=np.column_stack([np.ones(len(d)),d.npl]); q=1/(d.fin34_se**2+60); b=np.linalg.solve(X.T@(q.to_numpy()[:,None]*X),X.T@(q*d.fin34).to_numpy()); xx=np.array([3,30]); ax.plot(xx,b[0]+b[1]*xx,color=co,lw=1.2,ls='-' if m==0 else '--')
ax.set_xlabel("Taux brut de dégradation, année t − 1 (%)"); ax.set_ylabel('PME contraintes (%)'); ax.set_ylim(0,105); ax.set_xlim(2,31); ax.legend(loc='upper center',ncols=2,columnspacing=.8,handletextpad=.2); ax.set_title('a) Niveaux, 28 cellules')
ax=A[1]; d=pd.DataFrame(R['diff']); ax.axhline(0,color='#BBBBBB',lw=.8); ax.axvline(0,color='#BBBBBB',lw=.8); ax.errorbar(d.d_npl,d.d_c,yerr=1.96*d.se,fmt='o',color=BL,ms=5,lw=1.1); 
for _,r in d.iterrows():
    bas=r.iso=='CIV'; ax.text(r.d_npl,r.d_c+(-1.96*r.se-2 if bas else 1.96*r.se+1.5),N[r.iso],ha='center',va='top' if bas else 'bottom',fontsize=9)
ax.set_xlim(-21,21); ax.set_ylim(-25,50); ax.set_xlabel('Variation du taux de dégradation (points)'); ax.set_ylabel('Variation de la contrainte (points)'); ax.set_title('b) Variation entre deux vagues, 6 pays'); fin(fig,'g6_h2.png')
# 7. courbe de spécification
s=sp.sort_values('b').reset_index(drop=True); fig,ax=plt.subplots(figsize=(6.3,2.7),layout='constrained'); ax.vlines(s.index,s.lo,s.hi,color='#D5DFEA',lw=1); z=s.p_t<.05; ax.plot(s.index[~z],s.b[~z],'.',color=CL,ms=3.5,label='p ≥ 0,05'); ax.plot(s.index[z],s.b[z],'.',color=BL,ms=5,label='p < 0,05 (test de Student)'); ax.axhline(0,color='black',lw=.8); ax.set_ylim(-4,4); ax.set_xlabel(f'{len(s)} spécifications, classées par coefficient'); ax.set_ylabel('Effet (points)'); vg(ax,False); ax.legend(loc='upper left',markerscale=2); fin(fig,'g7_specifications.png')
# 8. H3
fig,ax=plt.subplots(figsize=(6.3,3),layout='constrained')
for m,mk,co,l in [(0,'o',BL,'Petites (5-19)'),(1,'s',OR,'Moyennes (20-99)')]: d=c[c.moyenne==m]; ax.errorbar(d.fin34,d.perf2,yerr=1.96*d.perf2_se,fmt='none',ecolor=co,alpha=.3,lw=1); ax.plot(d.fin34,d.perf2,mk,color=co,ms=5,label=l)
ax.axhline(0,color='#BBBBBB',lw=.8); ax.set_xlabel('PME contraintes (%)'); ax.set_ylabel("Croissance annuelle de l'emploi (%)"); ax.legend(loc='lower left',ncols=2); ax.set_ylim(-9,24); ax.set_xlim(5,90); fin(fig,'g8_h3.png')
# 9. panel bancaire
K=[('croissance du crédit, FE pays et année','Effets fixes pays et année'),('+ contrôles','+ contrôles (modèle de référence)'),('pondéré par la taille du système','Pondéré par la taille du système'),('régression robuste (Tukey)','Régression robuste (Tukey)'),('+ contrôles, hors GNB','Hors Guinée-Bissau'),('hors GNB et BEN','Hors Guinée-Bissau et Bénin'),('hors GNB : crédit retardé','Hors Guinée-Bissau, crédit retardé'),('hors GNB : avance (placebo)','Hors Guinée-Bissau, taux futur (placebo)')]; fig,ax=plt.subplots(figsize=(6.3,3),layout='constrained')
for i,(k,l) in enumerate(K[::-1]): r=R['panel'][k]; co=OR if 'placebo' in k else BL; ax.plot([r['lo'],r['hi']],[i,i],color=co,lw=1.6); ax.plot(r['b'],i,'D' if co==OR else 'o',color=co,ms=6)
ax.axvline(0,color='black',lw=.8); ax.set_yticks(range(len(K)),[l for _,l in K[::-1]]); vg(ax); ax.set_xlabel("Effet d'un point de taux de dégradation sur la croissance du crédit (points)"); ax.grid(axis='x',color='#EEEEEE',lw=.6); fin(fig,'g9_panel.png')
# 10. sensibilité
q=R['H4']['sens']; fig,ax=plt.subplots(figsize=(6.3,2.4),layout='constrained'); ax.plot(q['rho'],q['acme'],color=BL); ax.axhline(0,color='black',lw=.8); ax.axvline(0,color='#BBBBBB',lw=.8,ls='--'); ax.set_xlabel("Corrélation ρ entre les erreurs des deux équations"); ax.set_ylabel('Effet indirect (points)'); vg(ax); vg(ax,False); ax.margins(.04); fin(fig,'g10_sensibilite.png')
