# Reprise de VirtualFactory

## Statut du projet

La V1 de l'usine virtuelle est terminée. La source de référence est `models/jaamsim/jalons/Jalon5.cfg`, validée avec JaamSim 2026-09. L'atelier web local est un prototype. La vidéo, le site web public et l'exploitation approfondie des données reprennent sur demande explicite.

Les paramètres sont synthétiques. Le modèle sert à étudier les flux, la qualité et les arrêts d'une ligne de remplissage de poches de perfusion.

## Ce que couvre la V1

- Ordres de fabrication en 500 et 1 000 mL. Files à capacité limitée, blocage par format et conservation des reliquats pour le prochain ordre du même format.
- Réserve liquide, cuve de service, dosage, purge planifiée et reprise d'une dose interrompue.
- Réglage de 45 s avec l'opérateur lors d'un changement de format. Effet de stabilisation sur cinq poches.
- Entretien planifié et pannes au scellage. Loi de Weibull de forme 2, pour une moyenne de 38 min de marche avant panne. La doseuse a des arrêts planifiés.
- Rebut au scellage pour défaut ou délai de fermeture supérieur à 90 s, puis contrôle de volume et de microfuite. Le délai de fermeture est distinct de l'arrêt de 90 s avant la purge.
- Cartons par format et opérateur partagé entre approvisionnement, réparation et réglage. Bilans de matière, d'énergie et de coût, ainsi qu'un TRS de référence.

## Façon de travailler

- Répondre en français et expliquer les composants à partir du fichier actuel. Une question ou une remarque pendant une revue appelle une explication. Modifier le modèle sur demande.
- Travailler dans le même `Jalon5.cfg` que l'utilisateur, après son enregistrement dans JaamSim. Conserver ses vues, son cadrage, ses fenêtres et ses positions sauf demande explicite.
- Laisser les composants visibles, utiliser les labels natifs et placer les objets `Assign` dans le flux qu'ils traitent.
- Vérifier les paramètres JaamSim d'abord dans la documentation locale `reference/jaamsim/` (racine du dépôt), générée depuis la version installée, avant toute recherche en ligne. Les jalons précédents servent de références historiques.

## Vérifier et redémarrer

Le [README](README.md) décrit le lancement du modèle, de l'atelier web et des scripts. La [conception](docs/conception.md) détaille les hypothèses et les essais. Les validations portent notamment sur la reprise de dose, le blocage par format, le reliquat de campagne, le délai de fermeture et l'attente de l'opérateur.

L'atelier local a validé la lecture des états pendant l'exécution et le déplacement des poches sur le convoyeur du scellage au contrôle, puis la relecture. Le JAR et les données générées sont locaux. Régénérer les jeux synthétiques depuis la V1 avant de les utiliser.
