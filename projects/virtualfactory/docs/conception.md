# VirtualFactory — remplissage de poches de perfusion

## Statut et périmètre

Chaîne de référence retenue pour la conception. Il s'agit d'un modèle pédagogique à données synthétiques, pas d'une gamme de fabrication ni d'une validation d'un dispositif médical.

## Flux conceptuel

**Flux discret des unités**

Poches vides → file avant remplissage → remplissage → file avant scellage → scellage → convoyeur → file avant contrôle → contrôle qualité → tri conforme / rebut. Les poches conformes attendent en file puis sont conditionnées par lots de cinq, avant un convoyeur d'expédition et la sortie. Les rebuts sortent séparément.

Une entité JaamSim représente une poche jusqu'au conditionnement. `Pack` rassemble cinq poches dans un `EntityContainer` représentant un carton ; chaque poche demande 1 s de temps de conditionnement, soit 5 s par carton complet. Un convoyeur d'expédition transporte ensuite le carton vers la sortie. Les valeurs sont provisoires. En fin de simulation, une file de conditionnement peut contenir moins de cinq poches : elles ne constituent pas un carton expédié.

**Flux liquide du jalon 2**

Cuve d'alimentation → débit fixe commandé par l'état du poste de remplissage → cuve de liquide transféré.

Le débit est actif pendant le service du poste. Chaque poche a un volume cible de démonstration de 0,5 L ; son temps de remplissage est calculé par `volume cible / débit`. Le circuit est donc relié au cycle discret et la cuve réceptrice cumule le liquide effectivement transféré. Pour l'instant, les cuves représentent une réserve et un total consommé : le modèle ne représente pas encore de tuyauterie hydraulique détaillée, de pompe, de pression, de niveau variable pilotant le poste, ni de volume propre à chaque poche après remplissage.

## Hypothèses de la première version

- Une seule référence de poche et un seul flux de production.
- Chaque poche vide suit le même routage.
- Les temps sont des valeurs provisoires synthétiques pour vérifier la logique, pas des données industrielles.
- Le remplissage, le scellage et le contrôle sont représentés par des postes discrets.
- Une loi exponentielle provisoire génère les arrivées ; les durées de scellage et de contrôle suivent des lois uniformes provisoires.
- Un taux de conformité synthétique permet de vérifier le tri vers la sortie conforme ou le rebut.
- La chimie, la stérilité, le nettoyage en place, la réglementation et les spécifications médicales ne sont pas modélisés dans ce premier jalon.

## Paramètres provisoires du jalon 1

| Paramètre | Valeur de démonstration | Statut |
|---|---:|---|
| Inter-arrivée des poches | Exponentielle, moyenne 12 s | Synthétique, à remplacer |
| Temps de remplissage | Uniforme 8–12 s | Synthétique, utilisé au jalon 1 |
| Temps de scellage | Uniforme 4–6 s | Synthétique, à remplacer |
| Temps de contrôle | Uniforme 3–5 s | Synthétique, à remplacer |
| Conformité au contrôle | 98 % | Hypothèse de test, non mesurée |
| Durée de simulation | 8 h | Paramètre de démonstration |

## Paramètres liquides provisoires du jalon 2

| Paramètre | Valeur de démonstration | Statut |
|---|---:|---|
| Volume cible par poche | 0,5 L | Valeur de démonstration, à définir |
| Débit de remplissage | 0,05 L/s | Débit fixe de démonstration |
| Temps de remplissage | 10 s (= 0,5 L / 0,05 L/s) | Calculé dans le modèle du jalon 2 |

## Paramètres de transfert et de conditionnement du jalon 2

| Paramètre | Valeur de démonstration | Statut |
|---|---:|---|
| Convoyeur scellage → contrôle | 5 s de trajet | Hypothèse synthétique |
| Taille d'un carton | 5 poches conformes | Choix de démonstration |
| Temps de conditionnement | 1 s par poche, donc 5 s par carton complet | Hypothèse synthétique |
| Convoyeur d'expédition | 8 s de trajet par carton | Hypothèse synthétique |

## Indicateurs à suivre

- Poches générées, conformes et rejetées.
- Débit par poste et débit de sortie.
- Longueur moyenne et maximale des files.
- Taux d'utilisation des postes.
- Temps de traversée et temps d'attente par poche.
- Pour l'extension liquide : volume total consommé, débit de remplissage et écart au volume cible.
- Pour les extensions ultérieures : arrêts, pannes, maintenance, énergie et coûts.

## Construction progressive dans JaamSim

