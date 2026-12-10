# VirtualFactory — remplissage de poches de perfusion

## Objectif

Construire progressivement une simulation pédagogique d'une ligne medtech afin d'étudier les flux, les files, la cadence, la qualité, les arrêts et les indicateurs industriels.

**Statut : V1 terminée au jalon 5.** Le point de reprise pour un autre assistant est dans [AGENTS.md](AGENTS.md). La vidéo de présentation, le site public et l'analyse approfondie des données sont reportés.

## Modèles JaamSim

- [`Jalon1.cfg`](models/jaamsim/jalons/Jalon1.cfg) — flux discret : arrivée des poches, remplissage, scellage, contrôle et tri.
- [`Jalon2.cfg`](models/jaamsim/jalons/Jalon2.cfg) — extension du flux avec transfert de liquide et conditionnement par cartons.
- [`Jalon3.cfg`](models/jaamsim/jalons/Jalon3.cfg) — prototype d'extension comportant des mécanismes supplémentaires, à examiner avant toute utilisation comme modèle de référence.
- [`Jalon4.cfg`](models/jaamsim/jalons/Jalon4.cfg) — rejets au scellage, purge et reprise de dose, stock de cartons, opérateur partagé et deux formats.
- [`Jalon5.cfg`](models/jaamsim/jalons/Jalon5.cfg) — modèle de référence V1 : ordres de fabrication, blocage par format, qualité et usure liées au procédé, TRS et bilans.
- [`Tutoriel_1_BasicProcess.cfg`](models/jaamsim/tutorials/Tutoriel_1_BasicProcess.cfg) — modèle d'apprentissage des composants de base.

La conception, les hypothèses, les paramètres provisoires et les indicateurs sont détaillés dans [`conception.md`](docs/conception.md).

## Ouvrir un modèle

Utiliser JaamSim 2026-09 et ouvrir le fichier `.cfg` voulu. Le JAR n'est pas inclus dans le dépôt ; il doit être téléchargé séparément depuis le site officiel de JaamSim.

## Limites du modèle

Les valeurs des modèles sont synthétiques et servent à vérifier la logique de simulation. Le projet ne décrit pas un procédé de fabrication médicale validé ; la chimie, la stérilité et les exigences réglementaires ne sont pas modélisées à ce stade.

## Atelier web local

Depuis la racine du dépôt, avec Python 3.10+ et le JAR JaamSim 2026-09 :

```sh
python3 projects/virtualfactory/lab/atelier.py
```

Ouvrir http://127.0.0.1:8765 pour choisir un scénario, changer l'inter-arrivée ou la graine et suivre le scellage et le convoyeur vers le contrôle. Le mode direct avance à 20 secondes simulées par seconde réelle. À la fin du calcul, le curseur permet de relire le même historique. L'atelier conserve la session de l'onglet lors d'un rechargement. Les simulations terminées restent lisibles après relance du serveur.

```sh
python3 projects/virtualfactory/lab/simulation.py compare
python3 projects/virtualfactory/lab/simulation.py datasets --output outputs/jaamsim/jalon5-nouveaux-jeux
```

Les résultats de comparaison, les exports CSV et les sessions locales se trouvent sous `outputs/jaamsim/jalon5/` pour les essais déjà réalisés. `--output` modifie ce dossier et `--jar` permet d'indiquer un autre emplacement pour JaamSim. L'atelier écoute sur la boucle locale.

Les résultats générés restent locaux. Pour exploiter la V1 actuelle, régénérer les comparaisons et les jeux de données depuis `Jalon5.cfg`.
