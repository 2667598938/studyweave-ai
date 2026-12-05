package com.studyweave.a1.web;

import com.studyweave.a1.A1Dtos;
import com.studyweave.a1.A1Exception;
import com.studyweave.a1.Ulid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.NoHandlerFoundException;
import org.springframework.web.servlet.resource.NoResourceFoundException;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

/** Maps failures to the contract's Error shape without leaking internals. */
@RestControllerAdvice
@ConditionalOnProperty(prefix = "studyweave.a1", name = "enabled", havingValue = "true")
public class A1ErrorHandler {

    private static final Logger log = LoggerFactory.getLogger(A1ErrorHandler.class);

    @ExceptionHandler(A1Exception.class)
    public ResponseEntity<A1Dtos.ErrorResponse> onA1(A1Exception ex) {
        String requestId = ex.requestId() == null ? Ulid.next() : ex.requestId();
        return ResponseEntity.status(ex.httpStatus())
                .body(new A1Dtos.ErrorResponse(ex.code(), ex.getMessage(), requestId));
    }

    /**
     * Unknown paths must stay 404. Without this handler a global Exception
     * catch-all would swallow the framework's own 404 and answer 500, which
     * breaks A1R9-08 (unknown route must not look like a server fault).
     */
    @ExceptionHandler({NoResourceFoundException.class, NoHandlerFoundException.class})
    public ResponseEntity<A1Dtos.ErrorResponse> onNotFound(Exception ex) {
        return ResponseEntity.status(404)
                .body(new A1Dtos.ErrorResponse("NOT_FOUND", "no such endpoint", Ulid.next()));
    }

    /**
     * Unexpected failures carry a request id for support, but never a stack trace,
     * SQL fragment, or secret. They are logged server-side so the cause is not lost.
     */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<A1Dtos.ErrorResponse> onUnexpected(Exception ex) {
        String requestId = Ulid.next();
        log.error("unhandled error request_id={}", requestId, ex);
        return ResponseEntity.status(500)
                .body(new A1Dtos.ErrorResponse("INTERNAL_ERROR",
                        "unexpected failure", requestId));
    }
}
