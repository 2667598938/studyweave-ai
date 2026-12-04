package com.studyweave.a0;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * C5-R3-05: the isolation target must be parsed exactly, not matched by a
 * substring. These cases would all have passed the old contains() check or
 * slipped through a loose regex.
 */
class JdbcTargetTest {

    private static final String OK =
            "jdbc:mysql://127.0.0.1:13306/studyweave_a0"
                    + "?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC";

    @Test
    void acceptsApprovedTargetWithAllowedParameters() {
        assertThatCode(() -> JdbcTarget.parse(OK).requireApproved())
                .doesNotThrowAnyException();
    }

    @Test
    void rejectsForeignHost() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://10.0.0.9:13306/studyweave_a0").requireApproved())
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not an approved isolated target");
    }

    @Test
    void rejectsWrongPort() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:3306/studyweave_a0").requireApproved())
                .isInstanceOf(IllegalStateException.class);
    }

    @Test
    void rejectsForeignSchema() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:13306/production").requireApproved())
                .isInstanceOf(IllegalStateException.class);
    }

    @Test
    void rejectsUserinfoInTheUrl() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://root:secret@127.0.0.1:13306/studyweave_a0"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("exact jdbc:mysql");
    }

    @Test
    void rejectsProxyAndInterceptorParameters() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0?socketFactory=Evil"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not approved");
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0?queryInterceptors=Evil"))
                .isInstanceOf(IllegalStateException.class);
    }

    @Test
    void rejectsUnknownParameter() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0?autoReconnect=true"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not approved");
    }

    @Test
    void rejectsMissingPort() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1/studyweave_a0"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("explicit host and port");
    }

    @Test
    void errorDoesNotEchoCredentialBearingValue() {
        assertThatThrownBy(() -> JdbcTarget.parse(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0?password=hunter2"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageNotContaining("hunter2");
    }
}
