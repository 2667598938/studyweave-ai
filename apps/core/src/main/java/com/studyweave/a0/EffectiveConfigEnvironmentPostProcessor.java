package com.studyweave.a0;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.env.EnvironmentPostProcessor;
import org.springframework.core.env.ConfigurableEnvironment;

import java.util.Locale;

/**
 * Validates the effective configuration before Spring creates the DataSource
 * or runs Flyway (audit C5-R3-05).
 *
 * {@code IsolationGuard} in main() only sees environment variables, so a
 * command-line override such as {@code --spring.datasource.url=jdbc:mysql://
 * 10.0.0.9/prod} could previously bypass it. This post-processor sees every
 * property source — command line, system properties, config files — and refuses
 * a non-isolated target or a non-loopback listen address. It performs no
 * connection and no I/O.
 */
public final class EffectiveConfigEnvironmentPostProcessor implements EnvironmentPostProcessor {

    @Override
    public void postProcessEnvironment(ConfigurableEnvironment environment,
                                       SpringApplication application) {
        String url = environment.getProperty("spring.datasource.url");
        if (url == null || url.isBlank()) {
            throw new IllegalStateException(
                    "effective config guard: spring.datasource.url is not set; refusing to start");
        }
        JdbcTarget.parse(url).requireApproved();

        String address = environment.getProperty("server.address");
        if (address == null || address.isBlank()) {
            throw new IllegalStateException(
                    "effective config guard: server.address is not set;"
                            + " the service must bind to loopback explicitly, refusing to start");
        }
        String normalized = address.trim().toLowerCase(Locale.ROOT);
        if (!normalized.equals("127.0.0.1") && !normalized.equals("localhost")) {
            throw new IllegalStateException(
                    "effective config guard: server.address is not loopback; refusing to start");
        }
    }
}
