package com.studyweave.a1;

/** Business failure carrying the contract's error code and the HTTP status to answer. */
public class A1Exception extends RuntimeException {

    private final String code;
    private final int httpStatus;

    public A1Exception(String code, String message, int httpStatus) {
        super(message);
        this.code = code;
        this.httpStatus = httpStatus;
    }

    public String code() {
        return code;
    }

    public int httpStatus() {
        return httpStatus;
    }
}
