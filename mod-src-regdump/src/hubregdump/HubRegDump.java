package hubregdump;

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

import net.fabricmc.api.ClientModInitializer;

/**
 * Dumps every registry the SERVER sent this client, to find out what a server-side pack contains.
 *
 * <p>THE PROBLEM THIS SOLVES. Most of a multiplayer pack is invisible from the client: biomes,
 * worldgen, structures and loot tables are loaded from server-side datapacks and never exist as
 * files on a player's machine. Scanning a client instance for
 * {@code data/<ns>/worldgen/biome/*.json} finds only what MODS ship - measured at 23 definitions
 * in the pack this was written for, against a server reported to carry well over a thousand.
 *
 * <p>But a server MUST send the client its dynamic registries at join, because that is how the
 * client knows what colour to paint grass in a biome it has never heard of. Those registries are
 * sitting in memory the whole time you are connected. This walks them and writes them out.
 *
 * <p>WHAT IT CAN AND CANNOT SEE. The synced set covers biome definitions, dimension types, damage
 * types, enchantments, recipes, advancements, chat types, trim patterns and materials, painting
 * and wolf variants, and tags. It does NOT cover configured or placed features, structures, noise
 * settings, loot tables, or any worldgen PLACEMENT - the server keeps those. So this yields the
 * biome LIST, never the map layout. Said plainly here so the output is not mistaken for the
 * whole pack.
 *
 * <p>WHY REFLECTION, AND WHY STRUCTURAL. This has to run on a Fabric client, where Minecraft is
 * remapped to intermediary names, and it is built without Gradle or Loom - so there is no
 * mapping-aware compiler step and no refmap. Only the six CLASS names are hardcoded, taken from
 * the official intermediary mapping for 1.21.1 (composed from Mojang's own {@code client.txt}
 * and FabricMC's {@code intermediary-1.21.1-v2}), because class names resolved unambiguously.
 *
 * <p>Member names deliberately are NOT hardcoded. Composing the two mappings for members needs
 * descriptors to disambiguate, and a first attempt without them resolved
 * {@code Minecraft.getInstance} to {@code field_1704} - a field, not the method. Shipping that
 * would have produced a mod that silently dumped nothing. So every member is found by SHAPE
 * instead: the static no-argument method returning Minecraft, the field whose type is
 * ClientLevel, the no-argument method returning RegistryAccess, and so on. That is both immune
 * to my mapping arithmetic and more likely to survive a Minecraft version bump.
 *
 * <p>Every resolution step is recorded and written into the output, and a failure says which
 * step failed rather than producing an empty file - a dump tool that reports "nothing here"
 * because it could not find its own entry point is worse than one that crashes.
 */
public class HubRegDump implements ClientModInitializer {

    /** Intermediary class names for 1.21.1. Verified against the official mapping, not memory. */
    private static final String MINECRAFT = "net.minecraft.class_310";       // client.Minecraft
    private static final String CLIENT_LEVEL = "net.minecraft.class_638";    // multiplayer.ClientLevel
    private static final String REGISTRY_ACCESS = "net.minecraft.class_5455";// core.RegistryAccess
    private static final String REGISTRY = "net.minecraft.class_2378";       // core.Registry
    private static final String RESOURCE_KEY = "net.minecraft.class_5321";   // resources.ResourceKey
    private static final String RESOURCE_LOCATION = "net.minecraft.class_2960"; // resources.ResourceLocation

    private final List<String> log = new ArrayList<>();
    private volatile boolean dumpedThisSession = false;

    @Override
    public void onInitializeClient() {
        Thread t = new Thread(this::watch, "hubregdump-watch");
        t.setDaemon(true);
        t.start();
        System.out.println("[hubregdump] watching for a world to join; "
                + "a dump is written to hubregdump/ a few seconds after you connect");
    }

