<title>Chalet contemporain exemple</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<script type="module" src="https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
<style>
/* Mise en page : dossier de dessins — bandeau de projet, onglets de feuilles, feuille de papier sur table, fiche technique en marge. */
:root {
  --table: #eceeea;      /* table à dessin */
  --surface: #f8f9f6;    /* panneaux */
  --papier: #ffffff;     /* la feuille reste blanche dans les deux thèmes */
  --encre: #1d2321;
  --graphite: #59625e;
  --filet: #cfd4cf;
  --accent: #1f5f7b;     /* bleu de vitrage du plan */
  --accent-doux: #dbe8ee;
  --attention: #8a5a12;
  --f-titre: "IBM Plex Sans Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif;
  --f-texte: "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
  --f-donnees: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --table: #151918; --surface: #1d2321; --papier: #ffffff; --encre: #e6ebe8; --graphite: #a3ada8;
    --filet: #343c39; --accent: #7fb6cf; --accent-doux: #213640; --attention: #d9a24b; color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --table: #151918; --surface: #1d2321; --papier: #ffffff; --encre: #e6ebe8; --graphite: #a3ada8;
  --filet: #343c39; --accent: #7fb6cf; --accent-doux: #213640; --attention: #d9a24b; color-scheme: dark;
}
* { box-sizing: border-box; }
body {
  background: var(--table); color: var(--encre); font: 15px/1.55 var(--f-texte);
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 20px 40px;
}
.cadre { max-width: 1240px; margin: 0 auto; display: grid; gap: 18px; }
header.projet { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 14px 24px;
  border-bottom: 2px solid var(--encre); padding-bottom: 14px; }
.projet .bloc { min-width: 0; }
.sur-titre { font: 500 12px/1.3 var(--f-donnees); letter-spacing: .08em; text-transform: uppercase; color: var(--graphite); }
h1 { font: 600 clamp(26px, 4vw, 38px)/1.1 var(--f-titre); margin: 6px 0 6px; text-wrap: balance; letter-spacing: .01em; }
.meta { display: flex; flex-wrap: wrap; gap: 6px 18px; font: 13px/1.4 var(--f-donnees); color: var(--graphite); }
.meta b { color: var(--encre); font-weight: 500; }
button, .btn { font: 500 14px/1 var(--f-texte); color: var(--encre); background: var(--surface); border: 1px solid var(--filet);
  border-radius: 4px; padding: 9px 13px; cursor: pointer; min-height: 38px; }
