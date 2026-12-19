package com.enterprise.platform.enricher;

import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.github.resilience4j.circuitbreaker.CircuitBreakerConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreakerRegistry;

import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Provides isolated Resilience4j CircuitBreaker instances per subsidiary
 * (cb-game, cb-wallet, cb-cinema) so a single degraded subsidiary never
 * starves Flink async threads or trips unrelated business units.
 */
public class SubsidiaryCircuitBreakerRegistry {

    private final CircuitBreakerRegistry registry;
    private final Map<String, CircuitBreaker> breakers = new ConcurrentHashMap<>();

    public SubsidiaryCircuitBreakerRegistry() {
        CircuitBreakerConfig defaultConfig = CircuitBreakerConfig.custom()
                .slidingWindowType(CircuitBreakerConfig.SlidingWindowType.COUNT_BASED)
                .slidingWindowSize(50)
                .minimumNumberOfCalls(10)
                .failureRateThreshold(40.0f)
                .slowCallDurationThreshold(Duration.ofMillis(800))
                .slowCallRateThreshold(50.0f)
                .waitDurationInOpenState(Duration.ofSeconds(30))
                .permittedNumberOfCallsInHalfOpenState(5)
                .automaticTransitionFromOpenToHalfOpenEnabled(true)
                .build();

        this.registry = CircuitBreakerRegistry.of(defaultConfig);
        // Pre-register isolated subsidiary breakers
        getOrCreate("game");
        getOrCreate("wallet");
        getOrCreate("cinema");
    }

    public CircuitBreaker getOrCreate(String subsidiary) {
        String normalized = subsidiary == null ? "unknown" : subsidiary.toLowerCase();
        String breakerName = "cb-" + normalized;
        return breakers.computeIfAbsent(breakerName, registry::circuitBreaker);
    }
}
