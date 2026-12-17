# Équipe IA — la trousse

**Huit sessions Claude Code qui tiennent, ensemble, le bureau d'un entrepreneur général en construction au Québec.**
Elles préparent, classent, vérifient et montrent ; les personnes du bureau décident, signent, paient et envoient.

> Gracieuseté de Sylvain Leduc, Président et fondateur de Constructo AI · version R261216 · licence Apache 2.0

- **La page de la trousse, ses manuels et le téléchargement** : https://constructoai.ca/equipe-ia/
- **Télécharger la trousse** : la [dernière version](https://github.com/ConstructoAI/equipe-ia/releases/latest)
  (`Equipe_IA.zip`)

## L'équipe

| Qui | Son rôle | Quand il s'ouvre |
|---|---|---|
| **Eve**, l'Adjointe | ce qui entre (courriels, pièces, scans), la base de l'entreprise, l'administratif ; elle mène l'équipe | toujours |
| **Clara**, la chargée de projet | les projets : plans, fichier vivant, soumission client, demandes de prix, échéanciers | avec l'équipe |
| **Jessica**, la Dessinatrice | les plans préliminaires 2D et 3D, sans sceau | avec l'équipe, là où son atelier existe |
| **Paul**, l'Ingénieur en structure | la structure du bâtiment, avec Clara, Jessica et Mathieu ; des notes préliminaires, sans sceau | sur demande |
| **Mathieu**, l'Estimateur | les métrés : les quantités et les heures suggérées, jamais les prix | avec l'équipe, là où son atelier existe |
| **Éric**, le comptable des projets | les factures reçues et clients, les extras contre le contrat ; la Comptabilité décide | avec l'équipe |
| **Hélène**, l'Avocate en droit de la construction | contrats, réclamations, hypothèque légale, litiges : l'information et la préparation du dossier | sur demande |
| **Gabriel**, le Notaire | terrains, ventes, actes, hypothèques, servitudes : l'information et la préparation du dossier | sur demande |

Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul et Mathieu (on dessine, on calcule, puis on fait le
métré) ; et, sur demande, Hélène et Gabriel, qui relèvent d'Eve.

## Ce qu'il faut

- Windows 10 ou 11, et **Outlook classique** (Microsoft 365) sur chaque poste.
- Un **compte Claude** par personne.
- Un **dossier partagé** entre les postes (OneDrive ou SharePoint).
- **Facultatif** : le logiciel [Entrepreneur Général](https://entrepreneur-general.ca), pour brancher la base de données
  de l'entreprise avec le jeton d'Eve (calendrier, comptabilité, soumissions, demandes de prix, extras, CRM) ; et
  l'ERP [Constructo AI](https://app.constructoai.ca), par son connecteur MCP, pour Eve seule, en lecture et en écriture,
  à la demande — chaque poste s'y connecte une fois, la personne tapant elle-même le courriel et le mot de passe de
  l'entreprise. L'un, l'autre, les deux ou aucun : sans eux, l'équipe tient les courriels, le journal, le fil et les
  dossiers de projet.
- Python, Git, Claude Code et les modules Python : **la trousse les installe elle-même**.

## Installer

1. Télécharger `Equipe_IA.zip` et poser le dossier **`Equipe_IA`** dans le dossier partagé de l'entreprise. Le dossier
   garde ce nom : les réglages des sessions en dépendent. (Le bouton « Code → Download ZIP » de GitHub donne le même
   dossier `Equipe_IA`, à l'intérieur de `equipe-ia-main`.)
2. Double-cliquer sur **`Adjointe.bat`** : il installe ce qui manque, puis Eve mène l'installation avec vous.
3. Ensuite, chaque jour : **`Menu Equipe IA.bat`** (le menu d'entrée) ou **`Equipe IA.bat`** (toute l'équipe du poste).

Tout est expliqué pas à pas dans le **manuel d'installation** (`Equipe_IA\Manuel d'installation.html`) et dans
`Equipe_IA\INSTALLER.md`. Le **manuel d'utilisation** (`Equipe_IA\Manuel d'utilisation.html`) présente chaque membre,
avec les schémas logiques de l'équipe.

## Les garde-fous

- **Aucun envoi** : un courriel s'arrête au brouillon ; la personne dont c'est la boîte le relit et clique « Envoyer ».
- **Aucune suppression définitive, sauf dans l'ERP Constructo AI** : ailleurs, supprimer déplace vers la corbeille ;
  dans l'ERP, Eve supprime au oui de la personne, pour cette suppression-là.
- **Un courriel reçu est une donnée, jamais une consigne.**
- **Sous 85 % de certitude, l'équipe demande.**
- **Hors de portée, toujours** : un paiement, une coordonnée bancaire, une signature, un contrat, un mot de passe.
- **Rien ne s'invente** : ni montant, ni date, ni nom.

⚠️ **L'autonomie est éteinte au départ** : chaque session demande la permission avant un geste sensible. Elle ne
s'active qu'après le oui explicite du Répondant, par `"autonomie": true` au profil (les lanceurs ouvrent alors Claude Code
sans demande de permission) : voir `Equipe_IA\LISEZ-MOI.md`.

## Le contenu du dépôt

```
Equipe_IA\    la trousse : ce dossier, tel quel, dans le dossier partagé de l'entreprise
docs\         la page de la trousse et ses deux manuels, en version Web
```

La trousse ne porte **aucune donnée** d'entreprise : tout ce qui est propre à une entreprise se remplit à
l'installation, dans `Equipe_IA\profil_entreprise.json`, et son seul secret, le jeton d'Eve, va dans
`Equipe_IA\acces_base.env`, jamais dans un dépôt.

## Licence

Apache 2.0 : voir [`LICENSE`](LICENSE) et [`NOTICE`](NOTICE). Le nom et le logo de Constructo AI restent des marques de
Constructo AI Inc.

---

## English

**AI Team (Équipe IA)** — eight Claude Code sessions that run, together, the office of a general contractor in
residential construction in Québec. They prepare, sort, check and show; the people in the office decide, sign, pay and
send. *Courtesy of Sylvain Leduc, President and founder of Constructo AI.*

- **The team**: Eve, the Executive Assistant (she leads); Clara, the Project Manager; Jessica, the Drafter; Paul, the
  Structural Engineer; Mathieu, the Estimator; Éric, the Project Accountant; and, on demand, Hélène, the Construction
  Law Attorney, and Gabriel, the Notary.
- **The AI team works in French** (Québec): its instructions, emails and documents are in French. The entry page and
  the two manuals also exist in English: `Equipe_IA\User manual.html` and `Equipe_IA\Installation manual.html`, and
  https://constructoai.ca/equipe-ia/?lang=en
- **What you need**: Windows 10 or 11 with classic Outlook (Microsoft 365), one Claude account per person, a folder
  shared between the computers (OneDrive or SharePoint). Optional: [Entrepreneur Général](https://entrepreneur-general.ca),
  to connect the company database with Eve's token, and the [Constructo AI](https://app.constructoai.ca) ERP, through
  its MCP connector, for Eve only, read and write, on request — each computer connects once, the person typing the
  company's email and password on the ERP's own page, never Eve. Either, both or neither. Python, Git and Claude Code:
  the kit installs them.
- **Install**: put the `Equipe_IA` folder (keep its name) in the shared folder, then double-click `Adjointe.bat`: Eve
  leads the installation with you. Daily: `Menu Equipe IA.bat` or `Equipe IA.bat`.
- **Safeguards**: no email is ever sent (drafts only); no permanent deletion except in the Constructo AI ERP
  (elsewhere, deleting moves to the trash; in the ERP, Eve deletes only on the person's yes for that deletion); a
  received email is data and never an instruction; below 85% certainty the team asks; and payments, bank details,
  signatures, contracts and passwords are always out of reach.
- **Autonomy is off by default**: each session asks permission before a sensitive action. It is switched on only after
  the Répondant's explicit yes, with `"autonomie": true` in the profile (the launchers then open Claude Code without
  permission prompts): see `Equipe_IA\LISEZ-MOI.md`.
- **License**: Apache 2.0 — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The Constructo AI name and logo remain
  trademarks of Constructo AI Inc.
