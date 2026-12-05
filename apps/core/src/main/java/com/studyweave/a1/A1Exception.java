package com.studyweave.a1;

/** Business failure carrying the contract's error code and the HTTP status to answer. */
public class A1Exception extends RuntimeException {

    private final String code;
    private final int httpStatus;
    private final String requestId;

    public A1Exception(String code, String message, int httpStatus) {
        this(code, message, httpStatus, null);
    }

    A1Exception(String code, String message, int httpStatus, String requestId) {
        super(message);
        this.code = code;
        this.httpStatus = httpStatus;
        this.requestId = requestId;
    }

    public String code() {
        return code;
    }

    public int httpStatus() {
        return httpStatus;
    }

    public String requestId() {
        return requestId;
    }
}