    /**
     * Polls for a client world rather than hooking an event, so the mod needs no Fabric API
     * module and no mixin - only fabric-loader, which is not remapped. Dumps once per session
     * and re-arms when the world goes away.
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
                // let the registry sync and the first chunks settle before reading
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

    private void note(String s) {
        log.add(s);
        System.out.println("[hubregdump] " + s);
    }

    // ---- structural lookups -------------------------------------------------------------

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
        Class<?> mcClass = Class.forName(MINECRAFT);
        Class<?> levelClass = Class.forName(CLIENT_LEVEL);
        Method getInstance = staticNoArgReturning(mcClass, mcClass);
        if (getInstance == null) {
            note("FAILED: no static no-arg method on " + MINECRAFT + " returning itself");
            return null;
        }
        Object mc = getInstance.invoke(null);
        if (mc == null) {
            return null;
        }
        Field levelField = fieldOfType(mcClass, levelClass);
        if (levelField == null) {
            note("FAILED: no field of type " + CLIENT_LEVEL + " on " + MINECRAFT);
            return null;
        }
        return levelField.get(mc);
    }

    // ---- the dump -----------------------------------------------------------------------

    private void dump() {
        try {
            Object level = clientLevel();
            Class<?> raClass = Class.forName(REGISTRY_ACCESS);
            Class<?> regClass = Class.forName(REGISTRY);
            Class<?> keyClass = Class.forName(RESOURCE_KEY);
            Class<?> locClass = Class.forName(RESOURCE_LOCATION);

            Method accessor = noArgReturning(level.getClass(), raClass);
            if (accessor == null) {
                note("FAILED: no no-arg method returning " + REGISTRY_ACCESS
                        + " on " + level.getClass().getName());
                writeReport(new LinkedHashMap<>());
                return;
            }
            Object access = accessor.invoke(level);
            note("registry access via " + level.getClass().getSimpleName() + "."
                    + accessor.getName() + "()");

            Map<String, List<String>> out = new LinkedHashMap<>();
            boolean any = false;
            for (Method m : raClass.getMethods()) {
                if (m.getParameterCount() != 0 || !Stream.class.isAssignableFrom(m.getReturnType())) {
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
                    continue;                       // not the registry-entry stream
                }
                note("enumerating via " + REGISTRY_ACCESS + "." + m.getName()
                        + "() -> " + entries.size() + " registries");
                for (Object e : entries) {
                    Object key = keyOf.invoke(e);
                    Object reg = regOf.invoke(e);
                    String name = String.valueOf(key);
                    List<String> ids = idsOf(reg, regClass, locClass);
                    out.put(name, ids);
                }
                any = true;
                break;
            }
            if (!any) {
                note("FAILED: found no stream of registry entries on " + REGISTRY_ACCESS);
            }
            writeReport(out);
        } catch (Throwable e) {
            note("dump failed: " + e);
            try {
                writeReport(new LinkedHashMap<>());
            } catch (Throwable ignored) {
                // nothing further to do
            }
        }
    }

    /** Every id in one registry, found by locating the Set whose elements are ResourceLocations. */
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
            if (!(got instanceof Collection)) {
                continue;
            }
            Collection<?> c = (Collection<?>) got;
            if (c.isEmpty()) {
                continue;
            }
            Iterator<?> it = c.iterator();
            Object first = it.next();
            if (!locClass.isInstance(first)) {
                continue;                           // some other Set, e.g. of ResourceKeys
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

        // the JSON: every registry and every id in it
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

        // a summary small enough to paste into chat
        Path txt = dir.resolve("summary-" + stamp + ".txt");
        try (Writer w = Files.newBufferedWriter(txt, StandardCharsets.UTF_8)) {
            w.write("hubregdump " + stamp + "\n");
            w.write("registries synced from the server: " + out.size() + "\n\n");
            List<String> names = new ArrayList<>(out.keySet());
            names.sort((a, b) -> out.get(b).size() - out.get(a).size());
            for (String n : names) {
                w.write(String.format("%6d  %s%n", out.get(n).size(), n));
            }
            w.write("\nNOT INCLUDED, because a server never sends these: configured and placed\n");
            w.write("features, structures, noise settings, loot tables, worldgen placement.\n");
            w.write("\ndiagnostics:\n");
            for (String s : log) {
                w.write("  " + s + "\n");
            }
        }
        note("wrote " + json.toAbsolutePath() + " and " + txt.getFileName()
                + "  (" + out.size() + " registries)");
    }
}
