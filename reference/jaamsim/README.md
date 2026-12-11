# Documentation JaamSim locale

Documentation de référence de JaamSim, extraite du JAR installé (version dans [`VERSION`](VERSION)). Elle évite de chercher en ligne : la consulter en premier pour tout composant, mot-clé, sortie ou expression.

## Contenu

| Dossier | Contenu | Source | Fiabilité pour la version installée |
|---|---|---|---|
| `mots-cles/` | Une page par type d'objet (147) : mots-clés par catégorie avec description, valeur par défaut, valeurs acceptées et exemples, puis toutes les sorties avec unité et description. Index : [`mots-cles/INDEX.md`](mots-cles/INDEX.md). | Générée depuis le code du JAR | **Exacte** : c'est ce que lit l'éditeur de JaamSim |
| `aide/` | Aide intégrée de JaamSim, en `.htm` et en `.txt`. Pages de concepts : `Expressions`, `Thresholds`, `Maintenance and Breakdowns`, `States`, `Statistics`, `Probability Distributions`, `Performing Multiple Simulation Runs`, `Configuration File`, `Attributes and Custom Outputs`… | JAR (fichiers de 2023) | Bonne pour les concepts, peut manquer des nouveautés |
| `manuel/` | *JaamSim User Manual* en PDF et en texte (`.txt`). | JAR (fichier de 2023) | Bonne pour les concepts, peut manquer des nouveautés |
| `exemples/` | Les 91 modèles d'exemple officiels (`.cfg`), classés par palette, plus les exemples *Factory*, *Job Shop*, *Fill Orders*… | JAR | Exécutables dans la version installée |
| `entrees/` | Définitions internes chargées au démarrage : palettes d'objets (`*.inc`), unités disponibles (`units.inc`, `units-imperial.inc`). | JAR | Exacte |

En cas de désaccord entre `aide/` ou `manuel/` et `mots-cles/`, la page `mots-cles/` fait foi.

## Chercher

Depuis la racine du dépôt :

```sh
# Mots-clés et sorties d'un objet
less reference/jaamsim/mots-cles/Server.md

# Quel objet propose un mot-clé ou une sortie
grep -l "#### ImmediateThresholdList" reference/jaamsim/mots-cles/*.md
grep -n "| StateTimes |" reference/jaamsim/mots-cles/Server.md

# Fonctions et syntaxe des expressions
grep -n -i "lambda\|map(" reference/jaamsim/aide/Expressions.txt

# Exemples officiels qui utilisent un objet
grep -rl "Define EntityGate" reference/jaamsim/exemples
```

## Ce qui reste en ligne

- Forum des utilisateurs : https://groups.google.com/g/jaamsim-users (cas particuliers, comportements non documentés).
- Code source : https://github.com/jaamsim/jaamsim (pour lire la logique exacte d'un objet).

## Régénérer après un changement de version

Placer le nouveau JAR à la racine du dépôt, puis :

```sh
sh reference/jaamsim/outils/extraire.sh
```

Le script vide et reconstruit `mots-cles/`, `aide/`, `manuel/`, `exemples/` et `entrees/`. Il nécessite Java (`javac`) ; `pdftotext` (Homebrew `poppler`) et `textutil` (macOS) produisent les versions texte. Ces dossiers ne sont pas versionnés : seuls ce README et `outils/` le sont.
