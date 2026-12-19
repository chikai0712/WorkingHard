/**
 * Web Multi-CDN Concurrent Racer using Promise.any + AbortController.
 *
 * Races candidate CDN origins for critical assets/API probes, aborts losing requests
 * immediately to save bandwidth, enforces a cooldown window against oscillation,
 * and reports Real User Monitoring (RUM) telemetry.
 */

export class WebMultiCdnRacer {
  constructor({ providers, timeoutMs = 2500, cooldownMs = 60000, onRumReport = null }) {
    this.providers = providers; // e.g. [{ id: 'cdn-a', baseUrl: 'https://a.cdn.example.com' }, ...]
    this.timeoutMs = timeoutMs;
    this.cooldownMs = cooldownMs;
    this.onRumReport = onRumReport;
    this.activeProvider = null;
    this.lastSwitchAt = 0;
  }

  async raceAndFetch(assetPath) {
    const now = Date.now();

    // Respect cooldown to prevent rapid flapping when current provider is healthy
    if (this.activeProvider && now - this.lastSwitchAt < this.cooldownMs) {
      try {
        return await this._fetchSingle(this.activeProvider, assetPath, this.timeoutMs);
      } catch (_err) {
        // Fall through to full concurrent race if active provider fails
      }
    }

    const controllers = this.providers.map(() => new AbortController());
    const startTs = performance.now();

    const tasks = this.providers.map((provider, idx) =>
      this._fetchWithController(provider, assetPath, controllers[idx]).then((response) => {
        // Cancel all slower CDN probes immediately upon first healthy response
        controllers.forEach((ctrl, j) => {
          if (j !== idx) ctrl.abort();
        });
        return { provider, response, latencyMs: Math.round(performance.now() - startTs) };
      })
    );

    const winner = await Promise.any(tasks);
    this.activeProvider = winner.provider;
    this.lastSwitchAt = Date.now();

    if (typeof this.onRumReport === "function") {
      this.onRumReport({
        winnerCdn: winner.provider.id,
        assetPath,
        latencyMs: winner.latencyMs,
        timestamp: this.lastSwitchAt,
      });
    }
    return winner.response;
  }

  async _fetchSingle(provider, assetPath, timeoutMs) {
    const controller = new AbortController();
    return this._fetchWithController(provider, assetPath, controller, timeoutMs);
  }

  async _fetchWithController(provider, assetPath, controller, timeoutMs = this.timeoutMs) {
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const url = `${provider.baseUrl.replace(/\/$/, "")}/${assetPath.replace(/^\//, "")}`;
      const resp = await fetch(url, { signal: controller.signal, credentials: "omit" });
      if (!resp.ok) {
        throw new Error(`CDN ${provider.id} returned HTTP ${resp.status}`);
      }
      return resp;
    } finally {
      clearTimeout(timer);
    }
  }
}
