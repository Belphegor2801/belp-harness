---
name: ui-style
description: >-
  User Interface design rules — prioritize existing components, design tokens, Vietnamese UI labels/i18n,
  shared pipes/helpers for currency and date-time formatting, comprehensive screen states (loading/empty/error/success),
  and building UI from design specs. Use when writing or modifying UI components, styling, layout, forms, or new screens.
  Triggers: "UI", "component", "style", "CSS", "screen", "form", "Figma", "design", "button", "table", "dialog".
---

# UI Styling & Component Guidelines

## Components: Prioritize Existing Over Custom
- **Order of Precedence**: (1) Official components from the project's design system / UI library (`belp-ui-kit`), (2) Shared components already in the repository, (3) Creating a new component only when no equivalent exists.
- **Strict Prohibition**: DO NOT re-invent existing components (button, input, select, table, dialog, toast, etc.). DO NOT hack internal component styles with `!important` or deep descendant DOM piercing selectors.
- **Component Placement**: New components: place in the appropriate layer (`src/components/common` or `shared/` for reusable components, feature folders for domain-specific views) adhering to project naming conventions.

## Design Tokens & Styling
- **Design Token Invariant**: Colors, spacing, font sizes, border radii, shadows: use **design tokens / variables** from the design system or centralized theme. DO NOT hardcode arbitrary raw hex color codes or ad-hoc pixel values.
- **Styling Architecture**: Author styles using the project's standard mechanism (Tailwind utility classes, CSS variables, centralized component classes). Avoid inline styles except for truly dynamic runtime values (e.g., user-chosen hex colors).
- **Quality Gate**: Adhere strictly to project stylelint and formatting rules — do not loosen configurations.

## Content & Presentation Formatting
- **Language Convention**: UI labels, text, messages: **Vietnamese** (unless the project specifies otherwise or uses multi-lingual i18n).
- **Formatting Helpers**: Monetary values, numbers, timestamps: format via shared project pipes/helpers (converting UTC to local time at display). DO NOT perform manual string concatenation or formatting inside components.

## Screen States & User Experience
- **4-State Standard**: Every data-driven screen must handle all states: loading (skeleton/spinner), empty (`EmptyState`), error (`Alert` with clear messaging and retry), and success/ready.
- **Form UX Discipline**: Forms: field-level validation feedback; disable submit buttons while submitting; prompt confirmation before destructive or irreversible actions.
- **Responsive Accessibility**: Responsive design: conform to standard breakpoints; avoid fixed container widths. Maintain core accessibility (labels, focus indicators, WCAG AA contrast).

## Implementing UI from Design Specs
- **Design Spec Fidelity**: When Figma or design assets are provided: match design specifications accurately, mapping layouts to available tokens and components.
- **Edge Case Clarification**: When design specs lack edge cases (hover states, empty states, error states): ask the user for clarification rather than hallucinating designs.
