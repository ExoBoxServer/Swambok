(() => {
  const primaryNavigation = document.querySelector(".primary-navigation");
  const activeNavigationItem = primaryNavigation?.querySelector('[aria-current="page"]');
  if (primaryNavigation && activeNavigationItem) {
    const left = activeNavigationItem.offsetLeft;
    const right = left + activeNavigationItem.offsetWidth;
    if (left < primaryNavigation.scrollLeft || right > primaryNavigation.scrollLeft + primaryNavigation.clientWidth) {
      primaryNavigation.scrollLeft = Math.max(0, left - (primaryNavigation.clientWidth - activeNavigationItem.offsetWidth) / 2);
    }
  }

  const fieldEntry = document.querySelector("[data-field-entry]");
  const entryCredentials = document.querySelector("[data-entry-credentials]");
  if (fieldEntry && entryCredentials) {
    const updateEntrySignal = () => {
      const complete = [...entryCredentials.querySelectorAll("input")].filter((input) => input.value.trim()).length;
      const state = complete === 2 ? "active" : complete === 1 ? "forming" : "dormant";
      fieldEntry.dataset.signalState = state;
      const label = fieldEntry.querySelector("[data-entry-state]");
      if (label) label.textContent = state === "active" ? "Ready to authenticate" : state === "forming" ? "Signal forming" : "Dormant";
    };
    entryCredentials.addEventListener("input", updateEntrySignal);
    updateEntrySignal();
  }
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
  const field = document.querySelector("[data-opportunity-field]");
  const fieldNodes = field ? Array.from(field.querySelectorAll("[data-field-node]")) : [];
  if (field) field.classList.add("is-enhanced");

  function focusFieldNode(opportunityId, focusNode = false) {
    if (!field || !opportunityId) return;
    field.dataset.activeId = opportunityId;
    fieldNodes.forEach((node) => {
      const active = node.dataset.opportunityId === opportunityId;
      node.classList.toggle("is-active", active);
      node.setAttribute("aria-expanded", active ? "true" : "false");
      if (active && focusNode) node.focus();
    });
    field.querySelectorAll("[data-field-edge]").forEach((edge) => edge.classList.toggle("is-active", edge.dataset.fieldEdge === opportunityId));
    field.querySelectorAll("[data-field-panel]").forEach((panel) => { panel.hidden = panel.dataset.opportunityId !== opportunityId; });
    const focusRegion = field.querySelector(".field-focus");
    if (focusRegion) focusRegion.scrollTop = 0;
  }

  function revealBridge(opportunityId) {
    focusFieldNode(opportunityId);
    const panel = field?.querySelector(`[data-field-panel][data-opportunity-id="${opportunityId}"]`);
    const bridge = panel?.querySelector("[data-capability-bridge]");
    if (!bridge) return;
    bridge.hidden = false;
    bridge.classList.add("is-revealed");
    bridge.scrollIntoView({ block: "nearest", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    bridge.querySelector("[data-preview-collaborator]")?.focus();
  }

  function updateFieldDecision(opportunityId, action) {
    const node = field?.querySelector(`[data-field-node][data-opportunity-id="${opportunityId}"]`);
    if (!node) return;
    ["state-receded", "state-anchored", "state-pinned", "state-mission", "state-bridging"].forEach(name => node.classList.remove(name));
    const state = { PASS: "state-receded", SAVE: "state-anchored", REVIEW: "state-pinned", PURSUE: "state-mission", TEAM_UP: "state-bridging" }[action];
    if (state) node.classList.add(state);
  }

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
    const fieldDecision = button.hasAttribute("data-field-decision");
    if (!opportunityId || !action) return;
    button.disabled = true;
    try {
      const result = await api("/api/decisions", { opportunity_id: opportunityId, action, context: { surface: fieldDecision ? "field" : deck ? "deck" : "detail" } });
      notify(`${action.replace("_", " ")} recorded`);
      if (fieldDecision) updateFieldDecision(opportunityId, action);
      if (fieldDecision && action === "TEAM_UP") revealBridge(opportunityId);
      else if (result.pursuit_url) window.location.href = result.pursuit_url;
      else if (result.team_url) window.location.href = result.team_url;
      else if (card?.classList.contains("deck-card")) advanceDeck(card, action);
      else if (!fieldDecision) button.textContent = "Recorded";
      else {
        button.closest("[role=group]")?.querySelectorAll("[data-field-decision]").forEach(control => control.setAttribute("aria-pressed", control === button ? "true" : "false"));
      }
    } catch (error) {
      notify(error.message, true);
      button.disabled = false;
    }
  }

  document.addEventListener("click", async (event) => {
    const laneSelect = event.target.closest("[data-lane-select]");
    if (laneSelect) {
      laneSelect.disabled = true;
      try {
        const result = await api("/api/lanes/select", { lane: laneSelect.dataset.laneSelect });
        document.querySelectorAll("[data-lane-select]").forEach(button => button.setAttribute("aria-pressed", button === laneSelect ? "true" : "false"));
        notify(`${laneSelect.textContent.trim() || "Opportunity lane"} selected`);
        window.setTimeout(() => { window.location.href = result.next; }, 180);
      } catch (error) { notify(error.message, true); laneSelect.disabled = false; }
      return;
    }

    const laneActivate = event.target.closest("[data-lane-activate]");
    if (laneActivate) {
      laneActivate.disabled = true;
      try {
        await api("/api/lanes/activation", { lane: laneActivate.dataset.laneActivate, active: true });
        notify("Opportunity lane activated");
        window.location.reload();
      } catch (error) { notify(error.message, true); laneActivate.disabled = false; }
      return;
    }

    const decision = event.target.closest("[data-decision]");
    if (decision) { event.preventDefault(); await decide(decision); return; }

    const fieldNode = event.target.closest("[data-field-node]");
    if (fieldNode) {
      focusFieldNode(fieldNode.dataset.opportunityId);
      return;
    }

    const collaborator = event.target.closest("[data-preview-collaborator]");
    if (collaborator) {
      const candidate = collaborator.closest("[data-bridge-candidate]");
      const preview = candidate?.querySelector("[data-team-preview]");
      if (!preview) return;
      const expanded = collaborator.getAttribute("aria-expanded") === "true";
      collaborator.setAttribute("aria-expanded", expanded ? "false" : "true");
      preview.hidden = expanded;
      candidate.classList.toggle("is-previewing", !expanded);
      return;
    }

    const requestMatch = event.target.closest("[data-field-request-match]");
    if (requestMatch) {
      requestMatch.disabled = true;
      try {
        const capabilities = String(requestMatch.dataset.capabilities || "").split("|").filter(Boolean);
        const result = await api("/api/connections", {
          target_profile_id: requestMatch.dataset.profileId,
          opportunity_id: requestMatch.dataset.opportunityId,
          requested_role: "Capability bridge partner",
          message: `Request to bridge ${capabilities.join(", ")} for this opportunity-specific pursuit.`,
          capabilities_sought: capabilities
        });
        requestMatch.textContent = "Match requested";
        const preview = requestMatch.closest("[data-team-preview]");
        const accept = preview?.querySelector("[data-field-demo-accept]");
        if (accept) { accept.dataset.requestId = result.request_id; accept.hidden = false; }
        notify("Opportunity-specific match requested");
      } catch (error) { notify(error.message, true); requestMatch.disabled = false; }
      return;
    }

    const fieldAccept = event.target.closest("[data-field-demo-accept]");
    if (fieldAccept) {
      fieldAccept.disabled = true;
      try {
        await api(`/api/connections/${fieldAccept.dataset.requestId}/demo-accept`);
        fieldAccept.textContent = "Connection accepted";
        fieldAccept.closest("[data-team-preview]")?.querySelector("[data-create-team]")?.removeAttribute("hidden");
        fieldAccept.closest("[data-bridge-candidate]")?.classList.add("is-connected");
        notify("Bridge connection accepted in deterministic demo mode");
      } catch (error) { notify(error.message, true); fieldAccept.disabled = false; }
      return;
    }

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

    const withdraw = event.target.closest("[data-withdraw-connection]");
    if (withdraw) {
      withdraw.disabled = true;
      try { await api(`/api/connections/${withdraw.dataset.withdrawConnection}/withdraw`); notify("Connection request withdrawn"); window.location.reload(); }
      catch (error) { notify(error.message, true); withdraw.disabled = false; }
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

    const proposedTeam = event.target.closest("[data-request-proposed-team]");
    if (proposedTeam) {
      proposedTeam.disabled = true;
      try {
        const members = String(proposedTeam.dataset.memberIds || "").split("|").filter(Boolean);
        const roles = Object.fromEntries(String(proposedTeam.dataset.memberRoles || "").split("|").filter(Boolean).map(item => { const split = item.indexOf(":"); return [item.slice(0, split), item.slice(split + 1)]; }));
        const capabilities = String(proposedTeam.dataset.capabilities || "").split("|").filter(Boolean);
        for (const member of members) {
          await api("/api/connections", {
            target_profile_id: member, opportunity_id: proposedTeam.dataset.opportunityId,
            requested_role: roles[member] || "Specialist partner", capabilities_sought: capabilities,
            message: `We would like to discuss the proposed role on ${proposedTeam.dataset.opportunityTitle}. No teaming commitment is created by this request.`
          });
        }
        notify("Opportunity-specific connection request sent");
        window.setTimeout(() => { window.location.href = "/connections"; }, 400);
      } catch (error) { notify(error.message, true); proposedTeam.disabled = false; }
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

    const workflow = event.target.closest("[data-pursuit-workflow]");
    if (workflow) {
      workflow.disabled = true;
      try {
        await api(`/api/pursuits/${workflow.dataset.pursuitId}/workflow`, { status: workflow.dataset.pursuitWorkflow });
        notify(`Workflow advanced to ${workflow.dataset.pursuitWorkflow.replaceAll("_", " ")}`);
        window.location.reload();
      } catch (error) { notify(error.message, true); workflow.disabled = false; }
      return;
    }

    const reset = event.target.closest("[data-reset-preferences]");
    if (reset) {
      try { await api("/api/preferences/reset"); notify("Preference signals reset"); window.location.reload(); }
      catch (error) { notify(error.message, true); }
      return;
    }

    const candidate = event.target.closest("[data-confirm-candidate]");
    if (candidate) {
      candidate.disabled = true;
      try { await api(`/api/my-profile/candidates/${candidate.dataset.confirmCandidate}/confirm`); notify("Profile fact confirmed"); window.location.reload(); }
      catch (error) { notify(error.message, true); candidate.disabled = false; }
      return;
    }

    const checkpoint = event.target.closest("[data-checkpoint-id]");
    if (checkpoint) {
      checkpoint.disabled = true;
      try { await api(`/api/pursuits/${checkpoint.dataset.pursuitId}/checkpoints/${checkpoint.dataset.checkpointId}`, { status: checkpoint.dataset.nextStatus }); notify("Human checkpoint updated"); window.location.reload(); }
      catch (error) { notify(error.message, true); checkpoint.disabled = false; }
      return;
    }

    const captureBrief = event.target.closest("[data-capture-brief]");
    if (captureBrief) {
      captureBrief.disabled = true;
      try { const result = await api(`/api/pursuits/${captureBrief.dataset.pursuitId}/capture-brief`); notify("Capture brief generated for human review"); window.location.href = result.download_url; }
      catch (error) { notify(error.message, true); captureBrief.disabled = false; }
      return;
    }

    const notification = event.target.closest("[data-notification-read]");
    if (notification) {
      notification.disabled = true;
      try { await api(`/api/notifications/${notification.dataset.notificationRead}/read`); notification.closest("article")?.classList.remove("is-unread"); notification.remove(); }
      catch (error) { notify(error.message, true); notification.disabled = false; }
      return;
    }

    const presentationReset = event.target.closest("[data-presentation-reset]");
    if (presentationReset) {
      presentationReset.disabled = true;
      try { const result = await api("/api/presentation/reset"); window.location.href = result.next; }
      catch (error) { notify(error.message, true); presentationReset.disabled = false; }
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

  document.querySelector("[data-organization-select]")?.addEventListener("change", async (event) => {
    const select = event.currentTarget;
    select.disabled = true;
    try {
      const result = await api("/api/organizations/select", { organization_id: select.value });
      window.location.href = result.next;
    } catch (error) {
      notify(error.message, true);
      select.disabled = false;
    }
  });

  document.addEventListener("change", async (event) => {
    const visibility = event.target.closest("[data-profile-visibility]");
    if (visibility) {
      visibility.disabled = true;
      try {
        await api("/api/profile/visibility", { field_name: visibility.dataset.profileVisibility, visibility: visibility.value });
        notify("Visibility updated");
      } catch (error) { notify(error.message, true); }
      finally { visibility.disabled = false; }
      return;
    }
    const requirement = event.target.closest("[data-requirement-status], [data-requirement-confirm]");
    if (requirement) {
      const row = requirement.closest(".matrix-row");
      const select = row?.querySelector("[data-requirement-status]");
      const confirmed = row?.querySelector("[data-requirement-confirm]");
      if (!select) return;
      select.disabled = true;
      if (confirmed) confirmed.disabled = true;
      try {
        await api(`/api/pursuits/${select.dataset.pursuitId}/requirements/${select.dataset.matrixId}`, { status: select.value, reviewer_confirmed: Boolean(confirmed?.checked) });
        notify("Requirement review recorded");
      } catch (error) { notify(error.message, true); }
      finally { select.disabled = false; if (confirmed) confirmed.disabled = false; }
      return;
    }
    const task = event.target.closest("[data-task-id]");
    if (!task) return;
    task.disabled = true;
    try { await api(`/api/pursuits/${task.dataset.pursuitId}/tasks/${task.dataset.taskId}`); notify("Checklist updated"); }
    catch (error) { task.checked = !task.checked; notify(error.message, true); }
    finally { task.disabled = false; }
  });

  document.addEventListener("submit", async (event) => {
    const matchFeedback = event.target.closest("[data-match-feedback]");
    if (matchFeedback) {
      event.preventDefault();
      const form = new FormData(matchFeedback);
      const submit = matchFeedback.querySelector("button[type=submit]");
      submit.disabled = true;
      try {
        await api(`/api/matches/${matchFeedback.dataset.matchFeedback}/feedback`, {
          feedback_type: form.get("feedback_type"), reason: form.get("reason"), proposed_fact: {}
        });
        notify("Match correction recorded for human review");
        matchFeedback.reset();
      } catch (error) { notify(error.message, true); }
      finally { submit.disabled = false; }
      return;
    }

    const laneExtension = event.target.closest("[data-lane-extension]");
    if (laneExtension) {
      event.preventDefault();
      const form = new FormData(laneExtension);
      const publicDetails = {};
      const privateDetails = {};
      for (const [name, raw] of form.entries()) {
        let value = String(raw).trim();
        if (value.includes(",")) value = value.split(",").map(item => item.trim()).filter(Boolean);
        if (name.startsWith("private__")) privateDetails[name.slice(9)] = value;
        else publicDetails[name] = value;
      }
      const submit = laneExtension.querySelector("button[type=submit]");
      submit.disabled = true;
      try {
        await api("/api/profile/lane-extension", { lane: laneExtension.dataset.laneExtension, public_details: publicDetails, private_details: privateDetails });
        notify("Lane readiness profile saved");
        window.location.reload();
      } catch (error) { notify(error.message, true); submit.disabled = false; }
      return;
    }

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
          remote_delivery: form.has("remote_delivery"),
          legal_name: form.get("legal_name"), website: form.get("website"), employee_range: form.get("employee_range"),
          revenue_range: form.get("revenue_range"), uei: form.get("uei"), cage_code: form.get("cage_code"),
          socioeconomic_designations: values("socioeconomic_designations"), insurance: values("insurance"),
          bonding_capacity: form.get("bonding_capacity") ? Number(form.get("bonding_capacity")) : null,
          preferred_contract_min: form.get("preferred_contract_min") ? Number(form.get("preferred_contract_min")) : null,
          preferred_contract_max: form.get("preferred_contract_max") ? Number(form.get("preferred_contract_max")) : null,
          preferred_opportunity_types: values("preferred_opportunity_types"), geographic_preferences: values("geographic_preferences"),
          available_capacity: form.get("available_capacity"), business_development_goals: values("business_development_goals"),
          cloud_platforms: values("cloud_platforms"), engagement_preferences: values("engagement_preferences"),
          portfolio_links: values("portfolio_links"), sam_registered: form.get("sam_registered") === "" ? null : form.get("sam_registered") === "true"
        });
        notify("Profile facts saved");
        window.setTimeout(() => window.location.reload(), 350);
      } catch (error) {
        notify(error.message, true);
        submit.disabled = false;
      }
      return;
    }

    const extraction = event.target.closest("[data-capability-extraction]");
    if (extraction) {
      event.preventDefault();
      const form = new FormData(extraction);
      const submit = extraction.querySelector("button[type=submit]");
      submit.disabled = true;
      try { const result = await api("/api/my-profile/extract", { text: form.get("text"), source: form.get("source") }); notify(`${result.candidate_count} candidate facts extracted for confirmation`); window.location.reload(); }
      catch (error) { notify(error.message, true); submit.disabled = false; }
      return;
    }

    const risk = event.target.closest("[data-risk-form]");
    if (risk) {
      event.preventDefault();
      const form = new FormData(risk);
      try { await api(`/api/pursuits/${risk.dataset.pursuitId}/risks`, { risk: form.get("risk"), mitigation: form.get("mitigation"), likelihood: form.get("likelihood"), impact: form.get("impact") }); notify("Risk added to pursuit register"); window.location.reload(); }
      catch (error) { notify(error.message, true); }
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
    if (event.target.matches("input, textarea, select")) return;
    const map = { "1": "PASS", "2": "SAVE", "3": "REVIEW", "4": "PURSUE", "5": "TEAM_UP" };
    const action = map[event.key];
    if (field) {
      const currentIndex = Math.max(0, fieldNodes.findIndex(node => node.dataset.opportunityId === field.dataset.activeId));
      if (["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"].includes(event.key)) {
        const direction = ["ArrowRight", "ArrowDown"].includes(event.key) ? 1 : -1;
        const nextIndex = (currentIndex + direction + fieldNodes.length) % fieldNodes.length;
        event.preventDefault();
        focusFieldNode(fieldNodes[nextIndex].dataset.opportunityId, true);
        return;
      }
      if (event.key === "Enter" && event.target.closest("[data-field-node]")) {
        event.preventDefault();
        focusFieldNode(event.target.closest("[data-field-node]").dataset.opportunityId);
        field.querySelector(`[data-field-panel][data-opportunity-id="${field.dataset.activeId}"] h2`)?.focus();
        return;
      }
      if (event.key === "Escape") { event.preventDefault(); fieldNodes[currentIndex]?.focus(); return; }
      if (action) {
        const button = field.querySelector(`[data-field-panel][data-opportunity-id="${field.dataset.activeId}"] [data-decision="${action}"]`);
        if (button) { event.preventDefault(); button.click(); }
        return;
      }
    }
    if (!deck || !action) return;
    const button = activeCard()?.querySelector(`[data-decision="${action}"]`);
    if (button) { event.preventDefault(); button.click(); }
  });
})();