1. **Jalon 1 — flux discret** : arrivées, remplissage, scellage, contrôle et tri conforme/rebut ; testé.
2. **Jalon 2 — liquide, transfert et conditionnement** : débit fixe actif pendant le remplissage, deux convoyeurs et cartons de cinq poches conformes ; testé sur 8 h.
3. **Jalon 3 — exploitation de la ligne** : capacités finies, réapprovisionnement liquide, défauts par poche, maintenance et pannes, indicateurs, énergie et coûts. Validé sur un scénario nominal et trois scénarios de contrainte.

Chaque jalon est vérifié avant d'ajouter le suivant.

### Résultat de validation du jalon 2

Exécution JaamSim 2026-09, 8 h simulées, paramètres synthétiques ci-dessus : 2 378 poches traitées au remplissage, 2 335 poches conformes conditionnées dans 467 cartons complets, 40 rebutées, deux poches conformes en attente du prochain lot et une poche encore dans le contrôle à l'arrêt. La cuve d'alimentation passe de 5,000 à 3,811 m³ et la cuve de transfert atteint 1,189 m³. Le bilan liquide correspond à 2 378 × 0,0005 m³ par poche ; le bilan cartons correspond à 467 × 5 poches. Ces chiffres vérifient la logique du modèle, pas des objectifs industriels.


## Jalon 3 — configuration de référence

Ouvrir `Tutoriels/VirtualFactory_PochesPerfusion_Jalon3.cfg` dans JaamSim. Pour exécuter le modèle sans interface depuis le dossier du projet :

```sh
java -jar JaamSim2026-09.jar Tutoriels/VirtualFactory_PochesPerfusion_Jalon3.cfg -h
```

Le fichier `VirtualFactory_PochesPerfusion_Jalon3.dat` contient les résultats de fin de simulation. Dans la vue 2D, le flux de production est au centre, les lois de cycle et de qualité sont espacées au-dessus, et les éléments du circuit liquide et de maintenance sont en dessous.

| Élément | Règle du modèle |
|---|---|
| Approvisionnement | Arrivées exponentielles, moyenne 12 s. Le générateur se met en attente quand le tampon d'entrée est plein. |
| Convoyeurs | 4 s du remplissage au scellage, 5 s du scellage au contrôle et 8 s pour l'expédition. |
| Capacités | Entrée 12, scellage 6, contrôle 6, cartonnage 10. Les transferts vers le scellage et le contrôle réservent de la place aux poches déjà en transit. Les seuils pilotent l'arrêt et la reprise. `MaxValidLength` reste un contrôle de cohérence. |
| Liquide | Une réserve de 5 000 L alimente une cuve de service de 150 L par un transfert de 0,10 L/s. Le transfert s'enclenche à 20 L et s'arrête à 80 L. En dessous de 1 L, le poste attend avant de lancer un nouveau remplissage. |
| Remplissage | Cible 500 mL, dose simulée uniforme de 490 à 510 mL et débit de 50 mL/s. Le temps de cycle dépend de la dose tirée. Le débit est intégré par pas de 0,1 s. |
| Qualité | Le contrôle dure de 3 à 5 s. Une poche hors de ±9,9 mL est orientée au rebut. Une fuite est simulée par un tirage à 1 %. Le motif volume est prioritaire lorsque les deux défauts coexistent. |
| Cartonnage | Cinq poches conformes par carton. Temps uniforme de 0,8 à 1,2 s par poche. Le comptage d'expédition lit le contenu du carton à son arrivée. |
| Panne et entretien | Scellage uniquement. Intervalle exponentiel moyen de 35 minutes de marche entre pannes. Réparation de 2 à 5 minutes. Entretien de 3 minutes toutes les 2 heures, après la tâche en cours. |
| Indicateurs | Poches, cartons, motifs de rebut, rendement qualité, débit d'expédition, traversée des poches expédiées, longueurs et attentes des files, utilisation des postes, durées de panne et d'entretien. |
| Énergie | Puissances de marche retenues : 2 kW au remplissage, 3 au scellage, 1 au contrôle, 0,6 au cartonnage, 0,3 par convoyeur et 0,4 pour le transfert liquide. |
| Coûts | 0,12 € par poche lancée, 5 €/m³ de liquide, 0,35 € par carton engagé en expédition, 0,03 € par rebut, 25 €/h de main-d'œuvre, 45 €/h de panne ou d'entretien, 0,20 €/kWh. Coûts machines en marche de 12, 9, 6 et 5 €/h respectivement pour remplissage, scellage, contrôle et cartonnage. |

Toutes les valeurs sont des hypothèses synthétiques. Le transfert représente la fonction d'une pompe par un débit imposé. La pression et les pertes de charge restent hors du modèle. La dose est conservée comme attribut de la poche, tandis que le circuit calcule le volume transféré cumulé. La cuve de cumul peut inclure du liquide de poches qui n'ont pas encore atteint le contrôle. Le coût par poche expédiée répartit les charges du poste de 8 h sur les sorties, y compris les charges déjà engagées sur l'encours.

