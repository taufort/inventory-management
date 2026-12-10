# meta/ : matériel hors-exécution du skill (audit et maintenance)

Ce dossier regroupe le matériel *sur* le skill (traçabilité des sources, justification des choix de conception, historique) qui sert à l'auditer et à le maintenir, mais qui n'est **pas opérationnel** pour exécuter la tâche que le skill décrit. Lecteurs : une personne (pas forcément technique), ou le LLM agissant comme auditeur ou mainteneur.

Ce README est **canonique et identique d'un skill à l'autre** : il porte la convention, à la place d'une consigne répétée dans chaque SKILL.md. Ne pas l'éditer skill par skill : la copie de référence est celle du skill de création de skills (`skill-crafting`), dont un script recopie les autres et dont le contrôle de livraison rejette une copie qui diverge ; sans eux, la modifier là et la recopier à l'identique dans chaque skill. La convention n'implique **aucune dépendance entre skills** à l'exécution : chaque skill reste autonome et porte sa propre copie.

## Chargement

Le SKILL.md ne renvoie à aucun fichier de ce dossier pour exécuter la tâche (il peut seulement signaler son existence) : par progressive disclosure, ce qui n'est pas demandé n'est pas chargé, donc ce matériel ne consomme pas de budget d'attention pendant l'exécution normale d'une tâche. Il reste **consultable en audit ou maintenance** et il est **livré avec le skill** (il voyage dans l'archive) pour rester auditable en aval. Le dossier est à la racine du skill (et non dans `references/`) pour rester hors de la découverte automatique que certains loaders appliquent à `references/` et `assets/`.

