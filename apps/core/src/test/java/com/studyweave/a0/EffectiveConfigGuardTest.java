package com.studyweave.a0;

import org.junit.jupiter.api.Test;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.DatabaseMetaData;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

/**
 * Audit C5-A1-05 negative cases: the guard must reject a foreign database and a
 * non-loopback listen address. Positive coverage is implicit — every Spring
 * context in this suite constructs the bean successfully against the isolated DB.
 */
class EffectiveConfigGuardTest {

    private static DataSource dataSourceReturning(String url) throws Exception {
        DataSource dataSource = mock(DataSource.class);
        Connection connection = mock(Connection.class);
        DatabaseMetaData meta = mock(DatabaseMetaData.class);
        when(dataSource.getConnection()).thenReturn(connection);
        when(connection.getMetaData()).thenReturn(meta);
        when(meta.getURL()).thenReturn(url);
        return dataSource;
    }

    @Test
    void rejectsForeignDatabaseUrl() throws Exception {
        DataSource foreign = dataSourceReturning("jdbc:mysql://10.0.0.9:3306/production");
        assertThatThrownBy(() -> new EffectiveConfigGuard(foreign, "127.0.0.1"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not an approved isolated target");
    }

    @Test
    void rejectsNonLoopbackListenAddress() throws Exception {
        DataSource isolated = dataSourceReturning(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0");
        assertThatThrownBy(() -> new EffectiveConfigGuard(isolated, "0.0.0.0"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not loopback");
    }

    @Test
    void rejectsUnsetListenAddress() throws Exception {
        DataSource isolated = dataSourceReturning(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0");
        assertThatThrownBy(() -> new EffectiveConfigGuard(isolated, ""))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("server.address is not set");
    }

    @Test
    void acceptsApprovedTarget() throws Exception {
        DataSource isolated = dataSourceReturning(
                "jdbc:mysql://127.0.0.1:13306/studyweave_a0");
        new EffectiveConfigGuard(isolated, "127.0.0.1");
    }
}