### Vérification dans JaamSim 2026-09 sur 8 heures

| Scénario | Modification | Résultat |
|---|---|---|
| Nominal | Réglages du fichier | 2 332 poches lancées, 2 329 sorties du remplissage et 2 327 contrôlées. 456 cartons de 5 expédiés et 44 rebuts (11 volume et 33 fuite). Trois conformes en attente du prochain lot. |
| Contrôle ralenti | Contrôle uniforme de 22 à 24 s | File de contrôle à 6, tampon de scellage à 6, entrée à 12. La production continue à un débit réduit et expédie 243 cartons. |
| Cartonnage ralenti | Mise en carton de 19 à 21 s par poche | Tampon de conditionnement à 10. Le blocage se propage jusqu'à l'entrée. 286 cartons expédiés. |
| Alimentation liquide limitée | Débit de réapprovisionnement de 0,01 L/s | Le seuil de disponibilité se ferme 536 fois, avec reprises après réapprovisionnement. 139 cartons expédiés. |

Sur le scénario nominal, le remplissage est utilisé à 80,9 %. La traversée moyenne d'une poche expédiée est de 94,5 s. Le scellage cumule 7,1 min de panne et 9 min d'entretien. Le transfert de liquide atteint 1 165 L. La consommation calculée est de 28,90 kWh et le coût calculé est de 789,84 €, soit 0,346 € par poche expédiée.

## Jalon 4 — pertes en amont et deux formats

Ouvrir `models/jaamsim/jalons/Jalon4.cfg` dans JaamSim 2026-09. Toutes les valeurs restent des hypothèses de simulation.

| Extension | Comportement retenu |
|---|---|
| Rejet au scellage | 1,5 % de rejets immédiats modélisés après le cycle de scellage. Ces poches avaient déjà été remplies. Les microfuites restent traitées au contrôle final. |
| Purge | Un arrêt planifié de 90 s par heure est suivi d'une purge de 20 s à 50 mL/s vers une cuve de purge indépendante, soit 1 L par séquence nominale. |
| Dose interrompue | Le poste suspend la dose en cours. Après la purge, il reprend la même poche et termine le volume restant. Le modèle suppose que le circuit de purge peut être isolé de la poche. |
| Stocks de cartons | Deux stocks physiques. Lorsque le stock projeté d'un format, livraisons en cours comprises, descend sous trois cartons, le générateur en commande cinq. Le cartonnage attend à la fois un carton et un lot complet de poches. |
| Opérateur partagé | Un seul opérateur transporte les cartons et répare le scellage. Le transport occupe l'opérateur pendant 24 s par carton. Une réparation attend si l'opérateur est déjà occupé. |
| Formats | Campagnes alternées de deux heures, 500 mL et 1 L. Le format est fixé à l'entrée de la poche. Le réglage de 45 s attend une doseuse libre lors du passage effectif au nouveau format. Les cartons contiennent cinq poches de 500 mL ou quatre poches de 1 L. |

### Vérifications du procédé

- **Nominal, 8 h**. 23 rejets immédiats au scellage et 38 au contrôle final. 8 L purgés dans la cuve dédiée. Trois changements de format et 386 cartons expédiés (220 cartons de 500 mL et 166 cartons de 1 L, soit 1 764 poches au total). Environ 22 s d'attente de l'opérateur avant réparation du scellage sur cette exécution.
- **Dose interrompue après 4 s**. Avec une seule poche de 500 mL, 200 mL sont transférés avant l'arrêt. Après la purge de 1 L, la dose reprend jusqu'à un total de 500 mL et une seule poche quitte le remplissage.
- **Pénurie de cartons**. Avec un transport de 150 s par carton, les deux files de conditionnement atteignent leur capacité de dix poches. Le blocage se propage en amont et 184 cartons sont expédiés sur 8 h.

Les résultats utilisent les compteurs du modèle. La cuve de transfert cumule toutes les doses physiques simulées, y compris les poches rejetées et les doses en cours. La cuve de purge cumule uniquement le débit de purge.

## Jalon 5 — ordres, analyses et atelier local

