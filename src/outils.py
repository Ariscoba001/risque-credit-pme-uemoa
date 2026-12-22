"""Estimateurs communs : méta-régression REML, erreurs-types par grappes, bootstrap sauvage (Webb), permutation, probit groupé."""
import numpy as np, pandas as pd
from scipy import stats, optimize
WEBB=np.array([-np.sqrt(1.5),-1,-np.sqrt(.5),np.sqrt(.5),1,np.sqrt(1.5)])
def reml(y,X,v):
    def f(lt):
        w=1/(v+np.exp(lt));A=X.T@(w[:,None]*X);b=np.linalg.pinv(A)@(X.T@(w*y));r=y-X@b
        return .5*(-np.log(w).sum()+np.linalg.slogdet(A)[1]+(w*r*r).sum())
    t=np.exp(optimize.minimize_scalar(f,bounds=(-8,9),method='bounded').x);return t if t>1e-2 else 0.
def matrice(d,x,ctrl=(),fe=()):
    C=[np.ones(len(d))]+[d[z].to_numpy(float) for z in (x,*ctrl)]
    for f in fe: C+=list(pd.get_dummies(d[f],drop_first=True).to_numpy(float).T)
    X=np.column_stack(C);garde=[0,1]
    for j in range(2,X.shape[1]):
        if np.linalg.matrix_rank(X[:,garde+[j]])==len(garde)+1: garde.append(j)
    return X[:,garde]
def mco_grappes(Y,X,w,g):
    """Y : n x B. Renvoie coefficient et t de la 2e colonne pour chaque colonne de Y (erreurs-types CR1)."""
    Y=Y if Y.ndim==2 else Y[:,None];n,k=X.shape;A=np.linalg.inv(X.T@(w[:,None]*X));be=A@(X.T@(w[:,None]*Y));r=Y-X@be
    G=np.unique(g);h=(X@A[:,1])*w;S=sum(((h[g==u][:,None]*r[g==u]).sum(0))**2 for u in G)
    return be[1],np.sqrt(S*len(G)/(len(G)-1)*(n-1)/(n-k)),be,r
def estimer(d,y,x,ctrl=(),fe=(),grappe='iso',B=9999,se=None,seed=1,tau=True):
    se=se or y+'_se';cols=[y,x,*ctrl,*fe,grappe]+([se] if se in d else []);d=d.dropna(subset=cols).copy()
    X=matrice(d,x,ctrl,fe);Y=d[y].to_numpy(float);g=d[grappe].to_numpy()
    if se in d and tau: v=np.maximum(d[se].to_numpy(float),.25)**2;t2=reml(Y,X,v);w=1/(v+t2)
    else: t2=np.nan;w=np.ones(len(d))
    b,s,_,r=mco_grappes(Y,X,w,g);b,s=b[0],s[0];G,inv=np.unique(g,return_inverse=True);t=b/s
    X0=np.delete(X,1,1);b0=np.linalg.inv(X0.T@(w[:,None]*X0))@(X0.T@(w*Y));m=X0@b0;rng=np.random.default_rng(seed)
    p=np.nan
    if B:
        ex=0
        for bl in range(0,B,2000):
            k=min(2000,B-bl);bb,ss,_,_=mco_grappes(m[:,None]+(Y-m)[:,None]*rng.choice(WEBB,(len(G),k))[inv],X,w,g);ex+=(np.abs(bb/ss)>=abs(t)-1e-12).sum()
        p=(ex+1)/(B+1)
    q=stats.t.ppf(.975,len(G)-1)
    return dict(b=b,se=s,lo=b-q*s,hi=b+q*s,p=p,p_t=2*stats.t.sf(abs(t),len(G)-1),n=len(d),vagues=int(d.vague.nunique()) if 'vague' in d else None,G=len(G),tau2=t2,mde=(q+stats.t.ppf(.8,len(G)-1))*s)
def pool(y,s):
    y=np.asarray(y,float);s=np.asarray(s,float);k=np.isfinite(y)&np.isfinite(s);y,s=y[k],s[k];v=np.maximum(s,.25)**2;X=np.ones((len(y),1));t2=reml(y,X,v);w=1/(v+t2);m=(w*y).sum()/w.sum()
    e=np.sqrt((w*(y-m)**2).sum()/((len(y)-1)*w.sum()));q=stats.t.ppf(.975,len(y)-1);Q=((y-(y/v).sum()/(1/v).sum())**2/v).sum();return dict(m=m,se=e,lo=m-q*e,hi=m+q*e,k=len(y),tau=float(np.sqrt(t2)),I2=max(0,100*(Q-len(y)+1)/Q))
def probit_groupe(d,succes,total,X,g):
    """Probit sur données groupées (équivalent exact d'un probit individuel à covariables de groupe), variance par grappes."""
    s,n=d[succes].to_numpy(float),d[total].to_numpy(float)
    f=lambda b:-(s*stats.norm.logcdf(X@b)+(n-s)*stats.norm.logcdf(-X@b)).sum()
    b=optimize.minimize(f,np.zeros(X.shape[1]),method='BFGS').x
    for _ in range(50):
        e=X@b;p=stats.norm.cdf(e);ph=stats.norm.pdf(e);W=n*ph**2/(p*(1-p));z=(s-n*p)*ph/(p*(1-p));H=np.linalg.inv(X.T@(W[:,None]*X));db=H@(X.T@z);b=b+db
        if abs(db).max()<1e-10: break
    e=X@b;p=stats.norm.cdf(e);ph=stats.norm.pdf(e);z=(s-n*p)*ph/(p*(1-p));G=np.unique(g);M=sum(np.outer(q,q) for q in [X[g==u].T@z[g==u] for u in G])
    V=len(G)/(len(G)-1)*H@M@H;a=(n*ph).sum()/n.sum();return dict(b=b[1],se=np.sqrt(V[1,1]),ame=100*a*b[1],ame_se=100*a*np.sqrt(V[1,1]),coef=b,ll=-f(b),G=len(G),n=int(n.sum()))
