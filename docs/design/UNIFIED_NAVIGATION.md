# Unified Two-Ribbon Navigation

## Purpose

Swambok uses one global navigation architecture across Field Entry, the Opportunity Field, supporting routes, and network operations. The former navigation markup encoded a permanent `<aside>` and relied on conflicting CSS to reposition it. The shared header now expresses a horizontal operating system directly.

## Ribbon 1: Identity and System State

The upper ribbon contains:

- Swambok identity and product category;
- current organization, with a membership-scoped switcher when more than one organization is available;
- active Opportunity Lane and all authorized lane controls;
- deterministic or live-source state;
- unread Field Event count;
- authenticated user identity;
- Signal Map or Capability Signature access;
- settings where authorized;
- and sign out.

Unauthenticated Field Entry retains the same upper geometry with deterministic or secure-workspace state.

## Ribbon 2: Operating Areas

Organization members receive this ordered workflow:

1. Opportunity Field
2. Discover
3. Decision Deck
4. Collaborators
5. Connections
6. Pursuits

The controlled More menu contains Signals, Operations, Analytics, Settings, and Administration when the active user is authorized. Professional users without an organization see only accessible collaborator workflows. Active primary routes use an amber lower rail; active secondary routes mark the More control and the exact menu item.

Unauthenticated users see the informational sequence Discover, Decide, Team, Pursue in the same second-ribbon position.

## Shared Implementation

- `swambok/templates/app_header.html` owns all global navigation markup.
- `swambok/templates/base.html` includes the header exactly once for public and authenticated pages.
- `swambok/web.py` centralizes navigation labels, destinations, authorization, active-state calculation, and unread-event state.
- `swambok/static/swambok.css` owns desktop, tablet, and mobile geometry.
- `swambok/static/swambok.js` aligns the active primary route inside the mobile horizontal rail without animation.

No route duplicates global navigation markup. Contextual field modes, profile sections, calibration groups, and pursuit controls remain inside page content.

## Responsive Behavior

Desktop uses 64px and 46px sticky ribbons. Tablet preserves both ribbons and compresses labels. Mobile uses a 58px identity ribbon and a 44px operating ribbon, hides scrollbar chrome while retaining horizontal keyboard/touch scrolling, shows the current organization under the brand, and exposes secondary tools in a bounded menu sheet. No persistent mobile sidebar exists.

## Accessibility

Navigation uses semantic `header`, `nav`, links, buttons, `details`, `summary`, labels, `aria-current`, `aria-pressed`, and accessible state names. Focus treatment remains centralized and visible. Account and More menus remain native keyboard-operable disclosure controls. No route or lane depends on gesture input.
