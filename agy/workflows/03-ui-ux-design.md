---
name: workflow-ui-ux-design
stage: 3
title: UI/UX & Frontend Design
attached_skills:
  - ui-ux-pro-max
  - frontend-design
  - design-it
  - ui-style
---

# Stage 03: UI/UX & Frontend Design

> **Objective**: Design a coherent, intuitive interface system supporting Dark/Light mode in compliance with WCAG AA, 100% composed from the mandatory **`belp-ui-kit`** library and enforcing strict UI error-prevention rules.

---

## 1. Attached Skills

* **`ui-ux-pro-max`**: Comprehensive UI/UX guide: visual hierarchy principles, whitespace ratios, typography, card structures, tables, and responsive layouts.
* **`frontend-design`**: Modern frontend system architecture, component decomposition, and rendering performance optimizations.
* **`design-it`**: Detailed UI styling aesthetic definitions, visual design guides, and micro-interactions.
* **`ui-style`**: Mandatory rules for `belp-ui-kit`, component catalog, dark-first tokens, anti-inline-styles rule, and TypeScript props discipline (anti-TS2739).

---

## 2. Step-by-Step Execution Guide

### Step 1: Enforce Strict UI Restrictions
1. **STRICTLY PROHIBIT NATIVE HTML CONTROL ELEMENTS**:
   - Forbidden: `<button>`, `<input>`, `<textarea>`, `<select>`, `<dialog>`, native tables.
   - 100% replacement using `belp-ui-kit` components:
     - Buttons: `Button`, `IconButton`, `Link`.
     - Inputs: `Input`, `NumberInput`, `Textarea`, `Select`, `Combobox`, `DatePicker`.
     - Tables: `DataTable` (mandatory `rowKey` prop), `Pagination`.
     - Dialogs: `Dialog`, `ConfirmDialog` (using `confirmLabel` and `cancelLabel`).
     - Feedback: `useToast` (`ToastProvider`), `Alert` (compound component).
2. **NO AD-HOC CUSTOM BASE COMPONENTS**:
   - Forbidden: Writing `CustomButton`, `CustomInput`, `CustomModal`.
   - Compose views directly using the available `belp-ui-kit` catalog.
3. **ANTI-INLINE-STYLES — CENTRALIZED STYLESHEET**:
   - Forbidden: `style={{ ... }}` for layout, dimensions, width, height, padding, flex.
   - Define semantic classes in centralized stylesheets (`src/styles/components.css` or `@layer components`).
   - Sole exception: dynamic runtime `color_hex` stored in the database.

### Step 2: Implement Complete 4-State Handling
Every data-driven screen must implement all four states:
1. **Loading**:
   - *Initial page load*: App shell skeleton.
   - *Filter / Search Refetch*: **MANDATORY LOCALIZED SKELETON LOADING**, never blank the entire viewport or obscure Header/Filter bars.
2. **Empty**: Display `EmptyState` from `belp-ui-kit` with a helpful primary call-to-action.
3. **Error**: Display `Alert` (variant `destructive`) with error explanation and a "Retry" button.
4. **Success / Ready**: Render complete `DataTable` or content grid.

### Step 3: Dark & Light Mode Contrast Standards (WCAG AA)
1. DO NOT hardcode static dark colors (`bg-[#1e293b]`) without the `dark:` prefix.
2. DO NOT hardcode standalone `bg-white` on dropdowns/dialogs leading to white-on-white text issues.
3. Dark Mode Typography Rules:
   - Primary Headings: `dark:text-slate-50` or `dark:text-slate-100`.
   - Body / Secondary: `dark:text-slate-300` (DO NOT use Slate 500/600 on dark backgrounds).
   - Muted / Metadata: `dark:text-slate-400`.

### Step 4: Interaction & Action Feedback Standards
1. **Action Notifications**: 100% Toast Messages via `useToast` (`success`, `destructive`, `warning`, `info`). Browser `window.alert()` is strictly forbidden.
2. **Deletion Flow**: Mandatory `ConfirmDialog` with `variant="destructive"`, `confirmLabel="Confirm Delete"`, `cancelLabel="Cancel"`, and `isLoading` prop to prevent double-submissions. Instant deletion on button click is strictly forbidden.

---

## 3. Deliverables & Artifacts
- Screen layouts and components composed from `belp-ui-kit`.
- Centralized clean stylesheets (zero dirty inline styles).
- Complete 4-state data handling with localized loading skeletons.

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to the next stage only when:
> 1. All UI controls adhere 100% to `belp-ui-kit` with zero native HTML form controls.
> 2. Visual layout conforms to WCAG AA contrast in both Dark and Light modes.
> 3. Delete confirmation dialogs and action toast feedbacks are implemented with validated props contracts.
