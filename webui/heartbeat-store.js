import { createStore } from "/js/AlpineStore.js";
import * as api from "/js/api.js";
import { toastFrontendError, toastFrontendInfo, toastFrontendSuccess } from "/components/notifications/notification-store.js";

const TITLE = "Heartbeat";

function describeWakeResult(result) {
  if (!result || typeof result !== "object") {
    return "Heartbeat request sent.";
  }

  switch (result.status) {
    case "skipped":
      return result.reason ? `Skipped: ${result.reason}` : "Heartbeat skipped.";
    case "queued":
      return "Heartbeat queued.";
    case "error":
      return result.reason ? `Error: ${result.reason}` : "Heartbeat failed.";
    default:
      return "Heartbeat updated.";
  }
}

function getErrorMessage(error) {
  return String(error?.message || error);
}

function notifyWakeResult(result) {
  const message = describeWakeResult(result);
  if (result?.status === "queued") {
    void toastFrontendSuccess(message, TITLE);
    return;
  }

  void toastFrontendInfo(message, TITLE);
}

export const store = createStore("heartbeatDashboard", {
  loading: false,
  waking: false,
  state: {
    last_run_at: "",
    last_status: "",
    last_target: "",
    last_summary: "",
    next_due_at: "",
    history: [],
  },
  config: {
    enabled: false,
    every: "",
    target: "none",
    active_hours: { enabled: false },
    isolated_session: true,
  },
  contexts: [],
  _timer: null,

  get statusLabel() {
    return (this.state.last_status || "idle").replace(/_/g, " ");
  },

  get activeHoursLabel() {
    const active = this.config.active_hours || {};
    if (!active.enabled) return "Any time";
    const zone = active.timezone ? ` (${active.timezone})` : "";
    return `${active.start || "00:00"} - ${active.end || "24:00"}${zone}`;
  },

  async init() {
    await this.refresh();
    const dashboard = this;
    this._timer = setInterval(function () {
      void dashboard.refresh();
    }, 15000);
  },

  cleanup() {
    if (this._timer) clearInterval(this._timer);
    this._timer = null;
  },

  async refresh() {
    this.loading = true;
    try {
      const result = await api.callJsonApi("/plugins/heartbeat/status", {});
      this.state = result.state || this.state;
      this.config = result.config || this.config;
      this.contexts = result.contexts || [];
    } catch (error) {
      console.error("Heartbeat status failed", error);
      void toastFrontendError(getErrorMessage(error), TITLE);
    } finally {
      this.loading = false;
    }
  },

  async wake(force = false) {
    this.waking = true;
    try {
      const result = await api.callJsonApi("/plugins/heartbeat/wake", { force });
      notifyWakeResult(result);
      await this.refresh();
    } catch (error) {
      console.error("Heartbeat wake failed", error);
      void toastFrontendError(getErrorMessage(error), TITLE);
    } finally {
      this.waking = false;
    }
  },

  async openSettings() {
    try {
      await window.Alpine.store("pluginSettingsPrototype").openConfig("heartbeat");
    } catch (error) {
      console.error("Open heartbeat settings failed", error);
      void toastFrontendError(getErrorMessage(error), TITLE);
    }
  },
});
