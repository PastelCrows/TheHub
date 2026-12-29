package hubregdumpneo;

import java.io.IOException;
import java.io.Writer;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

import net.neoforged.fml.common.Mod;

/**
 * Dumps every registry to disk, on NeoForge. The sibling of the Fabric `hubregdump`.
 *
 * <p>WHY A SECOND ONE. The Fabric dumper (item 57) captured Kewz's server and gave this project
 * an authority to check things against - `loot_ref_audit.py` used it to prove Legendary Monuments
 * was the only mod in the Cobblemon pack with dead loot references (item 78). But that authority
 * is HIS registry, which shares almost no namespaces with The Hub's tech and magic mods, so the
 * same audit run against The Hub would skip nearly everything and a clean result would mean
 * "could not judge" rather than "nothing wrong". Each NeoForge instance needs its own dump.
 *
 * <p>ONE SOURCE, EITHER MAPPING. The Fabric build has to name classes in intermediary
 * (`net.minecraft.class_310`); NeoForge runs with Mojang names (`net.minecraft.client.Minecraft`).
 * Rather than keep two divergent copies of the same reflection, each role carries a list of
 * candidate class names and the first that loads wins. That also means this exact file would
 * work on Fabric if its entrypoint were swapped.
 *
 * <p>Everything else is deliberately identical to the Fabric version, including the reasons:
 *
 * <ul>
 *   <li><b>Members are found by SHAPE, never by name.</b> On the Fabric side, composing Mojang's
 *       `client.txt` with FabricMC's intermediary mapping without descriptors resolved
 *       `Minecraft.getInstance` to a FIELD, which would have shipped a dumper that silently
 *       produced nothing. Shape-matching is immune to that and survives version bumps.</li>
 *   <li><b>Candidates are probed, not trusted.</b> `RegistryAccess` exposes two no-argument
 *       `Stream` methods - one of registry entries, one of ResourceKeys - and `Registry` exposes
 *       three no-argument `Set` methods (ResourceLocations, ResourceKeys, Map.Entry). The right
 *       one is identified by inspecting an element, because reflection erases generics.</li>
 *   <li><b>No event hook and no mixin.</b> A daemon thread polls for a client level, so the only
 *       dependency is the loader itself.</li>
 * </ul>
 *
 * <p>Writes to `<instance>/hubregdump/`. Client-side only, reads nothing but its own game, sends
 * nothing anywhere.
 */
@Mod("hubregdumpneo")
public class HubRegDumpNeo {

    /** Candidate class names per role: Mojang-mapped first, intermediary second. */
    private static final String[][] ROLES = {
        {"net.minecraft.client.Minecraft", "net.minecraft.class_310"},
        {"net.minecraft.client.multiplayer.ClientLevel", "net.minecraft.class_638"},
        {"net.minecraft.core.RegistryAccess", "net.minecraft.class_5455"},
        {"net.minecraft.core.Registry", "net.minecraft.class_2378"},
        {"net.minecraft.resources.ResourceKey", "net.minecraft.class_5321"},
        {"net.minecraft.resources.ResourceLocation", "net.minecraft.class_2960"},
    };
    private static final int MINECRAFT = 0, CLIENT_LEVEL = 1, REGISTRY_ACCESS = 2,
            REGISTRY = 3, RESOURCE_KEY = 4, RESOURCE_LOCATION = 5;

    private final List<String> log = new ArrayList<>();
    private volatile boolean dumpedThisSession = false;

    public HubRegDumpNeo() {
        Thread t = new Thread(this::watch, "hubregdumpneo-watch");
        t.setDaemon(true);
        t.start();
        System.out.println("[hubregdumpneo] watching for a world; a dump lands in hubregdump/ "
                + "a few seconds after one loads");
    }

    private static Class<?> role(int which) {
        for (String n : ROLES[which]) {
            try {
                return Class.forName(n);
            } catch (Throwable ignored) {
                // try the next mapping
            }
        }
        return null;
    }

