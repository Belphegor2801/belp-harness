# User Interface Guidelines (Belp UI Kit)

> For component lookups and usage guides, refer to skill: `ui-style`.

## Mandatory UI Library: `belp-ui-kit`
- **ALL WEB/FRONTEND INTERFACES MUST USE `belp-ui-kit` (`npm i belp-ui-kit`)**.
- **CORE PURPOSE**: By standardizing completely on `belp-ui-kit`, whenever the core library is updated (component upgrades, UI patches, responsive optimizations, dark mode refinements), **all projects across the ecosystem automatically receive updates synchronously**, eliminating piecemeal, broken, or duplicate UI logic across repositories.
- Installation & Integration:
  ```bash
  npm i belp-ui-kit
  # Peer dependencies: react react-dom lucide-react class-variance-authority clsx tailwind-merge
  ```
  Import stylesheet in the entry file (`main.tsx` or `App.tsx`):
  ```tsx
  import 'belp-ui-kit/style.css';
  ```

## Strict Restrictions

1. **STRICTLY NO NATIVE HTML CONTROLS**:
   - FORBIDDEN to use default native HTML elements: `<button>`, `<input>`, `<textarea>`, `<select>`, `<dialog>`, `<table border>`, `<ul>/<ol>` for data lists, etc.
   - MANDATORY 100% replacement with corresponding `belp-ui-kit` components:
     - `<button>` ➔ `Button`, `IconButton`, `Link`
     - `<input type="text">` ➔ `Input`, `SearchInput`
     - `<input type="password">` ➔ `Input` (with `showPasswordToggle`), `PasswordInput`
     - `<input type="number">` ➔ `NumberInput`
     - `<textarea>` ➔ `Textarea`
     - `<select>` ➔ `Select`, `Combobox`
     - `<input type="checkbox">` ➔ `Checkbox`
     - `<input type="radio">` ➔ `RadioGroup`
     - `<input type="range">` ➔ `Slider`
     - Toggle switch ➔ `Switch`
     - Data table ➔ `DataTable`
     - Modals / Dialogs ➔ `Dialog`, `ConfirmDialog`, `Drawer`, `Popover`
     - Form container & validation ➔ `FormField`
     - Badges / Tags ➔ `Badge`, `TagInput`
     - Notifications & Alerts ➔ `Alert`, `Toast` (via `useToast` & `ToastProvider`)
     - Pagination ➔ `Pagination`

2. **STRICTLY NO AD-HOC CUSTOM BASE COMPONENTS**:
   - DO NOT fabricate custom base or primitive components (`CustomButton`, `CustomInput`, `CustomModal`, `CustomCard` or any variants) inside project source code.
   - All interactive views and presentation structures must be composed directly from `belp-ui-kit` components.
   - Use `Stack`, `Card`, `Divider`, `Typography`, or project Tailwind layout utility classes for layout composition.

3. **NO STYLE OVERRIDE HACKS**:
   - DO NOT use `!important` or deep descendant CSS piercing into `belp-ui-kit` internals.
   - Customize appearance strictly via supported `variants`, `size`, `color` props, or token-compatible utility classes.

4. **STRICT ANTI-INLINE-STYLES RULE**:
   - **PROHIBITED**:
     - Using `style={{ ... }}` for layout, dimensions, spacing, alignment, shadows, or display states (e.g., forbidden: `style={{ minWidth: '...', width: '...', height: '...', padding: '...' }}`).
     - Copy-pasting repetitive, bulky utility class strings across multiple components (e.g., modal containers, topbars, footers, action button clusters, search bars).
   - **MANDATORY**:
     - Normalize all shared layouts and styling patterns into semantic CSS classes centralized in the project's stylesheet (e.g., `src/styles/components.css` or `@layer components` in `src/index.css`).
     - Global styling updates must be accomplished in the centralized stylesheet, ensuring instant system-wide consistency.
     - **Sole Exception**: Inline styles are permitted only for dynamic, user-selected runtime colors stored in the database (`color_hex` on category badges or color dots) where static classes cannot be pre-defined.

