package com.studyweave.a0;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest(properties = {
        "studyweave.a1.enabled=true",
        "spring.flyway.locations=classpath:db/migration,classpath:db/migration-a1"})
class A1IsolationGuardIntegrationTest {
    @Value("${STUDYWEAVE_DB_URL}")
    private String url;
    @Value("${STUDYWEAVE_DB_USER}")
    private String user;
    @Value("${STUDYWEAVE_DB_PASSWORD}")
    private String password;
    @Autowired
    private JdbcTemplate database;

    @Test
    void migratedSchemaCanRestartOnlyWithTheA1SliceEnabled() {
        assertThatCode(() -> IsolationGuard.verify(url, user, password, true)).doesNotThrowAnyException();
        assertThatThrownBy(() -> IsolationGuard.verify(url, user, password, false))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("requires an empty schema");
    }

    @Test
    void mainRejectsAnUnexpectedTableAfterTheCurrentMigrations() throws Exception {
        // Verify the isolated test target before creating the negative-control table.
        IsolationGuard.verify(url, user, password, true);
        String unknownTable = "guard_probe_" + UUID.randomUUID().toString().replace("-", "");
        database.execute("CREATE TABLE " + unknownTable + " (id INT PRIMARY KEY)");
        try {
            Process core = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                    "-cp", System.getProperty("java.class.path"), StudyweaveA0Application.class.getName(),
                    "--spring.profiles.active=a1", "--server.port=0")
                    .redirectErrorStream(true)
                    .start();
            try {
                assertThat(core.waitFor(15, TimeUnit.SECONDS)).isTrue();
                assertThat(core.exitValue()).isNotZero();
                String output = new String(core.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
                assertThat(output).contains("contains tables this application never created", unknownTable);
            } finally {
                if (core.isAlive()) core.destroyForcibly();
            }
        } finally {
            database.execute("DROP TABLE " + unknownTable);
        }
    }
}
