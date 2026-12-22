"""Reconstitue le panel bancaire pays x année à partir du texte des rapports annuels de la Commission Bancaire de l'UMOA.
Entrée : data/commission_bancaire/extrait_*.txt (lignes des annexes statistiques). Sortie : data/panel_bancaire_long.csv et panel_bancaire.csv"""
import re, glob, itertools, pathlib, pandas as pd
B=pathlib.Path(__file__).resolve().parents[1]
PAYS={'BENIN':'BEN','BURKINA':'BFA','COTED':'CIV','GUINEE':'GNB','MALI':'MLI','NIGER':'NER','SENEGAL':'SEN','TOGO':'TGO','UMOA':'UMOA'}
MONT={r'1\. CREDITS':'credits',r'a\) Crédits à court':'credits_ct',r'e\) Crédits en souffrance':'cds_net',r'1\. DEPOTS ET EMP':'depots',r'2\. CAPITAUX PROPRES':'fonds_propres',
      r'[ab]\) Titres de placement':'titres_placement',r"[bc]\) Titres d'invest":'titres_invest',r'3\. PRODUIT NET BANCAIRE':'pnb',r'\*\*\* E M P L O I S N':'emplois'}
TAUX={'TAUX BRUT DE D':'npl','TAUX NET DE D':'npl_net','TAUX DE PROVIS':'provisionnement','COUT DES CAP':'cout_ressources','RENDEMENT DES':'rendement_prets','MARGE GLO':'marge',
      "COEFFICIENT NET D'EXP":'coef_exploitation','EFFORT NET':'effort_prov','TAUX DE MARGE N':'marge_nette','COEFFICIENT DE RENT':'roe'}
def montants(s):
    """'1 578 488 2 049 012 2 116 270 3,3%' -> 3 nombres : découpage des groupes de 3 chiffres dont la variation colle à la variation imprimée."""
    var=[float(x.replace(' ','').replace(',','.')) for x in re.findall(r'(-?\d[\d ]*(?:,\d+)?)%',re.sub(r'(?<=\d{3}) (?=-?\d+(?:,\d+)?%)','|',s))]
    corps=re.sub(r'\s-?\d+(?:,\d+)?%.*$','',' '+s).strip()
    tk=corps.split()
    if not tk or any(not re.fullmatch(r'-?\d{1,3}|\d{1,3}',t) for t in tk): return None
    sol=[]
    for i,j in itertools.combinations(range(1,len(tk)),2):
        g=[tk[:i],tk[i:j],tk[j:]]
        if any(any(len(t)!=3 for t in x[1:]) or (len(x)>1 and x[0].lstrip('-').startswith('0')) for x in g): continue
        v=[int(''.join(x)) for x in g];e=0
        if v[1] and var: 
            u=[100*(v[1]/v[0]-1) if v[0] else 9e9,100*(v[2]/v[1]-1)]
            e=abs(u[1]-var[-1])+(abs(u[0]-var[0]) if len(var)>1 else 0)
        sol.append((e,v))
    if not sol: return None
    sol.sort(key=lambda z:z[0]);return sol[0]
R=[];pb=[]
for f in sorted(glob.glob(str(B/'data/commission_bancaire/extrait_*.txt'))):
    bloc=None
    L=open(f,encoding='utf8').read().split('\n')
    for k,l in enumerate(L):
        if l.startswith('@'):
            an,pg,t=l[1:].split('|',2);t0=re.sub(r'[^A-Z]','',t.split('Annexe')[0].upper().replace('É','E'))
            bloc=None if 'SFD' in t else next((c for m,c in PAYS.items() if m in t0),None);an=int(an);yr=[an-2,an-1,an];continue
        if bloc is None or l.startswith('#'): continue
        for m,c in TAUX.items():
            if l.startswith(m):
                z=re.findall(r'(-?\d+(?:,\d+)?)%',l)
                if len(z)>=3: R+= [(an,int(pg),bloc,y,c,float(q.replace(',','.')),0.) for y,q in zip(yr,z)]
                else: pb.append((an,bloc,l))
        for m,c in MONT.items():
            q=re.match(m,l)
            if q:
                s=re.sub(r'^.*?(\(.*?\)|EMPRUNTS|CREDITS|ASSIMILEES|terme|souffrance|placement|investissement|\*\*\*(?=\s-?\d))','',l,count=1);s=re.sub(r'^[^\d-]*(\([^)]*\))?[^\d-]*','',s)
                r=montants(s)
                if (r is None or r[0]>1.5):
                    v=' '.join(re.findall(r'-?\d+(?:,\d+)?%',l))
                    for kk in (k+1,k-1):
                        if 0<=kk<len(L) and re.fullmatch(r'[-\d ]+',L[kk].strip()):
                            r2=montants(L[kk].strip()+' '+v)
                            if r2 and (r is None or r2[0]<r[0]): r=r2
                if r and r[0]<1.5: R+=[(an,int(pg),bloc,y,c,float(v),r[0]) for y,v in zip(yr,r[1])]
                else: pb.append((an,bloc,l,r))
long=pd.DataFrame(R,columns=['rapport','page_pdf','iso','annee','variable','valeur','ecart']).drop_duplicates(['rapport','iso','annee','variable'])
long.to_csv(B/'data/panel_bancaire_long.csv',index=False)
if __name__=='__main__':
    print(len(long),'valeurs ;',len(pb),'lignes non lues');[print('  ',p) for p in pb[:40]]
    x=long[long.variable.isin(['npl','credits','fonds_propres'])].pivot_table(index=['iso','annee'],columns=['variable','rapport'],values='valeur');pd.set_option('display.width',250,'display.max_rows',200,'display.max_columns',40);print(x['npl'].to_string())
