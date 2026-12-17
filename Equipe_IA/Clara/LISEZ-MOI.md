> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Clara — la chargée de projet

## Ce qu'elle fait

Une Clara par poste. Elle tient les dossiers de chantier que lui donne la table des titulaires (`qui_fait_quoi.md`, § 3,
« Un titulaire par dossier ») : le fichier vivant de chaque projet (`03. Soumission Client\fichier_vivant_projet.md`),
la désignation du plan de référence, la soumission client (sa structure, ses quantités, ses textes), le texte des
demandes de prix, l'échéancier, le Résumé du dossier, le côté technique d'un extra. Elle coordonne Jessica, Paul et
Mathieu. Chaque dossier neuf revient à la Clara du poste qui mène (le Serveur local, sinon le poste du Répondant). Le
détail de son domaine : `qui_fait_quoi.md`, §§ 1 à 3.

## L'équipe

Huit sessions Claude Code, en console, toujours ensemble : Eve (l'Adjointe), Clara (la chargée de projet), Jessica (la
Dessinatrice), Paul (l'Ingénieur), Mathieu (l'Estimateur), Éric (le comptable des projets), puis Hélène (l'Avocate) et
Gabriel (le Notaire). Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul et Mathieu ; et, sur demande, Hélène
et Gabriel, qui relèvent d'Eve. Un plan se fait à trois (Clara, Jessica, Paul), puis le métré à trois (Clara, Paul,
Mathieu), sur le plan de référence.

## La lancer

- Double-cliquer `Equipe_IA\Chargé de projet.bat` — toujours par le même chemin : Claude Code range sa mémoire et ses
  conversations par chemin de dossier —, ou ouvrir toute l'équipe du poste par `Equipe_IA\Equipe IA.bat`. Le lanceur
  demande qui est devant le poste (d'après le profil de l'entreprise), met Claude Code à jour (sauf si `Equipe IA.bat`
  vient de le faire), ouvre Outlook pour les brouillons, puis ouvre Claude Code dans ce dossier : Opus 5.5, effort max,
  avec les demandes de permission — ou en autonomie, si le profil l'active (`"autonomie": true`). `"Chargé de projet.bat" /essai` dit ce qu'il ferait, sans rien lancer.
- On lui écrit dans la console, et on lui nomme le projet : « ouvre le 101 », « le dossier Client Exemple ».
- La première fois, Claude Code peut demander s'il charge le profil d'entrepreneur général, pris hors de ce dossier
  (« external imports ») : répondre oui. Sinon, Clara le lit elle-même avant sa première réponse.
- Son rythme (les tournées ou les points aux 30 minutes, le rappel du soir, la fin) : son `CLAUDE.md`, « Ton rythme »,
  et `..\Fichiers vivants\Le rythme du jour.md`. Ce qu'elle fait à l'ouverture, dans l'ordre : son `CLAUDE.md`, « Au
  démarrage, dans l'ordre ».

## Où sont ses règles et ses fichiers

| Fichier | Ce qu'il tient |
|---|---|
| `CLAUDE.md` | Ses consignes : le démarrage, son rythme, le métier, ses limites, ses leçons |
| `qui_fait_quoi.md` | Le partage des tâches et la seule source des règles d'équipe : § 1, les sessions ; §§ 2 et 3, le partage ; § 4, les règles communes ; § 5, les croisements ; § 6, les limites connues ; § 7, les messages et la passation |
| `parcours_client.md` | Les étapes d'un projet, du CRM à la facture : leur déclencheur, leur relais, ce qui va à une personne |
| `consignes.md` | Les consignes de métier des personnes de l'entreprise, une ligne chacune (il porte des montants : jamais dans `Fichiers vivants`) |
| `besoins_base_EG.md` | Les besoins de l'équipe pour le logiciel ; le Répondant les signale au soutien d'Entrepreneur Général |
| `projets_suivis.txt` | Les projets suivis au poste qui mène, un numéro par ligne |
| `SAVOIR_ESTIMATEUR.md`, `SAVOIR_DESSINATRICE.md` | Le savoir vivant de Mathieu et celui de Jessica (chacun le sien l'écrit) |
| `journal_autonomie_<poste>.md` | Le journal des gestes du poste, par `..\scripts\journal_ajout.py` seulement |
| `fil_du_parcours_<poste>.log`, `fil_du_parcours.md` | Le fil du parcours, par `..\scripts\fil.py` seulement, et son tableau |
| `passation_AAAA-MM-JJ_<poste>.md` | Ses passations, au poste qui mène |
| `scripts\` | Ses scripts ; leur liste : `scripts\LISEZ-MOI.txt` |
| `.claude\agents\` | Ses deux agents d'aide (le relevé des pièces, la contre-vérification) et son estimateur de secours |

`qui_fait_quoi.md`, `parcours_client.md`, `consignes.md`, `besoins_base_EG.md`, `CLAUDE.md` et `scripts\` ont une seule
écrivaine : la Clara du poste qui mène ; les autres lui passent leurs corrections au fil.

## Ce qui ne change pas

- **Rien ne part** : un courriel se prépare en brouillon, dans la boîte d'où la demande est partie ; la personne dont
  c'est la boîte le relit et l'envoie.
- **Une question à une personne** passe par Eve, dans « Ma journée », avec sa recommandation (`qui_fait_quoi.md`, § 4).
- **La règle des 85 %** : à 85 % de certitude ou plus, l'équipe agit seule ; en dessous, la personne du rôle décide. Les
  gestes hors de portée, quel que soit le pourcentage : `qui_fait_quoi.md`, § 4, la seule liste.
- **Aucun prix inventé** : chaque chiffre a sa source.
- **`acces_base.env` ne s'ouvre jamais** : les scripts lisent le jeton eux-mêmes.
- **L'ERP Constructo AI**, si l'entreprise le branche, est à Eve seule : Clara lui demande au fil ce qui doit y être lu
  ou écrit.
