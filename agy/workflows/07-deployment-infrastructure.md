---
name: workflow-deployment-infrastructure
stage: 7
title: Deployment, Infrastructure & Git Delivery
attached_skills:
  - cloudflare-pages
  - cloudflare-zero-trust
---

# Stage 07: Deployment, Infrastructure & Git Delivery

> **Objective**: Package the application for production, configure secure web hosting deployments, establish Zero Trust access policies for internal services, and deliver codebase updates via standardized Git version control.

---

## 1. Attached Skills

* **`cloudflare-pages`**: Packaging and deploying static or full-stack web applications (Next.js, Vite, Remix) to Cloudflare Pages with deployment previews, custom domains, and Edge functions.
* **`cloudflare-zero-trust`**: Configuring Cloudflare Access security policies, identity verification, and device posture to protect internal management dashboards and tools.

---

## 2. Step-by-Step Execution Guide

### Step 1: Production Packaging (Production Build)
1. Execute the production bundle command:
   ```bash
   npm run build
   ```
2. Inspect the output directory (`dist/`, `.output/`, or `build/`):
   - Confirm static assets are compressed and optimized.
   - Verify that bundle size remains within normal operational limits.

### Step 2: Web Hosting Configuration (Cloudflare Pages)
1. Configure build commands and output directories in dashboard or `wrangler.toml`.
2. Define production environment variables via Secret Manager or Cloudflare Dashboard (never commit secrets to git).
3. Verify deployment preview builds to ensure production web parity.

### Step 3: Zero Trust Access Security (Cloudflare Zero Trust)
1. For internal administration dashboards or tooling:
   - Configure a Cloudflare Access Application.
   - Define Access Policies: Restrict access to authorized email domains or identities via OTP/SSO.

### Step 4: Standardized Git Delivery
1. Inspect git staging status:
   ```bash
   git status
   ```
2. Follow **Conventional Commits**:
   - `feat: <description in English>`
   - `fix: <description in English>`
   - `refactor: <description in English>`
   - `docs: <description in English>`
3. Stage specific files and push to remote:
   ```bash
   git add <specific file paths>
   git commit -m "feat: implement feature"
   git push origin <branch>
   ```
   > [!CAUTION]
   > **PROHIBITIONS**:
   > - Strictly DO NOT use blind `git add .` or `git add -A` without review.
   > - Never use `git push --force` on shared branches.

---

## 3. Deliverables & Artifacts
- Production-ready build artifacts.
- Deployment configuration and Zero Trust access policies (if applicable).
- Clean Git commit with Conventional Commits message pushed to remote.

---

## 4. Gate Exit Criteria
> [!IMPORTANT]
> Transition to **Stage 08: Self-Evaluation & Skill Evolution** only when:
> 1. Codebase is safely committed with a clean Git history.
> 2. Zero secrets or sensitive local files are committed or pushed to remote.
