# Project Guidelines

## Versioning + docs discipline (mandatory on every change)
Every user-facing code change must, in the same PR/commit:

1. **Bump the version** — single source of truth is `package.json` (and
   `package-lock.json` root `version` field, keep them in sync):
   - new feature / user-visible enhancement → **minor** bump (e.g. `0.1.0` → `0.2.0`)
   - bugfix / internal refactor → **patch** bump (e.g. `0.2.0` → `0.2.1`)
   - breaking change / the app leaving early-stage → **major** bump
   - use `npm version <minor|patch|major|...> --no-git-tag-version` so the lockfile stays in sync.
2. **Update root `CHANGELOG.md`** — add a `## [x.y.z] - yyyy-mm-dd` section at the top
   describing the change in user-facing terms except any admin section changes.
3. **Update the in-app changelog** (`src/lib/changelog.ts`) — prepend a new `ChangelogEntry`
   (version = the bumped version, category = feature/improvement/fix, title + bullet items).
   The `ChangelogDialog` on the home page / dashboard auto-opens once per new version,
   so this is how users learn about the change.
4. **Update `IMPLEMENTED.md` / `MISSING.md`** — mark what shipped, what's still pending,
   and any migration notes (apply SQL to the remote Supabase SQL editor manually).
5. Verify: `npm run typecheck` (`tsc -b`), `npm run lint` (oxlint), `npm run test:unit`,
   then a clean prod build (`pkill -f vite; rm -rf dist; npm run build`) and restart the
   dev server (`npm run dev`, Vite on :5173). E2E gate: `npm run test:e2e` (Playwright
   starts the dev server itself).
6. Make browser tests: open `http://localhost:5173` in Chrome, Firefox, Edge, Safari, and mobile Safari (iOS simulator) to verify the UI looks correct and the app works as expected. Check the console for errors/warnings.
7. Review the change to check any OWASP security issues (XSS, CSRF, SQL injection, etc.) and that the code is clean and maintainable. If in doubt, ask a senior developer for a review.

## Code quality and review
1. Verify below rules before submitting a PR, ask yourself below rules and questions. If any rule is violated, add a comment explaining why it is safe to ignore.
- Find all of the implicit state machines in my app.
- Does the change have tests that fail without it?
- What happens if this runs twice?
- What happens when a dependency is slow or down?
- Is this abstraction solving a real problem or an imagined one?
- Will someone understand this code in 6 months? If not, add a comment or refactor.
- Should this code exist at all?

## Other conventions
- All i18n additions must cover all 5 locales: en/de/tr/es/it; validate with
  `python3 -m json.tool`.
- **Changelog localization**: English changelog texts live in
  `src/lib/changelog.ts` (source of truth + fallback); the other languages go into
  `messages/{tr,de,es,it}.json` under `changelog.entries.<key>.*` (title +
  items[]). Every new `ChangelogEntry` needs an `entries.<key>` block in those
  four files or the non-English UI falls back to English.
- Never commit unless the user explicitly asks.
- `supabase/migrations/NNNN_name.sql` are applied to the remote project manually
  via the Supabase SQL editor (no CLI available); mention that in the change notes.
- Stack (ADR-0001, post-cutover): Vite 8 + React 19 SPA, deployed as static assets
  to Cloudflare via `wrangler.toml` (`npm run deploy` = build + `npx wrangler deploy`).
  Build-time env is only `VITE_SUPABASE_URL` / `VITE_SUPABASE_ANON_KEY` (see
  `.env.example`); locale routing is a path prefix (en root, `/de /tr /es /it`).