## Aesthetics & Token Standards
- **Dark-First Technical Aesthetic**: Adhere to `belp-ui-kit` color schemes (dark background `#0b0b0f`, card surface `#13111c`, 1px hairline borders, Electric Violet accent `#853bce`). Synchronize light mode support via `dark`/`light` classes.
- **Typography**: `Inter` for general copy/labels and `JetBrains Mono` for codes, technical IDs, hashes, and metrics.
- **Design Tokens**: Standard Tailwind token classes; DO NOT hardcode arbitrary raw hex colors or ad-hoc pixel values.

## State & Experience Standards
- **Complete 4-State Handling**: Every data-driven screen must handle all four states:
  - Loading: `Skeleton` or `Spinner`.
  - Empty: `EmptyState` from `belp-ui-kit`.
  - Error: `Alert` (with error code & retry action).
  - Success / Ready: Full rendered interface.
- **Destructive Actions**: All delete or irreversible operations MUST require confirmation via `ConfirmDialog` with `variant="destructive"`.
- **Formatted Presentation**: Transform UTC timestamps to local timezone using shared helper/pipe; format currency and numeric quantities cleanly without manual string concatenation.

## Localized Skeleton Loading During Filter & Search
- **LOCALIZE SKELETONS TO AFFECTED DATA CONTAINERS ONLY; DO NOT RELOAD THE ENTIRE SCREEN**:
  - When users interact with filters (FilterBar, category/status dropdowns, DatePicker/DateRangePicker), SearchInput, category tabs, or Pagination:
    - **FORBIDDEN** to trigger full-page loading or render viewport-wide skeletons that obscure the Header, Breadcrumbs, Search bar, or Filter controls.
    - **MANDATORY** to render localized `Skeleton` or `Spinner` indicators strictly inside the data container (`DataTable`, card grid, content list).
  - **Preserve Control States**: Keep toolbar, filters, search input, tabs, and headers stably mounted to avoid layout shifts and maintain user context.
  - **Two-Tier Loading Architecture**:
    - `Initial Load`: App shell skeleton for initial page load when no data exists.
    - `Refetch / Filter / Search Load`: Localized data-region skeleton or subtle loading overlay only.

## Toast Notification Standards
- **MANDATORY TOAST MESSAGES FOR ACTION FEEDBACK**:
  - All feedback for user actions (save, update, delete, form submit, async API calls, copy-to-clipboard) MUST use Toast messages via `useToast` (wrapped in `ToastProvider`):
    - Success: `addToast({ title: '...', description: '...', variant: 'success' })`
    - Failure / Business Error: `addToast({ title: '...', description: '...', variant: 'destructive' })`
    - Warning: `addToast({ title: '...', description: '...', variant: 'warning' })`
    - Information: `addToast({ title: '...', description: '...', variant: 'info' })`
  - **FORBIDDEN**: Using browser native `window.alert()`, `window.confirm()`, custom popups, or temporary inline floating banners.

## Delete Confirmation Standards
- **MANDATORY CONFIRM DIALOG FOR ALL DELETION ACTIONS**:
  - Every deletion, record removal, resource revocation, or cancellation MUST display a `ConfirmDialog` from `belp-ui-kit`.
  - Must specify `variant="destructive"`.
  - Required props: `confirmLabel="Confirm Delete"`, `cancelLabel="Cancel"`, `isLoading` while calling API to prevent double-clicks.
  - **FORBIDDEN**: Deleting immediately upon button click, using browser `window.confirm()`, or passing incorrect prop names (`confirmText`/`cancelText`).

## Password Visibility Toggle Invariant
- **MANDATORY SHOW/HIDE TOGGLE ON ALL PASSWORD INPUTS**:
  - Every password field across all forms (Login, Register, Change Password, Confirm Password, API Secret input) MUST include an interactive visibility toggle button (`Eye` / `EyeOff` icon from `lucide-react`) allowing users to view or obscure the entered password.
  - In `belp-ui-kit`, `Input` automatically defaults `showPasswordToggle={true}` when `type="password"`, and dedicated `PasswordInput` is provided for seamless integration.
  - **STRICT PROHIBITION**: Rendering raw password fields without visibility toggle buttons is strictly forbidden to prevent user typing frustration and ensure accessibility.

