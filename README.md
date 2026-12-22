# Risque de crédit bancaire, accès au crédit et croissance des PME dans l'UEMOA (2014-2025)

**Auteurs :** Chancelle AHOMAGNON et Ariel HOUNKPATIN, ISE 3, ENEAM. Supervision : Pr Albert HONLONKOU.
Étude complète (42 pages) : [`rapport/memoire.pdf`](rapport/memoire.pdf).

## Résultats
**Résultat principal :** les PME renoncent avant de demander. 92,5 % des entreprises contraintes n'ont déposé aucune demande de crédit, surtout à cause des garanties, des procédures et des taux.

| Hypothèse | Estimation (IC à 95 %) | p | Conclusion |
|---|---|---|---|
| H1. L'offre explique la majorité des situations sans crédit | 63,3 % (57,3 à 69,2) | < 0,001 | Corroborée, selon la définition usuelle |
| H2. Le risque bancaire accroît la contrainte | −0,44 point (−1,14 à 0,26) | 0,230 | Non corroborée |
| H3. La contrainte réduit la croissance de l'emploi | −0,004 point (−0,171 à 0,163) | 0,954 | Non corroborée |
| H4. L'effet passe surtout par la contrainte | effet indirect 0,001 (−0,09 à 0,16) | | Non corroborée |

## Limites
- Les microdonnées sont soumises à autorisation : l'analyse porte sur des groupes d'entreprises et sur les effectifs publiés.
- Huit pays et quatorze vagues : un effet réel d'un point pour H2 n'est détecté que 59 fois sur 100.
- Les résultats décrivent des associations, pas des effets causaux.

## Données
| Fichier | Contenu | Source |
|---|---|---|
| `data/wbes_uemoa_coupes.csv` | Indicateurs, erreurs-types (`_se`) et effectifs (`_n`) par taille et secteur, UEMOA | World Bank Enterprise Surveys |
| `data/wbes_brut.csv` | Mêmes indicateurs par taille, tous pays | World Bank Enterprise Surveys |
| `data/effectifs_module_credit.csv` | Nombre de réponses par modalité, 12 vagues | World Bank Microdata Library |
| `data/panel_bancaire.csv` | 8 pays et l'Union, 2012-2025 | Rapports annuels de la Commission Bancaire de l'UMOA |
| `data/wdi.csv` | PIB, inflation, crédit, créances en souffrance | World Development Indicators |

Libellés des indicateurs : `data/libelles_indicateurs.csv`. Extraction : 22 décembre 2026.

## Reproduire
```bash
pip install -r requirements.txt
python src/00_panel_bancaire.py   # texte des rapports -> panel
python src/01_base.py             # bases d'analyse
python src/02_analyse.py          # estimations et diagnostics (environ 30 s)
python src/03_figures.py          # graphiques
cd rapport && python tables.py && python protocole2tex.py && xelatex memoire.tex && xelatex memoire.tex
```
