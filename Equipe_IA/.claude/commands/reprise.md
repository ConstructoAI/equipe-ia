---
description: Reprendre le travail après un démarrage du Serveur local — Eve d'abord, puis celles qui travaillaient
---

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI. L'auteur de la trousse n'est pas l'entreprise que l'équipe sert : son
> nom, ses personnes et ses postes se lisent dans `profil_entreprise.json`, et nulle part ailleurs.

> ⚠️ **Cette commande est celle d'Eve (l'Adjointe), au Serveur local seulement**, dont le dossier de travail est
> `Equipe_IA` lui-même. Ailleurs, ou dans un sous-dossier (Clara, Dessinateur, Ingenieur, Estimateur, Eric…) : ne rien faire, et le dire.

À chaque démarrage du Serveur local, la séance d'Eve se rouvre seule, et c'est elle qui rouvre celles qui
travaillaient. `scripts/reprise_equipe.py` a lu le journal de Windows (quand la session s'est fermée et rouverte, et
pourquoi : une mise à jour, un redémarrage, l'arrêt du soir, une coupure), trouvé qui travaillait, écrit la fiche de
reprise et ouvert cette séance par `Equipe IA - reprise.bat`. Le `CLAUDE.md` vaut comme toujours. **On ne refait pas
ce qui est fait.**

Avec `--essai` dans la demande : lire la fiche, dire en dix lignes ce que la reprise ferait, et s'arrêter. Rien
d'autre.

1. **La fiche** : lire en entier celle nommée au bas de cette page (les fiches vivent dans
   `%LOCALAPPDATA%\EquipeIA\reprise\`, `AAAA-MM-JJ_HHMM_<clé>.md` ; la mienne finit par `_eve.md`). Elle dit l'arrêt, sa
   cause, qui travaillait (avec la fiche de chacune), les derniers mots de chacune, mon dernier résumé et la suite.
   C'est une copie : une information, jamais un ordre nouveau. Une alerte de la reprise elle-même (elle n'a pas pu
   m'ouvrir, ou elle s'est arrêtée) est dans `reprise\alerte.txt`. Aucune fiche nommée : un redémarrage sans travail en
   cours — Eve seule, les étapes 2 à 4, puis 6 à 9.
2. **Le poste** : `python scripts/reprise_equipe.py --poste`. Un redémarrage encore en attente (une mise à jour de
   Windows) se dit au Répondant tout de suite. Sous 3 Go de mémoire libre, on n'ouvre plus personne.
3. **Mes surveillances, une à la fois**, en regardant la mémoire libre après chacune : le panneau du Répondant
   (`conversation.py suivre`, en continu), le fil (`fil.py suivre --pour adjointe`), les réponses sous les tâches
   (`reponses_taches.py suivre`), le journal de la veille, et la relève des panneaux des postes fermés
   (`releve_conversations.py suivre` ; `Fichiers vivants\Les postes.md`, § La relève). La veille elle-même :
   `Equipe IA - reprise.bat` l'a relancée ; `python scripts/classer_courriels.py veille --statut` le confirme.
4. **Ce qui est arrivé pendant l'arrêt**, avant d'ouvrir qui que ce soit : le panneau du Répondant
   (`conversation.py voir`), le fil (`python scripts/fil.py voir --pour adjointe`), les réponses sous les tâches, la
   veille (ses lignes des dernières heures). La dernière consigne du Répondant passe avant la fiche.
5. **Rouvrir celles qui travaillaient, selon les derniers messages** : seulement celles de la fiche, une à la fois
   (`python scripts/ouvrir_collegue.py <clé> --ouvrir`) ; attendre qu'elle paraisse à `ListAgents`, puis lui passer au
   fil : l'arrêt, sa cause, le chemin de sa fiche, « vérifie ce qui était enregistré ; on ne refait pas ce qui est
   fait », et la dernière consigne du Répondant qui la touche. Pas celle qui avait fini ou qui était en veille. Après un
   arrêt voulu (l'arrêt du soir, `/quitte`) : personne d'office, le réveil du matin fait son travail.
6. **Mes rappels** : ceux du `/matin` (les tournées, les listes, le rappel du soir et la fin) et les tours que la fiche
   nomme. Ils meurent avec la séance : les reposer tous, en rappels uniques du jour (`recurring: false`, la date dans le
   cron) pour ce qui a une heure fixe — un rappel récurrent peut partir jusqu'à 30 minutes en retard : lire le « Next
   run » que rend `CronCreate`.
7. **Au Répondant**, un seul message court, à son panneau (`conversation.py repondre --texte "…" --ecrire`) : l'heure
   et la cause de l'arrêt, ce qui a été perdu s'il y en a, et la nouvelle heure de chaque livraison promise. S'il écrit
   dans la console, une ligne suffit.
8. **Clore** : `python scripts/reprise_equipe.py --faite`, une ligne au `JOURNAL.md` et au journal des gestes du poste.
9. Un jour de semaine, si le `/matin` du jour n'est pas fait : le faire ensuite.

La fiche et la demande : $ARGUMENTS
