package com.enterprise.platform.enricher;

import java.io.Serializable;
import java.util.Map;

/**
 * Immutable event envelope carried across Flink keyBy(groupUuid) and AsyncDataStream.unorderedWait.
 */
public record EventRecord(
        String eventId,
        String idempotencyKey,
        String groupUuid,
        String subsidiary,          // game | wallet | cinema
        String claimCheckUri,       // null when ~80% pre-populated fields suffice
        long eventTsMs,
        String enrichmentStatus,    // RAW | ENRICHED | DEGRADED
        String degradedReason,
        Map<String, String> attributes
) implements Serializable {

    public EventRecord withEnriched(Map<String, String> mergedAttributes) {
        return new EventRecord(
                eventId, idempotencyKey, groupUuid, subsidiary,
                claimCheckUri, eventTsMs, "ENRICHED", null, mergedAttributes
        );
    }

    public EventRecord withDegraded(String reason) {
        return new EventRecord(
                eventId, idempotencyKey, groupUuid, subsidiary,
                claimCheckUri, eventTsMs, "DEGRADED", reason, attributes
        );
    }
}
