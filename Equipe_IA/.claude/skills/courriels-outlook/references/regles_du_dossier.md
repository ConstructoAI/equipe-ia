> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Les règles du dossier pour Outlook — commandes, rédaction, réponses, pièges, diagnostic, `.bat`

> **Ce fichier prolonge le `CLAUDE.md` d'Eve**, à côté de `depannage.md` : le noyau garde le titre de chaque section
> ci-dessous, l'essentiel et le renvoi ici. Les règles de conduite du `CLAUDE.md` valent ici et priment — d'abord la
> règle 1 : rien ne part par script. « § X » renvoie à une section du `CLAUDE.md`.

## Commandes

```bash
python scripts/outlook_mail.py [--account ADRESSE] [--json] <sous-commande> ...   # options AVANT
python scripts/outlook_mail.py accounts
python scripts/outlook_mail.py folders
python scripts/outlook_mail.py list   --folder inbox --limit 25 [--unread] [--query TEXTE]
python scripts/outlook_mail.py search --query TEXTE [--folder all] [--limit 50]
python scripts/outlook_mail.py read   --id <EntryID> [--html]
python scripts/outlook_mail.py thread --id <EntryID>
python scripts/outlook_mail.py draft  --to client@exemple.ca --subject "..." --body "..." [--cc ADRESSE] [--bcc ADRESSE] [--attach F ...] [--signature NOM]
python scripts/outlook_mail.py reply  --id <EntryID> --body "..." [--all] [--attach F ...]
python scripts/outlook_mail.py pieces --id <EntryID> [--sortir DOSSIER] [--rang N]   # n'écrase rien
python scripts/outlook_mail.py edit   --id <EntryID> [--to/--cc ...] [--ajouter F ...] [--retirer NOM ...]   # brouillon seul
python scripts/outlook_mail.py forward --id <EntryID> --to ... [--body "..."] [--sans-pieces]   # en brouillon
python scripts/outlook_mail.py send   --id <EntryID> --yes-send   # seulement si la personne rouvre elle-même la question (règle 1)
python scripts/outlook_mail.py move   --id <EntryID> --folder archive
python scripts/outlook_mail.py mark   --id <EntryID> [--unread]
python scripts/outlook_mail.py flag   --id <EntryID> [--off]
python scripts/outlook_mail.py delete --id <EntryID>
python scripts/verifier_courriels.py [--account ADRESSE] [--json] voir [--jours N] [--indesirables]   # 14 jours au plus
python scripts/verifier_courriels.py message --id <EntryID>      # règle 6 : avant de s'en servir
python scripts/verifier_courriels.py msg "<chemin>.msg"          # un courriel déjà rangé
```

- **`--json` et `--account "prenom@exemple.ca"` se placent AVANT la sous-commande**
  (`outlook_mail.py --json search --query …`) ; après, ils sont rejetés (`unrecognized arguments`). `--json` rend une
  sortie exploitable par script (`draft`, `reply`, `send`, `move`, `mark`, `flag` et `delete` rendent du JSON de toute
  façon) ; `--account` vise une boîte précise quand le profil Outlook en sert plusieurs.
- **`list --folder` lit n'importe quel dossier** : un alias (`inbox`, `sent`, `drafts`, `deleted`, `junk`, `outbox`…),
  un nom, ou un chemin `A/B`. `search` et `thread` ont leurs bornes (§ Pièges de recherche, plus bas).
- **`draft --signature` exige un nom** : un rôle du profil de l'entreprise (`dirigeant`, `repondant`, `chantier`,
  `comptabilite`), dont la signature se bâtit du profil, ou le nom d'un fichier `profiles/signature_<nom>.html`, qui a
  la priorité s'il existe. **`reply` refuse `--signature`** : `Reply()` pose déjà celle d'Outlook.
- **Rien ne part par script** : la session s'arrête au brouillon (règle 1).

