package com.studyweave.a1;

import jakarta.servlet.http.Cookie;
import org.springframework.boot.test.autoconfigure.web.servlet.MockMvcBuilderCustomizer;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

/** Supplies a verified same-browser cookie where tests exercise a multi-request flow. */
@TestConfiguration(proxyBeanMethods = false)
public class AuthBrowserTestConfiguration {
    @Bean
    Browser browser(AuthFlowService flows) {
        return new Browser(flows);
    }

    @Bean
    MockMvcBuilderCustomizer authBrowserCookies(Browser browser) {
        return builder -> builder.defaultRequest(get("/").with(request -> {
            List<Cookie> cookies = new ArrayList<>();
            if (request.getCookies() != null) cookies.addAll(Arrays.asList(request.getCookies()));
            if (cookies.stream().noneMatch(cookie -> AuthFlowService.COOKIE_NAME.equals(cookie.getName()))) {
                cookies.add(new Cookie(AuthFlowService.COOKIE_NAME, browser.flow().secret()));
                request.setCookies(cookies.toArray(Cookie[]::new));
            }
            return request;
        }));
    }

    public static final class Browser {
        private final AuthFlowService flows;
        private AuthFlowService.Flow flow;

        Browser(AuthFlowService flows) {
            this.flows = flows;
        }

        public synchronized AuthFlowService.Flow flow() {
            if (flow == null) flow = flows.issue();
            return flow;
        }
    }
}
