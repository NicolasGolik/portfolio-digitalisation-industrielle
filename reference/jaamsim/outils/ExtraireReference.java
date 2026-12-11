import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import com.jaamsim.basicsim.Entity;
import com.jaamsim.basicsim.JaamSimModel;
import com.jaamsim.basicsim.ObjectType;
import com.jaamsim.input.Input;
import com.jaamsim.input.InputAgent;
import com.jaamsim.input.Keyword;
import com.jaamsim.input.OutputHandle;
import com.jaamsim.input.ValueHandle;

/**
 * Génère une référence Markdown des objets JaamSim à partir du JAR installé :
 * mots-clés (description, défaut, valeurs acceptées, exemples) et sorties.
 *
 * Usage : voir ../README.md (script extraire.sh).
 */
public class ExtraireReference {

	public static void main(String[] args) throws Exception {
		Path out = Path.of(args.length > 0 ? args[0] : "mots-cles");
		Files.createDirectories(out);

		JaamSimModel model = new JaamSimModel("reference");
		model.autoLoad();

		Map<String, List<String>> index = new TreeMap<>();
		int n = 0;
		for (ObjectType type : model.getObjectTypes()) {
			Class<? extends Entity> klass = type.getJavaClass();
			if (klass == null) continue;
			Entity ent;
			try {
				ent = InputAgent.defineEntityWithUniqueName(model, klass, null, "Ref" + klass.getSimpleName(), "_", true);
				if (ent == null) ent = model.createInstance(klass);
			}
			catch (Throwable t) {
				System.err.println("Ignoré : " + type.getName() + " (" + t + ")");
				continue;
			}
			if (ent == null) {
				System.err.println("Ignoré : " + type.getName() + " (instance non créée)");
				continue;
			}
			String name = type.getName();
			String palette = type.getLibraryName() == null ? "Autres" : type.getLibraryName();
			index.computeIfAbsent(palette, k -> new ArrayList<>()).add(name);
			Files.writeString(out.resolve(name + ".md"), page(model, name, palette, klass, ent), StandardCharsets.UTF_8);
			n++;
		}

		StringBuilder sb = new StringBuilder();
		sb.append("# Index des objets JaamSim\n\n");
		sb.append("Généré depuis le JAR installé. Un fichier par type d'objet.\n\n");
		for (Map.Entry<String, List<String>> e : index.entrySet()) {
			sb.append("## ").append(e.getKey()).append("\n\n");
			for (String s : e.getValue())
				sb.append("- [").append(s).append("](").append(s).append(".md)\n");
			sb.append("\n");
		}
		Files.writeString(out.resolve("INDEX.md"), sb.toString(), StandardCharsets.UTF_8);
		System.out.println(n + " types d'objets extraits dans " + out.toAbsolutePath());
		System.exit(0);
	}

	private static Map<Input<?>, Keyword> keywordAnnotations(Entity ent) {
		Map<Input<?>, Keyword> map = new IdentityHashMap<>();
		for (Class<?> c = ent.getClass(); c != null; c = c.getSuperclass()) {
			for (Field f : c.getDeclaredFields()) {
				Keyword k = f.getAnnotation(Keyword.class);
				if (k == null || !Input.class.isAssignableFrom(f.getType())) continue;
				try {
					f.setAccessible(true);
					Object v = java.lang.reflect.Modifier.isStatic(f.getModifiers()) ? f.get(null) : f.get(ent);
					if (v instanceof Input<?> in) map.put(in, k);
				}
				catch (Exception ignored) {}
			}
		}
		return map;
	}

	private static String cell(String s) {
		if (s == null) return "";
		return s.replace("\r", "").replace("\n", "<br>").replace("|", "\\|").trim();
	}

	private static String page(JaamSimModel model, String name, String palette, Class<?> klass, Entity ent) {
		StringBuilder sb = new StringBuilder();
		sb.append("# ").append(name).append("\n\n");
		sb.append("Palette : ").append(palette).append(" — classe Java `").append(klass.getName()).append("`\n\n");

		Map<Input<?>, Keyword> ann = keywordAnnotations(ent);

		// Mots-clés regroupés par catégorie, dans l'ordre de l'éditeur.
		Map<String, List<Input<?>>> byCat = new java.util.LinkedHashMap<>();
		for (Input<?> in : ent.getEditableInputs()) {
			if (in.getHidden() || in.isSynonym()) continue;
			byCat.computeIfAbsent(in.getCategory(), k -> new ArrayList<>()).add(in);
		}
		sb.append("## Mots-clés\n\n");
		for (Map.Entry<String, List<Input<?>>> e : byCat.entrySet()) {
			sb.append("### ").append(e.getKey()).append("\n\n");
			for (Input<?> in : e.getValue()) {
				Keyword k = ann.get(in);
				sb.append("#### ").append(in.getKeyword()).append("\n\n");
				if (k != null && !k.description().isBlank())
					sb.append(k.description().trim()).append("\n\n");
				String def = "";
				try { def = in.getDefaultString(model); } catch (Throwable ignored) {}
				if (def != null && !def.isBlank())
					sb.append("- Défaut : `").append(def.replace("`", "'")).append("`\n");
				String valid = "";
				try { valid = in.getValidInputDesc(); } catch (Throwable ignored) {}
				if (valid != null && !valid.isBlank())
					sb.append("- Valeurs acceptées : ").append(valid.replace("\n", " ").trim()).append("\n");
				if (k != null && k.exampleList().length > 0) {
					sb.append("- Exemples :\n");
					for (String ex : k.exampleList())
						sb.append("  - `").append(ex.replace("`", "'")).append("`\n");
				}
				sb.append("\n");
			}
		}

		sb.append("## Sorties\n\n");
		sb.append("| Sortie | Unité | Type | Description |\n|---|---|---|---|\n");
		for (ValueHandle h : OutputHandle.getAllOutputHandles(ent)) {
			String unit = h.getUnitType() == null ? "" : h.getUnitType().getSimpleName();
			String type = h.getReturnType() == null ? "" : h.getReturnType().getSimpleName();
			sb.append("| ").append(cell(h.getName())).append(" | ").append(unit)
			  .append(" | ").append(type).append(" | ").append(cell(h.getDescription())).append(" |\n");
		}
		return sb.toString();
	}
}
