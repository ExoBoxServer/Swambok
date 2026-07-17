(() => {
  "use strict";

  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";
  const toast = document.getElementById("toast");

  function notify(message, error = false) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.toggle("error", error);
    toast.classList.add("visible");
    window.setTimeout(() => toast.classList.remove("visible"), 2800);
  }

  async function api(url, body = {}) {
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
      body: JSON.stringify(body),
      credentials: "same-origin"
    });
    const payload = await response.json().catch(() => ({ error: "Invalid server response" }));
    if (!response.ok) throw new Error(payload.error || `Request failed (${response.status})`);
    return payload;
  }

  const deck = document.querySelector("[data-deck]");
  if (deck) deck.classList.add("deck-ready");

  function activeCard() {
    return document.querySelector(".deck-card.is-active");
  }

  function advanceDeck(card, action) {
    const next = card.nextElementSibling;
    card.style.setProperty("--exit-x", action === "PASS" ? "-45px" : "45px");
    card.classList.add("is-leaving");
    window.setTimeout(() => {
      card.classList.remove("is-active");
      card.hidden = true;
      if (next?.classList.contains("deck-card")) {
        next.hidden = false;
        next.classList.add("is-active");
        next.querySelector("[data-decision]")?.focus();
      } else {
        window.location.href = "/opportunities";
      }
    }, 180);
  }

  async function decide(button) {
    const card = button.closest("[data-opportunity-id]");
    const opportunityId = button.dataset.opportunityId || card?.dataset.opportunityId;
    const action = button.dataset.decision;
    if (!opportunityId || !action) return;
    button.disabled = true;
    try {
      const result = await api("/api/decisions", { opportunity_id: opportunityId, action, context: { surface: deck ? "deck" : "detail" } });
      notify(`${action.replace("_", " ")} recorded`);
      if (result.pursuit_url) window.location.href = result.pursuit_url;
      else if (result.team_url) window.location.href = result.team_url;
      else if (card?.classList.contains("deck-card")) advanceDeck(card, action);
      else button.textContent = "Recorded";
    } catch (error) {
      notify(error.message, true);
      button.disabled = false;
    }
  }

  document.addEventListener("click", async (event) => {
    const decision = event.target.closest("[data-decision]");
    if (decision) { event.preventDefault(); await decide(decision); return; }

    const demoAccept = event.target.closest("[data-demo-accept]");
    if (demoAccept) {
      demoAccept.disabled = true;
      try { await api(`/api/connections/${demoAccept.dataset.demoAccept}/demo-accept`); notify("Recipient acceptance recorded in demo mode"); window.location.reload(); }
      catch (error) { notify(error.message, true); demoAccept.disabled = false; }
      return;
    }

    const respond = event.target.closest("[data-respond-connection]");
    if (respond) {
      respond.disabled = true;
      try { await api(`/api/connections/${respond.dataset.requestId}/respond`, { status: respond.dataset.respondConnection }); notify("Connection response recorded"); window.location.reload(); }
      catch (error) { notify(error.message, true); respond.disabled = false; }
      return;
    }

    const createTeam = event.target.closest("[data-create-team]");
    if (createTeam) {
      createTeam.disabled = true;
      try {
        const result = await api("/api/teams", { opportunity_id: createTeam.dataset.opportunityId, name: `${createTeam.dataset.profileName} pursuit team`, member_profile_ids: [createTeam.dataset.profileId] });
        notify(`Team formed. Combined fit: ${result.combined_fit}`);
        window.setTimeout(() => { window.location.href = result.pursuit_url; }, 450);
      } catch (error) { notify(error.message, true); createTeam.disabled = false; }
      return;
    }

    const status = event.target.closest("[data-pursuit-status]");
    if (status) {
      try {
        await api(`/api/pursuits/${status.dataset.pursuitId}/status`, { status: status.dataset.pursuitStatus });
        document.querySelectorAll("[data-pursuit-status]").forEach(button => button.setAttribute("aria-pressed", button === status ? "true" : "false"));
        const current = document.querySelector("[data-current-status]");
        if (current) current.textContent = status.dataset.pursuitStatus;
        notify(`Human decision set to ${status.dataset.pursuitStatus}`);
      } catch (error) { notify(error.message, true); }
      return;
    }

    const reset = event.target.closest("[data-reset-preferences]");
    if (reset) {
      try { await api("/api/preferences/reset"); notify("Preference signals reset"); window.location.reload(); }
      catch (error) { notify(error.message, true); }
      return;
    }

    const userActive = event.target.closest("[data-user-active]");
    if (userActive) {
      userActive.disabled = true;
      try {
        const status = userActive.dataset.nextStatus;
        await api(`/api/admin/users/${userActive.dataset.userActive}/active`, { status });
        notify(`User access ${status === "active" ? "restored" : "deactivated"}`);
        window.location.reload();
      } catch (error) {
        notify(error.message, true);
        userActive.disabled = false;
      }
    }
  });

  document.addEventListener("change", async (event) => {
    const task = event.target.closest("[data-task-id]");
    if (!task) return;
    task.disabled = true;
    try { await api(`/api/pursuits/${task.dataset.pursuitId}/tasks/${task.dataset.taskId}`); notify("Checklist updated"); }
    catch (error) { task.checked = !task.checked; notify(error.message, true); }
    finally { task.disabled = false; }
  });

  document.addEventListener("submit", async (event) => {
    const profile = event.target.closest("[data-profile-form]");
    if (profile) {
      event.preventDefault();
      const form = new FormData(profile);
      const submit = profile.querySelector("button[type=submit]");
      const values = (name) => String(form.get(name) || "").split(",").map(value => value.trim()).filter(Boolean);
      submit.disabled = true;
      try {
        await api("/api/my-profile", {
          display_name: form.get("display_name"),
          description: form.get("description"),
          location: form.get("location"),
          availability: form.get("availability"),
          clearance: form.get("clearance"),
          capabilities: values("capabilities"),
          technologies: values("technologies"),
          certifications: values("certifications"),
          naics: values("naics"),
          psc: values("psc"),
          service_area: values("service_area"),
          collaboration_preferences: values("collaboration_preferences"),
          remote_delivery: form.has("remote_delivery")
        });
        notify("Profile facts saved");
        window.setTimeout(() => window.location.reload(), 350);
      } catch (error) {
        notify(error.message, true);
        submit.disabled = false;
      }
      return;
    }

    const connection = event.target.closest("[data-connection-form]");
    if (connection) {
      event.preventDefault();
      const form = new FormData(connection);
      const submit = connection.querySelector("button[type=submit]");
      submit.disabled = true;
      try {
        const result = await api("/api/connections", {
          target_profile_id: form.get("target_profile_id"), opportunity_id: form.get("opportunity_id"),
          requested_role: form.get("requested_role"), message: form.get("message"),
          capabilities_sought: String(form.get("capabilities_sought") || "").split(",").map(value => value.trim()).filter(Boolean)
        });
        notify("Match request sent");
        window.setTimeout(() => { window.location.href = result.connections_url; }, 400);
      } catch (error) { notify(error.message, true); submit.disabled = false; }
      return;
    }

    const note = event.target.closest("[data-note-form]");
    if (note) {
      event.preventDefault();
      const body = new FormData(note).get("body");
      try { await api(`/api/pursuits/${note.dataset.pursuitId}/notes`, { body }); notify("Note added to the audit trail"); window.location.reload(); }
      catch (error) { notify(error.message, true); }
    }
  });

  document.addEventListener("keydown", (event) => {
    if (!deck || event.target.matches("input, textarea, select")) return;
    const map = { "1": "PASS", "2": "SAVE", "3": "REVIEW", "4": "PURSUE", "5": "TEAM_UP" };
    const action = map[event.key];
    if (!action) return;
    const button = activeCard()?.querySelector(`[data-decision="${action}"]`);
    if (button) { event.preventDefault(); button.click(); }
  });
})();
