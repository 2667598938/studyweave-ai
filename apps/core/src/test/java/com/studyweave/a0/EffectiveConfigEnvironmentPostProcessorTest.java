package com.studyweave.a0;

import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * C5-R3-05: configuration must be validated before the DataSource connects.
 * These tests drive the post-processor directly with a mock environment, so a
 * command-line override is rejected without any database I/O.
 */
class EffectiveConfigEnvironmentPostProcessorTest {

    private final EffectiveConfigEnvironmentPostProcessor processor =
            new EffectiveConfigEnvironmentPostProcessor();

    private MockEnvironment approvedEnvironment() {
        return new MockEnvironment()
                .withProperty("spring.datasource.url",
                        "jdbc:mysql://127.0.0.1:13306/studyweave_a0?useSSL=false"
                                + "&allowPublicKeyRetrieval=true&serverTimezone=UTC")
                .withProperty("server.address", "127.0.0.1");
    }

    @Test
    void approvedConfigurationPassesWithoutConnecting() {
        assertThatCode(() -> processor.postProcessEnvironment(
                approvedEnvironment(), null))
                .doesNotThrowAnyException();
    }

    @Test
    void commandLineOverrideToForeignDatabaseIsRejected() {
        MockEnvironment env = approvedEnvironment().withProperty(
                "spring.datasource.url", "jdbc:mysql://10.0.0.9:3306/production");
        assertThatThrownBy(() -> processor.postProcessEnvironment(env, null))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not an approved isolated target");
    }

    @Test
    void nonLoopbackListenAddressIsRejected() {
        MockEnvironment env = approvedEnvironment().withProperty("server.address", "0.0.0.0");
        assertThatThrownBy(() -> processor.postProcessEnvironment(env, null))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not loopback");
    }

    @Test
    void missingListenAddressIsRejected() {
        MockEnvironment env = approvedEnvironment().withProperty("server.address", "");
        assertThatThrownBy(() -> processor.postProcessEnvironment(env, null))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("server.address is not set");
    }

    @Test
    void missingDatasourceUrlIsRejected() {
        MockEnvironment env = new MockEnvironment().withProperty("server.address", "127.0.0.1");
        assertThatThrownBy(() -> processor.postProcessEnvironment(env, null))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("spring.datasource.url is not set");
    }
}