button:hover { border-color: var(--graphite); }
button:focus-visible, input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
button.primaire { background: var(--accent); border-color: var(--accent); color: var(--papier); }
:root[data-theme="dark"] button.primaire { color: #0f1a1f; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) button.primaire { color: #0f1a1f; } }
.telech { display: grid; gap: 6px; justify-items: start; }
.etat { font: 12px/1.4 var(--f-donnees); color: var(--graphite); min-height: 1.4em; }
.etat.erreur { color: var(--attention); }
nav.onglets { display: flex; gap: 0; border-bottom: 1px solid var(--filet); overflow-x: auto; }
nav.onglets [role="tab"] { border: 0; border-bottom: 3px solid transparent; border-radius: 0; background: none;
  font: 600 15px/1 var(--f-titre); letter-spacing: .06em; text-transform: uppercase; padding: 12px 16px; color: var(--graphite); }
nav.onglets [role="tab"][aria-selected="true"] { color: var(--encre); border-bottom-color: var(--accent); }
.disposition { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 20px; align-items: start; }
@media (max-width: 900px) { .disposition { grid-template-columns: minmax(0, 1fr); } }
[hidden] { display: none !important; }
.panneau { min-width: 0; display: grid; gap: 12px; align-content: start; }
.barre { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.barre .sep { flex: 1 1 auto; }
.groupe { display: inline-flex; flex-wrap: wrap; gap: 0; }
.groupe button { border-radius: 0; margin-left: -1px; }
.groupe button:first-child { border-radius: 4px 0 0 4px; margin-left: 0; }
.groupe button:last-child { border-radius: 0 4px 4px 0; }
.groupe button[aria-pressed="true"] { background: var(--accent-doux); border-color: var(--accent); color: var(--encre); position: relative; }
.feuille { position: relative; background: var(--papier); border: 1px solid var(--filet); aspect-ratio: 22 / 17; max-width: 100%;
  overflow: hidden; box-shadow: 0 1px 0 var(--filet), 0 10px 24px -18px rgba(0,0,0,.35); touch-action: pan-y; cursor: grab; }
.feuille.zoom { touch-action: none; }
.feuille:fullscreen { aspect-ratio: auto; border: 0; }
.feuille svg { display: block; width: 100%; height: 100%; }
.feuille svg.cachee { display: none; }
.feuille[data-mode="ecran"] { background: #1b1f24; border-color: #3a424a; }
.feuille[data-mode="ecran"] svg rect.fond { fill: #1b1f24; }
__CSSFEUILLES__
.astuce { font: 12px/1.4 var(--f-donnees); color: var(--graphite); }
model-viewer:fullscreen { height: 100%; }
model-viewer { display: block; width: 100%; height: clamp(380px, 68vh, 760px); max-width: 100%; background: linear-gradient(var(--surface), var(--table));
  border: 1px solid var(--filet); --poster-color: transparent; }
.calques { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 4px 14px; font-size: 13.5px; }
.calques label { display: flex; align-items: center; gap: 8px; min-width: 0; }
.calques .pastille { width: 12px; height: 12px; border-radius: 2px; flex: none; border: 1px solid var(--graphite); }
.calques span.n { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
aside.fiche { display: grid; gap: 16px; background: var(--surface); border: 1px solid var(--filet); padding: 16px; border-radius: 4px; min-width: 0; }
aside h2, .panneau h2 { font: 600 14px/1.2 var(--f-titre); letter-spacing: .08em; text-transform: uppercase; margin: 0; }
dl.tech { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; margin: 0; font-size: 13.5px; }
dl.tech dt { color: var(--graphite); }
dl.tech dd { margin: 0; font: 13px/1.5 var(--f-donnees); text-align: right; font-variant-numeric: tabular-nums; }
.note { font-size: 13.5px; color: var(--graphite); display: grid; gap: 6px; }
.note p { margin: 0; }
.mention { font: 500 12px/1.4 var(--f-donnees); text-transform: uppercase; letter-spacing: .05em; color: var(--attention);
  border: 1px solid currentColor; padding: 8px 10px; border-radius: 3px; }
.prix { display: grid; gap: 4px; padding: 16px; border: 1px solid var(--filet); background: var(--surface); border-radius: 4px; }
.prix .total { font: 600 clamp(28px, 5vw, 40px)/1.05 var(--f-titre); font-variant-numeric: tabular-nums; }
.prix .sous { font: 13px/1.4 var(--f-donnees); color: var(--graphite); }
.tableau { overflow-x: auto; border: 1px solid var(--filet); border-radius: 4px; background: var(--surface); }
table { border-collapse: collapse; width: 100%; font-size: 14px; }
th, td { padding: 8px 12px; text-align: left; border-bottom: 1px solid var(--filet); vertical-align: top; }
th { font: 600 12px/1.3 var(--f-titre); letter-spacing: .07em; text-transform: uppercase; color: var(--graphite); }
td.n, th.n { text-align: right; font-family: var(--f-donnees); font-variant-numeric: tabular-nums; white-space: nowrap; }
tr.fort td { font-weight: 600; border-top: 2px solid var(--encre); }
.deux { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 16px; }
.illustration { margin: 0; display: grid; gap: 6px; }
.illustration img { display: block; width: 100%; height: auto; border-radius: 4px; border: 1px solid var(--filet); }
.illustration figcaption { font: 12px/1.45 var(--f-texte); color: var(--graphite); }
button:disabled { opacity: .5; cursor: not-allowed; }
.deux > * { min-width: 0; }
ul.liste { margin: 0; padding-left: 18px; display: grid; gap: 4px; font-size: 14px; }
.question { border-left: 3px solid var(--accent); padding: 10px 14px; background: var(--accent-doux); border-radius: 0 4px 4px 0; font-size: 14px; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>

<div class="cadre">
  <header class="projet">
    <div class="bloc">
      <div class="sur-titre">Entreprise Exemple · Dossier d'exemple · Émission 0 · 4 novembre 2026</div>
      <h1>Chalet contemporain, 123 rue des Érables</h1>
      <div class="meta"><span>Clients <b>Marie Tremblay / Jean Gagnon</b></span><span>Ville-Exemple (QC)</span>
        <span>RDC <b>1 508 pi²</b></span><span>Faîtage <b>+25'-5"</b> du sol</span></div>
    </div>
    <div class="telech">
      <button id="btn-zip" class="primaire" type="button">Télécharger l'archive (.zip, __ZIPSIZE__)</button>
      <div id="etat-zip" class="etat" role="status">DXF, PDF, GLB, estimation et scripts.</div>
    </div>
  </header>

  <nav class="onglets" role="tablist" aria-label="Vues du dossier">
    <button role="tab" id="t-plan" aria-controls="p-plan" aria-selected="true" type="button">Plan</button>
    <button role="tab" id="t-3d" aria-controls="p-3d" aria-selected="false" type="button">3D</button>
    <button role="tab" id="t-estimation" aria-controls="p-estimation" aria-selected="false" type="button">Estimation</button>
  </nav>

  <div class="disposition">
    <main class="panneau">
      <section id="p-plan" role="tabpanel" aria-labelledby="t-plan" class="panneau">
        <div class="barre">
          <div class="groupe" id="feuilles" aria-label="Feuilles">
__BOUTONS__
          </div>
          <span class="sep"></span>
          <div class="groupe">
            <button type="button" id="z-moins" aria-label="Zoom arrière">−</button>
            <button type="button" id="z-plus" aria-label="Zoom avant">+</button>
            <button type="button" id="z-ajuster">Ajuster</button>
            <button type="button" id="z-plein">Plein écran</button>
          </div>
          <span class="sep"></span>
          <div class="groupe">
            <button type="button" id="mode-ecran" aria-pressed="false" title="Fond sombre et couleurs des calques, comme dans un logiciel de DAO">Écran CAO</button>
          </div>
        </div>
        <div class="feuille" id="feuille">__SVGS__</div>
        <div class="astuce">Ctrl + molette ou pincement pour zoomer · glisser pour déplacer · la molette seule fait défiler la page</div>
      </section>

      <section id="p-3d" role="tabpanel" aria-labelledby="t-3d" class="panneau" hidden>
        <div class="barre">
          <div class="groupe" id="vues" aria-label="Points de vue">
            <button type="button" data-o="0deg 75deg 75%">Façade (sud)</button>
            <button type="button" data-o="180deg 75deg 75%">Arrière (nord)</button>
            <button type="button" data-o="-90deg 75deg 75%">Ouest</button>
            <button type="button" data-o="90deg 75deg 75%">Est</button>
            <button type="button" data-o="0deg 0.5deg 80%">Dessus</button>
          </div>
          <span class="sep"></span>
          <div class="groupe" id="rendus" aria-label="Rendu">
            <button type="button" data-r="maquette" aria-pressed="true">Maquette</button>
            <button type="button" data-r="code" aria-pressed="false">Couleurs des calques</button>
          </div>
          <button type="button" id="b-toit" aria-pressed="false">Masquer le toit</button>
          <button type="button" id="b-plein3d">Plein écran</button>
        </div>
        <model-viewer id="mv" camera-controls ar ar-modes="webxr scene-viewer quick-look" camera-orbit="-35deg 60deg 72%" min-camera-orbit="auto auto 25%"
          shadow-intensity="0.8" exposure="1.05" environment-image="neutral" interaction-prompt="none" alt="Modèle 3D du chalet d'exemple"></model-viewer>
        <h2>Calques</h2>
        <div class="calques" id="calques"></div>
      </section>

      <section id="p-estimation" role="tabpanel" aria-labelledby="t-estimation" class="panneau" hidden>
        <div id="e-absente" class="question" hidden><b>Estimation non produite.</b> Elle se prépare seulement sur demande, en gamme Économique.</div>
        <figure class="illustration">
          <img src="data:image/jpeg;base64,__ILLU64__" alt="Rendu d'ambiance du chalet contemporain : façade sud, terrasse à garde-corps de verre, auvent d'entrée et toiture de tôle" width="1400" height="600">
          <figcaption>Illustration d'ambiance (rendu réaliste). La toiture de tôle à joints debout montrée est l'option de gamme supérieure : l'estimation ci-dessous prévoit des bardeaux d'asphalte (gamme Économique). Aménagement paysager indicatif, non chiffré.</figcaption>
        </figure>
        <div class="prix">
          <div class="sur-titre">Prix total TTC · gamme Économique · indicatif</div>
          <div class="total" id="e-total"></div>
          <div class="sous" id="e-sous"></div>
        </div>
        <div class="deux">
          <div class="panneau"><h2>Zones et coût de base</h2><div class="tableau"><table id="e-zones"></table></div></div>
          <div class="panneau"><h2>Majoration cost-plus</h2><div class="tableau"><table id="e-prix"></table></div></div>
        </div>
        <div class="panneau"><h2>Ventilation par corps de métier (coût de base)</h2><div class="tableau"><table id="e-corps"></table></div></div>
        <div class="deux">
          <div class="panneau"><h2>Ajustements</h2><div class="tableau"><table>
            <tr><th>Facteur</th><th>Valeur</th><th>Motif</th></tr>
            <tr><td>Régional</td><td class="n">× 1,00</td><td>Ville fictive : à confirmer</td></tr>
            <tr><td>Saisonnier</td><td class="n">× 1,00</td><td>Date de démarrage inconnue ; hiver : +5 à 15 %</td></tr>
            <tr><td>Complexité</td><td class="n">× 1,00</td><td>Empreinte rectangulaire, deux versants et un toit plat</td></tr>
            <tr><td>Terrain en pente</td><td class="n">0 $</td><td>Visible sur la photo : +5 à 15 % à confirmer</td></tr>
            <tr><td>Toit plat</td><td class="n">inclus</td><td>+15 % de la toiture sur 678 pi² (annexe, abri, auvent)</td></tr>
          </table></div></div>
          <div class="panneau"><h2>Indices de gamme supérieure</h2>
            <ul class="liste">
              <li>Tôle d'acier à joints pincés (chiffrée en bardeaux d'asphalte)</li>
              <li>Revêtement de bois véritable (chiffré en revêtement d'aspect bois)</li>
              <li>Placage de pierre à la base et à la buanderie</li>
              <li>Grandes fenêtres fixes de 10'-0" × 7'-6" à cadres noirs</li>
              <li>Murs de 10'-1" au corps principal</li>
              <li>Garde-corps de verre à la terrasse</li>
              <li>Poêle à bois et cheminée préfabriquée</li>
            </ul>
          </div>
        </div>
        <div class="question">L'estimation suppose la gamme Économique partout. Une montée en gamme De base, Moyenne ou Haut de gamme se recalcule seulement après votre confirmation.</div>
        <div class="note"><p>Superficies brutes lues sur les cotes extérieures dessinées : rez-de-chaussée 58'-0" × 26'-0" = 1 508 pi², sous-sol non fini 1 508 pi², abri ouvert 6'-0" × 26'-0" = 156 pi² au tarif de garage froid. La terrasse (264 pi²) et le perron sont exclus des superficies, comme les galeries extérieures.</p>
          <p>Aucune plus-value incluse (hiver, Novoclimat, terrain, raccordements, puits ou fosse septique). L'estimation ne remplace pas une soumission.</p></div>
      </section>
    </main>

    <aside class="fiche">
      <div class="mention">Données fictives : plans d'exemple, non valides pour permis ni pour chantier</div>
      <div><h2>Fiche technique</h2></div>
      <dl class="tech">
        <dt>Corps principal</dt><dd>44'-0" × 26'-0"</dd>
        <dt>Annexe à toit plat</dt><dd>14'-0" × 26'-0"</dd>
        <dt>Abri ouvert</dt><dd>6'-0" × 26'-0"</dd>
        <dt>Rez-de-chaussée</dt><dd>1 508 pi²</dd>
        <dt>Sous-sol non fini</dt><dd>1 508 pi²</dd>
        <dt>Pente du toit</dt><dd>10:12</dd>
        <dt>Hauteur des murs</dt><dd>10'-1" / 8'-1"</dd>
        <dt>Plancher / sol fini</dt><dd>+3'-6"</dd>
        <dt>Faîtage / sol fini</dt><dd>+25'-5"</dd>
        <dt>Murs extérieurs</dt><dd>2"x6" @ 16"</dd>
        <dt>Fondation</dt><dd>béton 8"</dd>
        <dt>Pièces</dt><dd>2 ch., 1 s. de bain</dd>
        <dt>Jeu de plans</dt><dd>9 feuilles</dd>
      </dl>
      <div class="note">
        <h2>Précisions</h2>
        <p>Conception schématique tirée d'une seule photographie : dimensions, pente, aménagement et position de la cheminée sont des choix de conception, pas des relevés.</p>
        <p>Armoires, appareils et âmes des fermes sont simplifiés ; les perspectives sont des rendus de la maquette 3D. Le terrain est supposé plat alors que la photo montre une pente.</p>
        <p>Aucun calcul de structure ni validation au Code de construction du Québec : à faire valider par un technologue, un architecte ou un ingénieur avant tout permis ou chantier.</p>
      </div>
    </aside>
  </div>
</div>

<script>
const GLB64 = "__GLB64__";
const ZIP64 = "__ZIP64__";   // archive sans le PDF ; le PDF des feuilles est publié à côté de la page et ajouté au téléchargement
const META = __META__;
const EST = __EST__;
const ZIPNAME = "chalet-exemple_livrables.zip";

function b64Bytes(s) { const bin = atob(s); const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; }

/* ---------- onglets et ancre ---------- */
const TABS = ["plan", "3d", "estimation"];
function montrer(nom) {
  if (!TABS.includes(nom)) nom = "plan";
  for (const t of TABS) {
    document.getElementById("t-" + t).setAttribute("aria-selected", String(t === nom));
    document.getElementById("p-" + t).hidden = t !== nom;
  }
}
document.querySelectorAll('[role="tab"]').forEach(b => b.addEventListener("click", () => {
  const nom = b.id.slice(2);
  if (location.hash !== "#" + nom) location.hash = nom; else montrer(nom);
}));
document.querySelector('[role="tablist"]').addEventListener("keydown", e => {
  if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
  const cur = TABS.findIndex(t => document.getElementById("t-" + t).getAttribute("aria-selected") === "true");
  const nx = TABS[(cur + (e.key === "ArrowRight" ? 1 : TABS.length - 1)) % TABS.length];
  location.hash = nx; document.getElementById("t-" + nx).focus();
});
window.addEventListener("hashchange", () => montrer(location.hash.slice(1)));
montrer(location.hash.slice(1));

/* ---------- feuilles : zoom et déplacement par la viewBox ---------- */
const boite = document.getElementById("feuille");
const svgs = [...boite.querySelectorAll("svg")];
const VB0 = svgs[0].viewBox.baseVal; const W0 = VB0.width, H0 = VB0.height;
let actif = __ACTIF__, vb = { x: 0, y: 0, w: W0, h: H0 };
function appliquer() {
  const s = svgs[actif];
  vb.w = Math.min(W0, Math.max(W0 / 12, vb.w)); vb.h = vb.w * H0 / W0;
  vb.x = Math.min(W0 - vb.w, Math.max(0, vb.x)); vb.y = Math.min(H0 - vb.h, Math.max(0, vb.y));
  s.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  boite.classList.toggle("zoom", vb.w < W0 - 1);
}
function zoom(f, cx = 0.5, cy = 0.5) {
  const nw = Math.min(W0, Math.max(W0 / 12, vb.w / f));
  vb.x += (vb.w - nw) * cx; vb.y += (vb.h - nw * H0 / W0) * cy; vb.w = nw; appliquer();
}
function ajuster() { vb = { x: 0, y: 0, w: W0, h: H0 }; appliquer(); }
/* ---------- affichage papier / écran CAO (couleurs des calques sur fond sombre) ---------- */
const btnMode = document.getElementById("mode-ecran");
function poserMode(ecran) {
  if (ecran) boite.dataset.mode = "ecran"; else delete boite.dataset.mode;
  btnMode.setAttribute("aria-pressed", String(ecran));
  try { localStorage.setItem("mode-plan", ecran ? "ecran" : "papier"); } catch (e) {}
}
btnMode.addEventListener("click", () => poserMode(boite.dataset.mode !== "ecran"));
try { if (localStorage.getItem("mode-plan") === "ecran") poserMode(true); } catch (e) {}
document.querySelectorAll("#feuilles button").forEach(b => b.addEventListener("click", () => {
  actif = +b.dataset.f;
  document.querySelectorAll("#feuilles button").forEach(o => o.setAttribute("aria-pressed", String(o === b)));
  svgs.forEach((s, i) => s.classList.toggle("cachee", i !== actif));
  ajuster();
}));
document.getElementById("z-plus").onclick = () => zoom(1.5);
document.getElementById("z-moins").onclick = () => zoom(1 / 1.5);
document.getElementById("z-ajuster").onclick = ajuster;
document.getElementById("z-plein").onclick = () => {
  try {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if (boite.requestFullscreen) boite.requestFullscreen().catch(() => {});
  } catch (e) {}
};
boite.addEventListener("wheel", e => {
  if (!e.ctrlKey) return;                         // la molette seule laisse défiler la page
  e.preventDefault();
  const r = boite.getBoundingClientRect();
  zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
}, { passive: false });
const pts = new Map(); let pinch0 = null;
boite.addEventListener("pointerdown", e => {
  if (e.pointerType === "touch" && vb.w >= W0 - 1 && pts.size === 0) { pts.set(e.pointerId, e); return; }
  pts.set(e.pointerId, e); boite.setPointerCapture(e.pointerId); boite.style.cursor = "grabbing";
});
boite.addEventListener("pointermove", e => {
  if (!pts.has(e.pointerId)) return;
  const prev = pts.get(e.pointerId); pts.set(e.pointerId, e);
  const r = boite.getBoundingClientRect();
  if (pts.size === 2) {
    const [a, b] = [...pts.values()];
    const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
    if (pinch0) zoom(d / pinch0, ((a.clientX + b.clientX) / 2 - r.left) / r.width, ((a.clientY + b.clientY) / 2 - r.top) / r.height);
    pinch0 = d; return;
  }
  if (vb.w >= W0 - 1) return;
  vb.x -= (e.clientX - prev.clientX) * vb.w / r.width; vb.y -= (e.clientY - prev.clientY) * vb.h / r.height; appliquer();
});
const fin = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch0 = null; boite.style.cursor = ""; };
boite.addEventListener("pointerup", fin); boite.addEventListener("pointercancel", fin);
boite.addEventListener("touchstart", e => { if (e.touches.length === 2) e.preventDefault(); }, { passive: false });

/* ---------- 3D ---------- */
const mv = document.getElementById("mv");
try { mv.src = URL.createObjectURL(new Blob([b64Bytes(GLB64)], { type: "model/gltf-binary" })); } catch (e) {}
const lin = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
const vis = {}; META.layers.forEach(l => vis[l.name] = true);
let mode = "maquette", toitCache = false;
function couleurs() {
  if (!mv.model) return;
  for (const m of mv.model.materials) {
    const L = META.layers.find(l => l.name === m.name); if (!L) continue;
    const c = mode === "code" ? L.code.map(lin) : L.real.map(lin);
    const toit = (m.name === "A-TOIT" || m.name === "A-TOIT-PLAT" || m.name === "A-CHEMINEE") && toitCache;
    const a = (!vis[m.name] || toit) ? 0 : L.alpha;
    m.setAlphaMode(a < 1 ? "BLEND" : "OPAQUE");
    m.pbrMetallicRoughness.setBaseColorFactor([c[0], c[1], c[2], a]);
  }
}
mv.addEventListener("load", couleurs);
const cq = document.getElementById("calques");
META.layers.forEach((l, i) => {
  const lab = document.createElement("label");
  const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = true; cb.id = "calque-" + i;
  cb.addEventListener("change", () => { vis[l.name] = cb.checked; couleurs(); });
  const p = document.createElement("span"); p.className = "pastille";
  p.style.background = `rgb(${l.real.map(v => Math.round(v * 255)).join(",")})`;
  const n = document.createElement("span"); n.className = "n"; n.textContent = l.desc; n.title = l.name;
  lab.append(cb, p, n); cq.append(lab);
});
document.querySelectorAll("#vues button").forEach(b => b.addEventListener("click", () => { mv.cameraOrbit = b.dataset.o; }));
document.querySelectorAll("#rendus button").forEach(b => b.addEventListener("click", () => {
  mode = b.dataset.r;
  document.querySelectorAll("#rendus button").forEach(o => o.setAttribute("aria-pressed", String(o === b)));
  document.querySelectorAll(".calques .pastille").forEach((p, i) => {
    const c = mode === "code" ? META.layers[i].code : META.layers[i].real;
    p.style.background = `rgb(${c.map(v => Math.round(v * 255)).join(",")})`;
  });
  couleurs();
}));
document.getElementById("b-plein3d").addEventListener("click", () => {
  try {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if (mv.requestFullscreen) mv.requestFullscreen().catch(() => {});
  } catch (e) {}
});
const bt = document.getElementById("b-toit");
bt.addEventListener("click", () => {
  toitCache = !toitCache; bt.setAttribute("aria-pressed", String(toitCache));
  bt.textContent = toitCache ? "Afficher le toit" : "Masquer le toit"; couleurs();
});

/* ---------- estimation ---------- */
if (!EST) {
  document.querySelectorAll("#p-estimation > *").forEach(el => { el.hidden = el.id !== "e-absente"; });
} else {
const $ = n => "" + Number(n).toLocaleString("fr-CA", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " $";
function lignes(id, entete, rangs, fortes = []) {
  const t = document.getElementById(id);
  const tr = document.createElement("tr");
  entete.forEach(([h, n]) => { const th = document.createElement("th"); th.textContent = h; if (n) th.className = "n"; tr.append(th); });
  t.append(tr);
  rangs.forEach((r, i) => {
    const row = document.createElement("tr"); if (fortes.includes(i)) row.className = "fort";
    r.forEach((v, j) => { const td = document.createElement("td"); td.textContent = v; if (entete[j][1]) td.className = "n"; row.append(td); });
    t.append(row);
  });
}
document.getElementById("e-total").textContent = $(EST.ttc);
document.getElementById("e-sous").textContent = `Sous-total HT ${$(EST.ht)} · coût de base ${$(EST.base)}`;
const zr = EST.zones.map(z => [z[0], Number(z[1]).toLocaleString("fr-CA"), z[2] + " $", Math.round(z[3] * 100) + " %", $(z[4])]);
if (Number(EST.maj_toit_plat) > 0) zr.push(["Toit plat (+15 % de la toiture)", Math.round(Number(EST.maj_toit_plat) / 1.65).toLocaleString("fr-CA"), "1,65 $", "100 %", $(EST.maj_toit_plat)]);
zr.push(["Coût de base", "", "", "", $(EST.base)]);
lignes("e-zones", [["Zone"], ["Pi²", 1], ["Tarif", 1], ["Poids", 1], ["Coût", 1]], zr, [zr.length - 1]);
lignes("e-prix", [["Poste"], ["Montant", 1]], [
  ["Coût de base", $(EST.base)], ["Administration 3 %", $(EST.admin)], ["Contingences 12 %", $(EST.contingences)],
  ["Profit 15 % (marge fixe)", $(EST.profit)], ["Sous-total HT", $(EST.ht)], ["TPS 5 %", $(EST.tps)],
  ["TVQ 9,975 %", $(EST.tvq)], ["Prix total TTC", $(EST.ttc)]], [4, 7]);
lignes("e-corps", [["Corps de métier"], ["Coût de base", 1]], EST.corps.map(c => [c[0], $(c[1])]));
}

/* ---------- archive .zip ---------- */
const etat = document.getElementById("etat-zip");
const btnZip = document.getElementById("btn-zip");
setTimeout(() => {                         // hors de claude.ai : bouton désactivé, sans erreur
  if (!(window.claude && typeof window.claude.use === "function")) {
    btnZip.disabled = true;
    etat.textContent = "Téléchargement offert dans claude.ai seulement.";
  }
}, 1500);
const PDFNAME = "maison-exemple_feuilles.pdf";
let sansPdf = false;
document.getElementById("btn-zip").addEventListener("click", async () => {
  etat.classList.remove("erreur"); sansPdf = false;
  let dl = null;
  try { dl = await window.claude?.use?.("downloads"); } catch (e) { dl = null; }
  if (!dl) { etat.textContent = "Le téléchargement n'est pas offert dans cette vue."; etat.classList.add("erreur"); return; }
  try {
    etat.textContent = "Confirmez l'enregistrement dans la fenêtre qui s'ouvre.";
    let data = new Blob([b64Bytes(ZIP64)], { type: "application/zip" });
    try {                                       // ajoute le PDF publié à côté de la page (JSZip) ; sinon archive sans PDF
      const rep = await fetch(PDFNAME);
      if (rep.ok && window.JSZip) {
        const z = await JSZip.loadAsync(b64Bytes(ZIP64));
        z.file("pdf/" + PDFNAME, await rep.arrayBuffer());
        data = await z.generateAsync({ type: "blob", compression: "DEFLATE", mimeType: "application/zip" });
      } else { sansPdf = true; }
    } catch (e) { sansPdf = true; }
    await dl.save({ filename: ZIPNAME, data });
    etat.textContent = sansPdf ? "Archive enregistrée (sans le PDF, introuvable dans cette vue)." : "Archive enregistrée.";
  } catch (e) {
    const c = e && e.code;
    etat.textContent = c === "declined" ? "Enregistrement annulé." : c === "rate_limited" ? "Une confirmation est déjà ouverte ; réessayez dans un instant."
      : "L'archive n'a pas pu être enregistrée dans cette vue.";
    etat.classList.add("erreur");
  }
});
</script>