- Le plan nominal lance quatre ordres successifs de 367, 411, 389 et 402 poches, aux formats 500 mL, 1 L, 500 mL et 1 L. La liste `Formats` contient directement les volumes en mL (`{500,1000,500,1000}`). Les quantités sont des quantités lancées. Un rebut ne déclenche pas automatiquement un remplacement. Lors d'un changement de format, le poste attend la disponibilité de la doseuse et de l'opérateur partagé. Il réserve l'opérateur pendant les 45 s de réglage, puis le libère. Au même format, la poche passe sans régler ni attendre l'opérateur. Les deux chemins respectent l'ordre de la file d'entrée.
- Les poches conformes des lots incomplets restent dans la file de leur format. Elles peuvent rejoindre le prochain carton de ce format. Les ordres et les poches restent identifiables, même si un carton regroupe deux ordres du même format.
- Le contrôle choisit la première poche dont la file de destination a de la place. Il retient donc une poche avant inspection lorsque la file de son format est pleine. Le passage de l'autre format dépend de sa présence dans le tampon de contrôle.
- La dose présente un décalage sur les cinq premières poches après réglage. Le risque simulé de microfuite augmente avec le temps de marche du scellage depuis la dernière réparation. La durée jusqu'à la panne suit une loi de Weibull d'indice de forme 2 et d'échelle 42,87841 min, soit une moyenne de 38 min de marche. Ce choix synthétique fait croître le risque avec le temps de marche, sans imposer de borne à 52 min. La réparation réinitialise l'usure au cycle suivant. La vibration est un signal synthétique bruité.
- Le TRS est une mesure de référence à l'échelle de la ligne, rapportée à l'horizon planifié de simulation. Il utilise le temps de fonctionnement au scellage et des temps idéaux pondérés par format, à 360 et 180 poches/h. Les fins d'ordre sans demande restent incluses dans cet horizon. Les états du scellage et les causes au remplissage et au contrôle sont visibles pendant le scénario.
- Le bilan sépare les litres purgés, expédiés et rebutés. Le solde en encours inclut le résidu numérique lié au pas de 0,1 s du circuit liquide. Ce solde peut être légèrement négatif quand l'encours réel est proche de zéro. L'énergie de marche conserve les puissances du jalon 3. Des puissances supplémentaires s'appliquent aux temps d'attente et d'arrêt selon le poste.

### Essais ciblés

- En coupant l'approvisionnement en cartons de 500 mL, la file atteint dix poches. Six cartons de 1 L sont quand même expédiés.
- Les trois poches conformes laissées par le premier ordre de 500 mL attendent pendant l'ordre de 1 L. Elles sont mises en carton avec les deux poches du dernier ordre de 500 mL.
- Quatre configurations ont été répétées avec cinq graines communes. Les volumes expédiés sont identiques en moyenne sur le poste de 8 h pour ce carnet fini. L'attente avant réparation distingue les règles de priorité. La réparation prioritaire donne environ 18 s d'attente cumulée en moyenne, contre 66 s avec les livraisons en concurrence à même priorité.
- Les instantanés natifs sont lus toutes les secondes simulées. Un essai en direct a observé l'état du scellage et la progression des poches sur le convoyeur avant la fin de JaamSim. La même source alimente la relecture.

### Jeux de données

Les CSV de qualité regroupent les poches qui atteignent le contrôle. Les nouveaux exports utilisent `format_ml` (500 ou 1000). Dans les anciens fichiers, la colonne `format` utilisait les codes 1 et 2. Le verdict 1 indique une poche conforme, 2 un défaut de volume et 3 une microfuite. Pour prédire en amont du contrôle, choisir les variables disponibles au moment de la prédiction. La dose, si elle n'a pas encore été mesurée à ce moment, doit être écartée des entrées.

Le CSV de maintenance utilise des instants pendant la marche du scellage. L'étiquette indique si un arrêt classé en panne commence dans les 60 prochaines secondes simulées. Les 60 dernières secondes de l'essai sont exclues faute de recul suffisant. Les graines 1001–1005 servent à l'entraînement et 2001–2003 à l'évaluation. Les deux ensembles contiennent les classes d'intérêt. Les lignes issues de la même simulation restent ensemble.

### Délai maximal entre dosage et fermeture

Le seuil `DelaiFermetureMax` de `Ejecter_Scellage` vaut 90 s. Deux objets `Assign` mémorisent la fin du dosage et la fin de la fermeture. Le rejet pour délai dépassé est prioritaire sur le tirage de défaut. À 90 s exactement, le critère de délai est satisfait. Les deux motifs alimentent le même bac de rebut et le même bilan matière, avec des compteurs séparés.

La doseuse et le scellage vérifient la place disponible avant de lancer un cycle. Le convoyeur associé et la file aval n'ont qu'un seul poste d'alimentation, ce qui réserve la place jusqu'à la fin du cycle. Les horodatages correspondent ainsi à la fin de l'opération et excluent une attente après fermeture. Les 90 s sont une hypothèse de simulation. Les tableaux de comparaison et les CSV générés avant cette règle correspondent à la configuration précédente.