**Pour une boîte qu'Outlook ne sert pas** — un vieux compte détaché du profil, un OST tiré d'une sauvegarde —,
`scripts/ost_reader.py` lit le fichier binaire, Outlook fermé comme ouvert (il retrouve les racines par balayage quand
le client verrouille l'en-tête) :

```bash
python scripts/ost_reader.py "%LOCALAPPDATA%\Microsoft\Outlook\<compte>.ost" --limit 40 [--folders] [--json]
```

Il en sort l'arborescence et l'inventaire — expéditeur, objet, date, dossier —, **jamais les corps** : Exchange les
stocke en RTF compressé ou en HTML, et la synchronisation descend souvent les en-têtes avant le contenu. Pour lire un
message en entier, il faut le compte servi par MAPI et `outlook_mail.py`.

## Rédaction — un document remis à l'extérieur

*(Au noyau : le registre, le courriel court, le projet nommé au long.)*

**Un document remis à l'extérieur prend la présentation de l'entreprise — `scripts/presentation.py`.** Bilan, relevé
d'extras, sommaire, pour un client, un fournisseur ou la Ville : le logo de `<Partage>\Logo`, les couleurs du profil de
l'entreprise (`couleurs` ; sans elles, la palette de la trousse, brun et or), les cartes, le sommaire et la signature
en page 1, puis le détail. Le module en porte les briques, imprime le PDF par Edge, et ne remplace jamais un fichier
existant. Le texte du Dirigeant s'y reprend mot pour mot. Un document remis ne porte que ce qui est vérifié : chaque
fait contre sa pièce, et rien qui ne soit encore sous 85 %.

## Écrire le corps d'une réponse ou d'un transfert

Trois pièges, tous invisibles jusqu'à la relecture :

1. **Réécrire `.Body` plusieurs fois double les interlignes.** Le message est en HTML ; chaque écriture en texte brut
   le reconvertit et ajoute une ligne vide entre les paragraphes. Poser le corps **d'un seul jet**, et reconstruire le
   brouillon plutôt que de le retoucher trois fois.
2. **Outlook glisse parfois sa propre signature** entre le corps et la citation ; elle se retrouve alors en double sous
   celle qu'on écrit. Couper à la **plus haute** des marques de citation trouvées — `-----Message d'origine-----`,
   `________`, `De :`, `From:` — et non à la première de la liste.
3. **`Attachments.Add` exige un chemin ABSOLU.** Un chemin relatif donne « Ce chemin d'accès n'existe pas ».

**`reply` fait le bon geste lui-même** : il pose le texte juste après la balise `<body>` du HTML, au-dessus de la
signature d'Outlook, sans toucher ni la citation ni cette signature — et il **refuse `--signature`**. Relire le
brouillon : le titre de la personne ne doit y paraître qu'une fois. Un courriel **neuf** (`draft`) n'a, lui, aucune
signature : `--signature <nom>` y reste nécessaire, avec le rôle de la personne dont la boîte envoie. Vérifier que la
signature posée est celle de l'entreprise et de cette personne : un fichier de `profiles\` peut être celui d'une autre
entreprise de la même personne. `pieces`, `edit`, `forward` et `reply --attach` : § Commandes, plus haut.

⚠️ **Répondre à un message des Éléments envoyés, c'est s'écrire à soi-même.** `Reply()` adresse la réponse à
l'expéditeur : pour une relance faite en répondant à sa propre demande, c'est la boîte du poste. Relire le `to` que rend
`reply` et remettre, dans le brouillon, le destinataire de la demande d'origine avant tout envoi.

⚠️ **Les guillemets de pouce coupent le corps en deux.** Un texte de chantier en contient partout —
`gypse 5/8" type X`, `cloison 2" x 6"`. Passé à `--body $corps` depuis PowerShell, le `"` ferme l'argument et tout ce
qui suit est rejeté : `unrecognized arguments: x 6 portante à 12 c/c, ...`. Écrire **`po`** (« gypse 5/8 po type X »)
— plus lisible, et sans piège. Le double prime typographique `″` passe aussi.

**Rien ne part par script** : le brouillon attend que la personne dont c'est la boîte clique « Envoyer » (règle 1).

## Piège d'envoi

Un envoi par script (`send --yes-send`, permis seulement si la personne dont c'est la boîte rouvre elle-même la question
pour un message précis, règle 1) bute parfois sur « élément de message de réponse inclus » : recréer le brouillon et
l'envoyer dans le même appel, puis vérifier les Éléments envoyés.

## Pièges de recherche

`--query` est une **chaîne littérale unique**, comparée à l'objet, à l'expéditeur, aux destinataires et au corps. Pas
d'opérateurs booléens.

- Un seul terme discriminant : `"F-0001"` ou `"Exemple"`, jamais `"Exemple facture impayée"` — les mots ne se
  cumulent pas. Chercher large, filtrer ensuite dans les résultats.
- `list` lit **un** dossier : la boîte de réception par défaut, n'importe quel autre par `--folder` — un alias
  (`sent`, `drafts`, `deleted`…), un nom ou un chemin `A/B`. Avec `--query`, il n'examine que les `--limit` × 6
  messages les plus récents du dossier.
- `search` balaie l'arborescence, mais **trois niveaux au plus** sous la racine de la boîte, et **les 500 messages les
  plus récents** de chaque dossier ; `thread` a les mêmes bornes. Un message plus ancien ou plus profond leur échappe :
  le chercher dossier par dossier avec `list --folder`.
- Oublier les **Éléments envoyés** est l'erreur classique pour « ce que j'ai écrit à… ».

## Diagnostic

Si Outlook ne synchronise plus, si la boîte semble vide ou si le client plante au démarrage, voir `depannage.md`, à
côté. La commande la plus rapide pour savoir si un compte synchronise réellement :

```bash
fsutil file queryvaliddata "%LOCALAPPDATA%\Microsoft\Outlook\<compte>.ost"
```

Quelques centaines de kilo-octets : une coquille vide, jamais synchronisée. ⚠️ Les noms d'OST contiennent des espaces
et des `@` : passés à `fsutil` depuis `cmd` ou Bash, ils sont recoupés et la commande répond par son mode d'emploi.
Passer par PowerShell, le chemin dans une variable. Le dossier suit la session Windows — `%LOCALAPPDATA%` s'en charge,
ne pas écrire le nom en dur ; les OST actifs de chaque poste et leur taille sont dans sa fiche `Ordi <Prénom>.md`. Pour
tout passer en revue :

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Outlook" -Filter *.ost |
  ForEach-Object { "{0,-45} {1}" -f $_.Name, (fsutil file queryvaliddata $_.FullName) }
```

## ⚠️ Écrire un `.bat` dans ce dossier — deux règles, deux plantages

Le modèle est `Emails_Fournisseurs.bat`, celui du gabarit (`modeles\gabarit_projet\03. Soumission Client`), qui documente
ces pièges dans ses commentaires.

1. **Aucun caractère non ASCII, pas même des guillemets `«` `»`.** La page de codes de cmd change selon le lancement —
   850 au double-clic, 65001 depuis PowerShell. Quelques octets accentués suffisent à décaler la lecture : cmd exécute
   des fragments de lignes (`al`, `EMANDE`, `rrorlevel`) et ne retrouve plus ses étiquettes.
2. **Fins de ligne CRLF.** L'outil d'édition écrit en LF ; `goto` ne retrouve alors aucune étiquette, et cmd répond
   « Le système ne trouve pas le nom de fichier de commandes ». Convertir après écriture :

```powershell
$t = [System.IO.File]::ReadAllText($f)
[System.IO.File]::WriteAllText($f, (($t -replace "`r`n","`n") -replace "`n","`r`n"), (New-Object System.Text.ASCIIEncoding))
```

Et deux autres : **compter les tentatives d'un `set /p`** — un `.bat` dont l'entrée standard est fermée (lancé par un
script ou par un tuyau) boucle sans fin sur une invite qui ne lira jamais rien : trois essais, puis on rend la main,
comme `Adjointe.bat` ; et **aucun octet de contrôle** — un seul NUL suffit à faire cesser l'analyse du fichier, en
silence. Un nom de fichier accentué (`Chargé de projet.bat`) se trouve par un joker en ASCII (`Charg* de projet.bat`).
