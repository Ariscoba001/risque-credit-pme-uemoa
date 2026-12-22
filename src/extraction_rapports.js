// À exécuter dans la console du navigateur, sur https://www.cb-umoa.org/fr/publications (pdf.js y est chargé).
// Lit un rapport annuel, reconstitue les lignes et exporte celles des annexes « Ratios caractéristiques » et « Emplois-ressources ».
const lib = window.pdfjsLib || window['pdfjs-dist/build/pdf'];
const urls = [...new Set([...document.querySelectorAll('a')].map(a => a.href).filter(h => /\.pdf/i.test(h)))];
async function lire(annee) {
  const u = urls.find(h => decodeURIComponent(h.split('/').pop()).includes(annee));
  const doc = await lib.getDocument({ data: await (await fetch(u)).arrayBuffer(), useSystemFonts: true }).promise, pages = [];
  for (let i = 1; i <= doc.numPages; i++) {
    const lignes = {};
    for (const it of (await (await doc.getPage(i)).getTextContent()).items) if (it.str.trim()) { const y = Math.round(it.transform[5] / 3); (lignes[y] = lignes[y] || []).push([it.transform[4], it.str]); }
    pages.push(Object.keys(lignes).map(Number).sort((a, b) => b - a).map(y => lignes[y].sort((a, b) => a[0] - b[0]).map(z => z[1].trim()).join(' ')));
  }
  return pages;
}
// Rapports utilisés : 2014, 2017, 2020, 2021, 2023, 2025. Le texte exporté est dans data/commission_bancaire/extrait_A.txt.