    private void note(String s) {
        log.add(s);
        System.out.println("[hubregdumpneo] " + s);
    }

    /**
     * Polls rather than hooking an event, so nothing but the loader is required. Dumps once per
     * session and re-arms when the world goes away. Singleplayer counts: the integrated server's
     * registries reach the client exactly the same way a dedicated server's do.
     */
    private void watch() {
        while (true) {
            try {
                Thread.sleep(2000L);
                Object level = clientLevel();
                if (level == null) {
                    dumpedThisSession = false;
                    continue;
                }
                if (dumpedThisSession) {
                    continue;
                }
                Thread.sleep(8000L);
                if (clientLevel() == null) {
                    continue;
                }
                dumpedThisSession = true;
                dump();
            } catch (InterruptedException ie) {
                return;
            } catch (Throwable e) {
                note("watch loop error: " + e);
            }
        }
    }

    private static Method staticNoArgReturning(Class<?> owner, Class<?> ret) {
        for (Method m : owner.getMethods()) {
            if (Modifier.isStatic(m.getModifiers()) && m.getParameterCount() == 0
                    && ret.isAssignableFrom(m.getReturnType())) {
                return m;
            }
        }
        return null;
    }

    private static Method noArgReturning(Class<?> owner, Class<?> ret) {
        for (Method m : owner.getMethods()) {
            if (!Modifier.isStatic(m.getModifiers()) && m.getParameterCount() == 0
                    && ret.isAssignableFrom(m.getReturnType())) {
                m.setAccessible(true);
                return m;
            }
        }
        return null;
    }

    private static Field fieldOfType(Class<?> owner, Class<?> type) {
        for (Field f : owner.getDeclaredFields()) {
            if (type.isAssignableFrom(f.getType())) {
                f.setAccessible(true);
                return f;
            }
        }
        return null;
    }

    private Object clientLevel() throws Exception {
        Class<?> mcClass = role(MINECRAFT);
        Class<?> levelClass = role(CLIENT_LEVEL);
        if (mcClass == null || levelClass == null) {
            note("FAILED: no candidate class loaded for Minecraft or ClientLevel");
            return null;
        }
        Method getInstance = staticNoArgReturning(mcClass, mcClass);
        if (getInstance == null) {
            note("FAILED: no static no-arg method on " + mcClass.getName() + " returning itself");
            return null;
        }
        Object mc = getInstance.invoke(null);
        if (mc == null) {
            return null;
        }
        Field levelField = fieldOfType(mcClass, levelClass);
        if (levelField == null) {
            note("FAILED: no field of type " + levelClass.getName() + " on " + mcClass.getName());
            return null;
        }
        return levelField.get(mc);
    }

    private void dump() {
        Map<String, List<String>> out = new LinkedHashMap<>();
        try {
            Object level = clientLevel();
            Class<?> raClass = role(REGISTRY_ACCESS);
            Class<?> regClass = role(REGISTRY);
            Class<?> keyClass = role(RESOURCE_KEY);
            Class<?> locClass = role(RESOURCE_LOCATION);

            Method accessor = noArgReturning(level.getClass(), raClass);
            if (accessor == null) {
                note("FAILED: no no-arg method returning " + raClass.getName()
                        + " on " + level.getClass().getName());
                writeReport(out);
                return;
            }
            Object access = accessor.invoke(level);
            note("registry access via " + level.getClass().getSimpleName() + "."
                    + accessor.getName() + "()");

            boolean any = false;
            for (Method m : raClass.getMethods()) {
                if (m.getParameterCount() != 0
                        || !Stream.class.isAssignableFrom(m.getReturnType())) {
                    continue;
                }
                m.setAccessible(true);
                Object streamObj;
                try {
                    streamObj = m.invoke(access);
                } catch (Throwable t) {
                    continue;
                }
                if (!(streamObj instanceof Stream)) {
                    continue;
                }
                List<?> entries = ((Stream<?>) streamObj).toList();
                if (entries.isEmpty()) {
                    continue;
                }
                Object probe = entries.get(0);
                Method keyOf = noArgReturning(probe.getClass(), keyClass);
                Method regOf = noArgReturning(probe.getClass(), regClass);
                if (keyOf == null || regOf == null) {
                    continue;                   // the ResourceKey stream, not the entry stream
                }
                note("enumerating via " + raClass.getSimpleName() + "." + m.getName()
                        + "() -> " + entries.size() + " registries");
                for (Object e : entries) {
                    out.put(String.valueOf(keyOf.invoke(e)),
                            idsOf(regOf.invoke(e), regClass, locClass));
                }
                any = true;
                break;
            }
            if (!any) {
                note("FAILED: found no stream of registry entries on " + raClass.getName());
            }
            writeReport(out);
        } catch (Throwable e) {
            note("dump failed: " + e);
            try {
                writeReport(out);
            } catch (Throwable ignored) {
                // nothing further to do
            }
        }
    }