Règle d'accès : ne le consulter qu'en audit ou maintenance, pas pour exécuter la tâche que le skill décrit. Si une donnée d'ici devient nécessaire à l'exécution, c'est qu'elle était mal triée : sa place est alors dans `references/`. En ouvrant ce dossier, lire ce README d'abord, puis le seul fichier utile ; `journal.md` ne se lit qu'à la demande (une question d'historique, une mesure ancienne à retrouver), parce que tout fichier ouvert entre en entier dans le contexte.

## Contenu autorisé (et rien d'autre)

Au plus ces cinq fichiers, pour éviter que le dossier devienne un cimetière :

- `README.md` : ce fichier (la convention).
- `sources.md` : base centrale des sources citées `[SRC-XXX]`.
- `design-notes.md` : la conception en **état présent** (type de skill, curseur model-led ou human-led, décisions en vigueur, écarts assumés, matrice de qualité responsable), avec leur raison et l'alternative pesée.
- `journal.md` : l'historique (versions, mesures dépassées, corrections, comptes rendus de contrôles et d'évaluations d'anciennes versions), lu seulement à la demande.
- `capability-profile.md` (bonne pratique pour un skill non trivial) : profil de capacité mesuré, daté, avec les identifiants de modèle exacts (méthode : le skill de création de skills, `skill-crafting` ; à défaut, noter pour chaque mesure le modèle exact, la date, les cas et le score).

Un autre fichier (brouillon, débat interne, rapport brut) n'a pas sa place ici : il se range dans le versionnement du dépôt, ou se résume dans `journal.md`.

## sources.md : quoi, quand, comment, pourquoi

- **Quoi** : une entrée par source, avec un identifiant stable `[SRC-XXX]`, un titre, une référence vérifiable (URL ou DOI), un statut (vérifié / à vérifier) et l'endroit où elle est utilisée.
- **Quand** : dès qu'une donnée chiffrée, une citation ou une date est introduite dans le SKILL.md ou une reference ; l'entrée est ajoutée ici et l'identifiant `[SRC-XXX]` posé inline.
- **Comment** : inline, on écrit seulement `[SRC-XXX]` ; l'entrée complète vit ici.
- **Pourquoi** : sortir les justificatifs du SKILL.md préserve le budget d'attention tout en gardant la rigueur vérifiable.

## design-notes.md : quoi, quand, comment, pourquoi

- **Quoi** : la rationale de conception en **état présent** (pourquoi le skill est bâti ainsi aujourd'hui) et le registre des **écarts assumés** vs les recommandations, seuils ou vérifications standards. Chaque entrée dit ce qui tient aujourd'hui ; une entrée dépassée se corrige ou part dans `journal.md`, au lieu de s'empiler. Ni journal ni changelog : pas de section par version, pas de récit de correction, pas de compte rendu d'un contrôle passé. Une mesure qui fonde une décision en vigueur reste ici, résumée en une ou deux phrases (date, modèle, résultat), son détail dans `journal.md`.
- **Quand** : dès qu'un choix de conception mérite d'être explicité, qu'un choix s'écarte sciemment d'une recommandation, ou qu'une vérification (lint, non-régression, audit) remonte un point qu'on décide d'accepter durablement ; une remontée propre à une version (section renommée, fichier retiré) va dans `journal.md`.
- **Comment** : une entrée par point, schéma fixe : **écart ou décision / règle ou seuil dérogé (pour un écart) / raison / alternative(s) pesée(s) / condition de re-test**. Consigner l'alternative pesée est essentiel : un écart auto-justifié ne prouve pas qu'il soit le meilleur choix ; montrer ce qui a été écarté le rend contestable. Sous son titre, le fichier s'ouvre sur la ligne « Historique des versions et des mesures : `meta/journal.md`, à ne lire qu'à la demande. »
- **Budget** : 16 384 caractères visés, 32 768 au plus, parce que le fichier se lit en entier à chaque audit ou maintenance et qu'un registre qui grossit noie les décisions en vigueur. `run_checks.py`, le contrôle d'un skill que fournit le skill de création de skills (`skill-crafting`), avertit au-delà de la cible et échoue au-delà du plafond ; à défaut, compter les caractères du fichier. Au-delà de la cible : déplacer vers `journal.md` ce qui n'est plus en vigueur, puis condenser.
- **Pourquoi** : ce registre ne **prouve pas** la qualité du skill ; la preuve d'adéquation vient des évaluations et de la revue. Il sert à (1) rendre chaque écart explicite et contestable en audit, et (2) éviter qu'un audit re-signale en boucle des choix déjà arbitrés.

## journal.md : quoi, quand, comment, pourquoi

- **Quoi** : tout ce qui ne décrit plus l'état présent : sections par version, mesures et évaluations dépassées, récits de correction, comptes rendus de contrôles d'anciennes versions, décisions retirées.
- **Quand** : à chaque version, et chaque fois qu'une entrée de `design-notes.md` cesse d'être vraie ou qu'un compte rendu n'y sert plus.
- **Comment** : ordre chronologique, une section par version ou par date (`## 0.4.0 (AAAA-MM-JJ)`), ajoutée à la fin. Un passage qui quitte `design-notes.md` y est **déplacé par commande** (copie de lignes par script ou par l'éditeur, puis suppression), jamais retapé, parce qu'un historique réécrit de mémoire perd ou altère des détails sans que rien ne le signale. Le journal ne se réécrit pas : une erreur s'y corrige par une entrée datée.
- **Pourquoi** : garder l'historique hors de `design-notes.md` laisse ce dernier court et vrai, tout en gardant les mesures retrouvables. Le journal sert tant qu'aucun dépôt git ne porte l'historique du skill ; quand un dépôt le porte, l'historique nouveau va dans les messages de commit et les étiquettes de version, et le journal reste en l'état.

## Intégrité

Avant chaque livraison, vérifier que chaque `[SRC-XXX]` cité dans le skill a son entrée dans `sources.md`, qu'aucune entrée n'est orpheline et que chacune porte au moins un titre et une référence vérifiable : avec le contrôle d'intégrité des sources du skill de création de skills (`skill-crafting`), lancé sur le dossier du skill, ou à défaut à la main, en cherchant chaque identifiant cité. Vérifier aussi que le dossier ne contient que les cinq fichiers autorisés et que `design-notes.md` tient dans son budget.
