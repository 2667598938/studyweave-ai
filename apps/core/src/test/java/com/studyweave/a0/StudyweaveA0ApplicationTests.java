package com.studyweave.a0;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * AUTH-A0 smoke test. Requires the isolated MySQL to be up and the
 * STUDYWEAVE_DB_* env vars to point at it (see tests/evidence/run-tests.sh).
 * Asserts: context loads, readiness is really UP against the real DB, and
 * business paths that must not exist return 404 (A0-10).
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "spring.flyway.enabled=false")
class StudyweaveA0ApplicationTests {

    @Autowired
    private TestRestTemplate rest;

    @Test
    void healthIsUpAgainstRealDb() {
        ResponseEntity<String> response = rest.getForEntity("/actuator/health/readiness", String.class);
        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(response.getBody()).contains("\"status\":\"UP\"");
    }

    @Test
    void businessPathsDoNotExist() {
        for (String path : new String[]{
                "/api/auth/login",
                "/api/auth/register",
                "/api/account",
                "/api/payment",
                "/api/ai",
                "/api/owner",
                "/login",
                "/actuator/env"}) {
            ResponseEntity<String> response = rest.getForEntity(path, String.class);
            assertThat(response.getStatusCode())
                    .as("path %s must not exist", path)
                    .isEqualTo(HttpStatus.NOT_FOUND);
        }
    }
}
