package com.enterprise.platform.enricher;

import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.lettuce.core.RedisClient;
import io.lettuce.core.SetArgs;
import io.lettuce.core.api.StatefulRedisConnection;
import io.lettuce.core.api.async.RedisAsyncCommands;
import org.apache.flink.api.common.functions.OpenContext;
import org.apache.flink.streaming.api.functions.async.ResultFuture;
import org.apache.flink.streaming.api.functions.async.RichAsyncFunction;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;

/**
 * Flink Async I/O operator designed to be attached after keyBy(EventRecord::groupUuid)
 * with AsyncDataStream.unorderedWait(..., 1500, TimeUnit.MILLISECONDS, 256).
 *
 * Key resilience guarantees:
 * 1. Short-timeout Lettuce async Redis lookup with Fail-Open fallback.
 * 2. Randomized TTL jitter (+/-20%) to prevent cache avalanche.
 * 3. Null Cache sentinel ("__NULL__") with short TTL to block cache penetration.
 * 4. Per-subsidiary Resilience4j circuit breaker using non-blocking tryAcquirePermission().
 * 5. Overridden timeout() emits a DEGRADED event to Retry Topic instead of restarting the Flink Job.
 */
public class AsyncCacheAndOriginEnricher extends RichAsyncFunction<EventRecord, EventRecord> {

    private static final String NULL_SENTINEL = "__NULL__";
    private static final long BASE_TTL_SECONDS = 300L;
    private static final long NULL_TTL_SECONDS = 30L;
    private static final long REDIS_TIMEOUT_MS = 120L;

    private final String redisUri;
    private transient RedisClient redisClient;
    private transient StatefulRedisConnection<String, String> redisConn;
    private transient RedisAsyncCommands<String, String> redisAsync;
    private transient HttpClient httpClient;
    private transient SubsidiaryCircuitBreakerRegistry cbRegistry;

    public AsyncCacheAndOriginEnricher(String redisUri) {
        this.redisUri = redisUri;
    }

    @Override
    public void open(OpenContext openContext) {
        this.redisClient = RedisClient.create(redisUri);
        this.redisConn = redisClient.connect();
        this.redisAsync = redisConn.async();
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(400))
                .build();
        this.cbRegistry = new SubsidiaryCircuitBreakerRegistry();
    }

    @Override
    public void asyncInvoke(EventRecord event, ResultFuture<EventRecord> resultFuture) {
        // Fast path: Claim-Check already carries ~80% needed fields, no origin callback required.
        if (event.claimCheckUri() == null || event.claimCheckUri().isBlank()) {
            resultFuture.complete(Collections.singleton(event.withEnriched(event.attributes())));
            return;
        }

        String cacheKey = "enrich:" + event.subsidiary() + ":" + event.groupUuid();

        // Step 1: Non-blocking Redis lookup with short timeout & Fail-Open behavior
        redisAsync.get(cacheKey)
                .toCompletableFuture()
                .orTimeout(REDIS_TIMEOUT_MS, TimeUnit.MILLISECONDS)
                .handle((cached, redisErr) -> redisErr != null ? null : cached)
                .thenCompose(cached -> {
                    if (NULL_SENTINEL.equals(cached)) {
                        return CompletableFuture.completedFuture(event.withEnriched(event.attributes()));
                    }
                    if (cached != null) {
                        Map<String, String> merged = new HashMap<>(event.attributes());
                        merged.put("origin_profile_raw", cached);
                        return CompletableFuture.completedFuture(event.withEnriched(merged));
                    }
                    return fetchFromOriginWithCircuitBreaker(event, cacheKey);
                })
                .whenComplete((output, err) -> {
                    if (err != null || output == null) {
                        resultFuture.complete(Collections.singleton(
                                event.withDegraded("ASYNC_PIPELINE_ERROR")
                        ));
                    } else {
                        resultFuture.complete(Collections.singleton(output));
                    }
                });
    }

    private CompletableFuture<EventRecord> fetchFromOriginWithCircuitBreaker(
            EventRecord event, String cacheKey) {
        CircuitBreaker cb = cbRegistry.getOrCreate(event.subsidiary());

        // Non-blocking permission check so open breakers never block Flink async I/O threads
        if (!cb.tryAcquirePermission()) {
            return CompletableFuture.completedFuture(
                    event.withDegraded("CIRCUIT_OPEN:cb-" + event.subsidiary().toLowerCase())
            );
        }

        long startNs = System.nanoTime();
        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create(event.claimCheckUri()))
                .timeout(Duration.ofMillis(800))
                .header("X-Idempotency-Key", event.idempotencyKey())
                .GET()
                .build();

        return httpClient.sendAsync(req, HttpResponse.BodyHandlers.ofString())
                .handle((resp, err) -> {
                    long elapsedNs = System.nanoTime() - startNs;
                    if (err != null) {
                        cb.onError(elapsedNs, TimeUnit.NANOSECONDS, err);
                        return event.withDegraded("ORIGIN_TRANSPORT_ERROR");
                    }
                    if (resp.statusCode() == 404) {
                        cb.onSuccess(elapsedNs, TimeUnit.NANOSECONDS);
                        // Cache negative result briefly to defeat cache penetration
                        redisAsync.set(cacheKey, NULL_SENTINEL, SetArgs.Builder.ex(NULL_TTL_SECONDS));
                        return event.withEnriched(event.attributes());
                    }
                    if (resp.statusCode() >= 500 || resp.statusCode() == 429) {
                        cb.onError(elapsedNs, TimeUnit.NANOSECONDS,
                                new RuntimeException("Origin unavailable: HTTP " + resp.statusCode()));
                        return event.withDegraded("ORIGIN_HTTP_" + resp.statusCode());
                    }
                    if (resp.statusCode() < 200 || resp.statusCode() >= 300) {
                        // Other 4xx: origin is healthy but the request is bad. Never cache the error body.
                        cb.onSuccess(elapsedNs, TimeUnit.NANOSECONDS);
                        return event.withDegraded("ORIGIN_HTTP_" + resp.statusCode());
                    }

                    cb.onSuccess(elapsedNs, TimeUnit.NANOSECONDS);
                    long jitteredTtl = computeJitteredTtl(BASE_TTL_SECONDS);
                    redisAsync.set(cacheKey, resp.body(), SetArgs.Builder.ex(jitteredTtl));

                    Map<String, String> merged = new HashMap<>(event.attributes());
                    merged.put("origin_profile_raw", resp.body());
                    return event.withEnriched(merged);
                });
    }

    private static long computeJitteredTtl(long baseSeconds) {
        long delta = Math.max(1L, baseSeconds / 5); // +/- 20% jitter against cache avalanche
        return baseSeconds + ThreadLocalRandom.current().nextLong(-delta, delta + 1);
    }

    /**
     * CRITICAL: Override timeout() so a stalled downstream emits DEGRADED -> Retry Topic
     * instead of throwing TimeoutException and triggering a full Flink Job restart loop.
     */
    @Override
    public void timeout(EventRecord input, ResultFuture<EventRecord> resultFuture) {
        resultFuture.complete(Collections.singleton(
                input.withDegraded("FLINK_ASYNC_TIMEOUT")
        ));
    }

    @Override
    public void close() {
        if (redisConn != null) {
            redisConn.close();
        }
        if (redisClient != null) {
            redisClient.shutdown();
        }
    }
}
