package com.studyweave.a0;

import org.junit.jupiter.api.Test;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Every table created by a migration must be known to the isolation guard.
 *
 * <p>C5-R8 introduced plan_focus_segments but missed the guard's
 * APPLICATION_TABLES set: the full test suite stayed green because
 * {@code @SpringBootTest} does not run main()'s IsolationGuard, while a real
 * process refused to start ("contains tables this application never created").
 * This static guard closes that blind spot without weakening the check.
 */
class IsolationGuardTableCoverageTest {

    @Test
    void everyMigrationCreatedTableIsApprovedByTheGuard() throws Exception {
        Set<String> created = new HashSet<>();
        Pattern createTable = Pattern.compile(
                "(?is)CREATE\\s+TABLE(?:\\s+IF\\s+NOT\\s+EXISTS)?\\s+([a-z0-9_]+)");

        ClassLoader loader = getClass().getClassLoader();
        for (String location : List.of("db/migration", "db/migration-a1")) {
            var resources = loader.getResources(location);
            while (resources.hasMoreElements()) {
                var dir = resources.nextElement();
                if (!"file".equals(dir.getProtocol())) continue;
                java.nio.file.Path dirPath = java.nio.file.Path.of(dir.toURI());
                try (var files = java.nio.file.Files.list(dirPath)) {
                    for (java.nio.file.Path file : files.filter(p -> p.toString().endsWith(".sql")).toList()) {
                        String sql = java.nio.file.Files.readString(file, StandardCharsets.UTF_8);
                        Matcher matcher = createTable.matcher(sql);
                        while (matcher.find()) created.add(matcher.group(1));
                    }
                }
            }
        }
        assertThat(created).isNotEmpty();

        Field field = IsolationGuard.class.getDeclaredField("APPLICATION_TABLES");
        field.setAccessible(true);
        @SuppressWarnings("unchecked")
        Set<String> approved = (Set<String>) field.get(null);

        assertThat(approved)
                .as("every migrated table must be in APPLICATION_TABLES")
                .containsAll(created);
        assertThat(Modifier.isPrivate(field.getModifiers())).isTrue();
    }
}
