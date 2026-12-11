#!/bin/sh
# Reconstruit la documentation JaamSim locale à partir du JAR installé.
# Usage, depuis la racine du dépôt :
#   sh reference/jaamsim/outils/extraire.sh [chemin/vers/JaamSimXXXX.jar]
# Nécessite Java (javac) ; pdftotext est facultatif (texte du manuel).
set -eu

ICI=$(cd "$(dirname "$0")" && pwd)
REF=$(dirname "$ICI")
RACINE=$(cd "$REF/../.." && pwd)
JAR=${1:-$(ls "$RACINE"/JaamSim*.jar | tail -n 1)}
JAR=$(cd "$(dirname "$JAR")" && pwd)/$(basename "$JAR")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "JAR : $JAR"
rm -rf "$REF/mots-cles" "$REF/aide" "$REF/manuel" "$REF/exemples" "$REF/entrees"

# 1. Ressources livrées dans le JAR : manuel, aide intégrée, exemples, définitions.
(cd "$TMP" && unzip -q "$JAR" 'resources/documents/*' 'resources/help/*' 'resources/examples/*' 'resources/inputs/*')
mkdir -p "$REF/manuel" "$REF/aide" "$REF/entrees"
cp "$TMP"/resources/documents/* "$REF/manuel/"
cp "$TMP"/resources/help/* "$REF/aide/"
cp -R "$TMP/resources/examples" "$REF/exemples"
cp "$TMP"/resources/inputs/* "$REF/entrees/"

# 2. Versions texte, pour la recherche (grep).
if command -v pdftotext >/dev/null 2>&1; then
	for f in "$REF"/manuel/*.pdf; do pdftotext -layout "$f" "${f%.pdf}.txt"; done
fi
if command -v textutil >/dev/null 2>&1; then
	for f in "$REF"/aide/*.htm; do textutil -convert txt -output "${f%.htm}.txt" "$f" >/dev/null; done
fi

# 3. Référence des mots-clés et des sorties, générée depuis le code du JAR.
javac -cp "$JAR" -d "$TMP/classes" "$ICI/ExtraireReference.java"
java -Djava.awt.headless=true -cp "$TMP/classes:$JAR" ExtraireReference "$REF/mots-cles"

basename "$JAR" > "$REF/VERSION"
echo "Documentation reconstruite dans $REF"
