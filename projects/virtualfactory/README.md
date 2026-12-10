# VirtualFactory — remplissage de poches de perfusion

## Objectif

Construire progressivement une simulation pédagogique d'une ligne medtech afin d'étudier les flux, les files, la cadence, la qualité, les arrêts et les indicateurs industriels.

## Modèles JaamSim

- [`Jalon1.cfg`](models/jaamsim/jalons/Jalon1.cfg) — flux discret : arrivée des poches, remplissage, scellage, contrôle et tri.
- [`Jalon2.cfg`](models/jaamsim/jalons/Jalon2.cfg) — extension du flux avec transfert de liquide et conditionnement par cartons.
- [`Jalon3.cfg`](models/jaamsim/jalons/Jalon3.cfg) — prototype d'extension comportant des mécanismes supplémentaires, à examiner avant toute utilisation comme modèle de référence.
- [`Tutoriel_1_BasicProcess.cfg`](models/jaamsim/tutorials/Tutoriel_1_BasicProcess.cfg) — modèle d'apprentissage des composants de base.

La conception, les hypothèses, les paramètres provisoires et les indicateurs sont détaillés dans [`conception.md`](docs/conception.md).

## Ouvrir un modèle

Utiliser JaamSim 2026-09 et ouvrir le fichier `.cfg` voulu. Le JAR n'est pas inclus dans le dépôt ; il doit être téléchargé séparément depuis le site officiel de JaamSim.

## Limites du modèle

Les valeurs des modèles sont synthétiques et servent à vérifier la logique de simulation. Le projet ne décrit pas un procédé de fabrication médicale validé ; la chimie, la stérilité et les exigences réglementaires ne sont pas modélisées à ce stade.
