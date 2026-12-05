package com.studyweave.a0;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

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

    @Test
    void migratedSchemaCanRestartOnlyWithTheA1SliceEnabled() {
        assertThatCode(() -> IsolationGuard.verify(url, user, password, true)).doesNotThrowAnyException();
        assertThatThrownBy(() -> IsolationGuard.verify(url, user, password, false))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("requires an empty schema");
    }
}