## Constant Border Width & Anti-Layout-Jitter Invariant
- **MANDATORY CONSTANT BORDER WIDTH**:
  - All interactive elements (cards, tabs, buttons, pills, list items, options, inputs) MUST maintain a constant, pre-allocated border width across all states (`default`, `hover`, `focus`, `active`, `selected`).
  - Elements that visually appear without a border in their default state MUST be initialized with an invisible/transparent border of the exact same width (e.g., `border border-transparent` or `border border-slate-200/80`).
  - On hover or selection, styles MUST ONLY transition border color (e.g., `hover:border-slate-300`, `active:border-[#4F46E5]`, `border-[#4F46E5]`), NEVER change `border-width`.
  - **STRICT PROHIBITION**:
    - Switching from `border-0` to `border` or `border-2` on hover/active is strictly prohibited.
    - Switching from `border` (1px) to `border-2` (2px) on active selection is strictly prohibited.
    - Adding or removing border width dynamically alters layout box dimensions, causing adjacent elements to jitter, shift, or twitch ("layout shift"). All state transitions must preserve 100% stable geometry.

## Frontend Compilation Discipline & Error Prevention
1. **TypeScript Props Synchronization (Anti-TS2739)**:
   - When introducing or modifying child component props, default to optional (`prop?: Type`) with sensible fallbacks. If required, update all parent call sites simultaneously. Never leave `TS2739` or `TS2741` errors.
2. **Standardized `belp-ui-kit` API Contract (No Hallucinated Props)**:
   - `Select`: Compound component (`<Select><SelectTrigger><SelectValue/></SelectTrigger><SelectContent><SelectItem/></SelectContent></Select>`).
   - `ConfirmDialog`: Use `confirmLabel` and `cancelLabel`.
   - `DatePicker`: `value` takes `Date | null`, `onChange: (date: Date | null) => void`.
   - `DataTable`: Requires `rowKey: (row: T, index: number) => string | number`.
   - `Alert`: Compound component (`<Alert variant="..."><AlertTitle/><AlertDescription/></Alert>`).
   - `Badge`: Valid variants: `'default' | 'secondary' | 'outline' | 'success' | 'warning' | 'destructive' | 'info'`.
   - `FormField`: Must wrap exactly one single child element.
3. **UI Layout & Design Conventions (Learned from MyLife)**:
   - Action Button Naming: Mandatory pattern `Add + <Entity Name>` (e.g., `Add Task`, `Add Category`). Forbidden: `Create New`, `New Task`, `+ Add`.
   - Button Icon Size: Standard 16x16 (`w-4 h-4`), toolbar height `h-8` (`size="sm"` or `size="icon-sm"`).
   - Form & Modal: Fixed center-screen positioning. Omit `hint` below inputs; use `placeholder` instead. Multi-line Textarea `rows={4}` or more.
   - Toast Z-Index: Top-tier system depth (`z-[99999]`).
   - Date Display Format: Always format as `DD/MM/YYYY` or `MM/YYYY`, never raw `YYYY-MM-DD`.
   - Defensive API Envelope Parsing: `const items = Array.isArray(data) ? data : data?.items || [];`.
4. **Mandatory Build Gate Verification**:
   - All frontend changes must verify with `npm run build` (`tsc && vite build`) or `npx tsc --noEmit`. Read actual execution output before reporting completion.
5. **Dark Mode & Light Mode Synchronization**:
   - DO NOT hardcode static dark colors (`bg-[#1e293b]`, `text-[#f8fafc]`) without a `dark:` prefix. DO NOT hardcode light colors (`bg-white`) without dark variants.
   - WCAG AA Contrast in Dark Mode: Secondary/Body text must use `dark:text-slate-300` (`#cbd5e1`). Slate 500/600 in Dark Mode is strictly forbidden. Headings use `dark:text-slate-50`/`slate-100`. Muted copy uses `dark:text-slate-400`.
   - Dark Mode Badge Colors: Alpha backgrounds `rgba(..., 0.22)`, borders `rgba(..., 0.45)`, legible bright text.

## Enforcement & Verification Mechanism
- **Mandatory Build Gate**: Frontend compilation verified via 
pm run build (	sc && vite build) or 
px tsc --noEmit with exit code 0 required.
- **AST UI Component Linter**: Prohibits native HTML controls; asserts 100% usage of elp-ui-kit components.
- **Delete Confirmation Quality Gate**: Mandatory ConfirmDialog variant destructive verified via automated unit test assertions.
- **Dark Mode Contrast Verification**: Automated accessibility checks asserting WCAG AA contrast for dark mode slate text tokens.
