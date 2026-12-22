"""Reprend le texte du protocole (sections 1.1, 1.2 et 1.5) et y porte les corrections issues de la vérification des sources."""
import re
P=open('protocole_texte.txt',encoding='utf8').read().split('\n§')
ED=[
("Huit ans plus tard, en juin 2026, un atelier tenu à Grand-Bassam était encore consacré à la « redynamisation » de ce dispositif (Koaci, 2026).","À la fin de 2025, il avait permis à 4 053 PME d'obtenir 118,2 milliards de FCFA (AIP, 2026), soit environ 0,3 % de l'encours des crédits de l'Union. En juin 2026, un atelier tenu à Grand-Bassam était consacré à sa « redynamisation » (Koaci, 2026)."),
("Au Bénin, 38,2 % des entreprises interrogées en 2024–2025 désignent l'accès au financement comme le principal obstacle à leurs opérations, ce qui le place au premier rang des obstacles cités (World Bank Group, 2025). Parmi celles qui n'ont pas demandé de crédit, seules 13 % déclarent ne pas en avoir besoin : les autres invoquent la complexité des procédures, le coût du crédit ou le niveau des garanties exigées.","Au Bénin, 38,2 % des entreprises interrogées en 2024-2025 désignent l'accès au financement comme le principal obstacle à leurs opérations ; la proportion atteint 41,9 % une fois appliqués les poids d'enquête. C'est le premier obstacle cité (World Bank Group, 2025). Parmi celles qui n'ont pas demandé de crédit, 13 % déclarent ne pas en avoir besoin et 60 % invoquent les procédures, le coût, les garanties, le montant ou un refus anticipé. Un quart cite une autre raison."),
("Les autorités régionales encouragent désormais l'affacturage et le crédit-bail comme sources alternatives de financement des PME (Financial Afrik, 2026).","L'affacturage et le crédit-bail, reconnus par le cadre réglementaire communautaire, sont présentés comme des sources alternatives de financement des PME (Sy, 2026)."),
("Accornero et al. (2017) montrent même que la corrélation négative entre créances en souffrance et crédit peut refléter une baisse de la demande des entreprises plutôt qu'une restriction de l'offre.","Accornero et al. (2017) montrent même que la corrélation négative entre créances en souffrance et crédit peut refléter une baisse de la demande des entreprises plutôt qu'une restriction de l'offre."),
("Le déclassement d'une créance entraîne celui de tous les encours de la même contrepartie : c'est le principe de contagion.","Le déclassement d'une créance entraîne celui de tous les encours de la même contrepartie, clientèle de détail exclue : c'est le principe de contagion."),
("vient surtout de la dégradation des entreprises et de la baisse de leur demande.","vient surtout de la dégradation des entreprises et de la baisse de leur demande. Ils ajoutent toutefois qu'une hausse soudaine et exogène de ces créances, avec les provisions qu'elle impose, peut réduire temporairement l'offre."),
("Ouedraogo (2017), sur l'ensemble des banques de l'Union entre 2000 et 2013, trouve un effet faible et positif du taux de créances en souffrance sur l'offre de crédit,","Ouedraogo (2017), sur l'ensemble des banques de l'Union entre 2000 et 2013, trouve un effet faible et positif du taux de créances en souffrance sur l'offre de crédit (coefficient de 0,045),"),
("Ce constat est établi sous réserve d'une revue systématique de la littérature, qui sera menée à l'étape suivante.","Ce constat porte sur les travaux que nous avons consultés ; il ne résulte pas d'une revue systématique."),
("Notre approche se distingue par trois choix : l'entreprise comme unité d'analyse,","Notre approche se distingue par trois choix : l'entreprise comme unité d'analyse (observée ici par groupes d'entreprises),"),
("dans un environnement d'information imparfaite, la contrainte de crédit des PME devrait relever de l'offre, par le refus ou le découragement, plutôt que de l'absence de besoin.","dans un environnement d'information imparfaite, les PME qui n'ont pas de crédit devraient l'être à cause de l'offre, par le refus ou le découragement, plutôt que par absence de besoin.")]
T='\n§'.join(P); 
for a,b in ED:
    assert a in T,a[:60]; T=T.replace(a,b)
P=T.split('\n§')
TE=['La petite et moyenne entreprise','Le risque de crédit','Les créances en souffrance','Les indicateurs de qualité du portefeuille','Dépréciation, fonds propres et solvabilité',"L'asymétrie d'information",'Les garanties','La contrainte de crédit','Le canal du crédit bancaire','La croissance des PME','Effet direct, effet indirect et médiation','Articulation des concepts']
def esc(s): return s.replace('%','\\%').replace('&','\\&').replace("'","’").replace('« ','«~').replace(' »','~»').replace(' ;','~;').replace(' :','~:').replace(' ?','~?').replace(' \\%','~\\%').replace(' milliards','~milliards').replace('38 731,6','38\\,731,6').replace('4 053','4\\,053').replace('10 888','10\\,888').replace(' et al.',' et al.')
def sec(a,b):
    i=next(k for k,p in enumerate(P) if p.startswith(a)); j=next((k for k,p in enumerate(P) if p.startswith(b)),len(P)); o=[]
    for p in P[i+1:j]:
        m=re.match(r'^1\.5\.\d\.? (.*)',p); l=re.match(r'^([a-d])\. (.*)',p)
        if m and m[1]=='Revue théorique': o.append('Le graphique~\\ref{g:cadre} résume cet enchaînement.\n\n\\input{tex/cadre}')
        if m: o.append('\\subsection{'+esc(m[1])+'}'); continue
        if l: o.append('\\subsubsection*{'+l[1]+'. '+esc(l[2])+'}'); continue
        # titres courants fondus dans les paragraphes
        q=p
        for t in TE:
            q=re.sub(r'(^|(?<=\. )|(?<=\) )|(?<=[a-z]\. ))'+re.escape(t)+r' (?=[A-ZÉ])',lambda _: '\n@@'+t+'@@ ',q)
        for x in q.split('\n'):
            x=x.strip()
            if not x: continue
            m=re.match(r'@@(.*?)@@ (.*)',x)
            o.append(('\\notion{'+esc(m[1])+'} '+esc(m[2])) if m else (('\\textbf{'+esc(x)+'}') if re.match('^(Premièrement|Deuxièmement|Troisièmement),',x) and len(x)<170 else ('\\question{'+esc(x)+'}' if x.startswith('« Dans quelle') else esc(x))))
    return '\n\n'.join(o)+'\n'
open('tex/s11.tex','w').write(sec('1.1.','1.2.')); open('tex/s12.tex','w').write(sec('1.2.','1.3. ')); open('tex/s15.tex','w').write(sec('1.5. ','ZZZ'))