    /** Every id in one registry: the Set whose elements are actually ResourceLocations. */
    private static List<String> idsOf(Object registry, Class<?> regClass, Class<?> locClass)
            throws Exception {
        for (Method m : regClass.getMethods()) {
            if (m.getParameterCount() != 0 || !Set.class.isAssignableFrom(m.getReturnType())) {
                continue;
            }
            m.setAccessible(true);
            Object got;
            try {
                got = m.invoke(registry);
            } catch (Throwable t) {
                continue;
            }
            if (!(got instanceof Collection) || ((Collection<?>) got).isEmpty()) {
                continue;
            }
            Collection<?> c = (Collection<?>) got;
            Iterator<?> it = c.iterator();
            if (!locClass.isInstance(it.next())) {
                continue;                       // a Set of ResourceKeys or Map.Entry, not ids
            }
            List<String> ids = new ArrayList<>(c.size());
            for (Object o : c) {
                ids.add(String.valueOf(o));
            }
            ids.sort(null);
            return ids;
        }
        return List.of();
    }

    private static String esc(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"");
    }

    private void writeReport(Map<String, List<String>> out) throws IOException {
        Path dir = Paths.get("hubregdump");
        Files.createDirectories(dir);
        String stamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss"));

        Path json = dir.resolve("registries-" + stamp + ".json");
        try (Writer w = Files.newBufferedWriter(json, StandardCharsets.UTF_8)) {
            w.write("{\n \"diagnostics\": [\n");
            for (int i = 0; i < log.size(); i++) {
                w.write("  \"" + esc(log.get(i)) + "\"" + (i + 1 < log.size() ? "," : "") + "\n");
            }
            w.write(" ],\n \"registries\": {\n");
            int ri = 0;
            for (Map.Entry<String, List<String>> e : out.entrySet()) {
                w.write("  \"" + esc(e.getKey()) + "\": [");
                List<String> v = e.getValue();
                for (int i = 0; i < v.size(); i++) {
                    w.write((i == 0 ? "\n   " : ",\n   ") + "\"" + esc(v.get(i)) + "\"");
                }
                w.write(v.isEmpty() ? "]" : "\n  ]");
                w.write(++ri < out.size() ? ",\n" : "\n");
            }
            w.write(" }\n}\n");
        }

        Path txt = dir.resolve("summary-" + stamp + ".txt");
        try (Writer w = Files.newBufferedWriter(txt, StandardCharsets.UTF_8)) {
            w.write("hubregdumpneo " + stamp + "\nregistries: " + out.size() + "\n\n");
            List<String> names = new ArrayList<>(out.keySet());
            names.sort((a, b) -> out.get(b).size() - out.get(a).size());
            for (String n : names) {
                w.write(String.format("%6d  %s%n", out.get(n).size(), n));
            }
            w.write("\ndiagnostics:\n");
            for (String s : log) {
                w.write("  " + s + "\n");
            }
        }
        note("wrote " + json.toAbsolutePath() + " and " + txt.getFileName()
                + "  (" + out.size() + " registries)");
    }
}
