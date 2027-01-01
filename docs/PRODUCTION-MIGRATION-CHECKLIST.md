# Production cutover checklist
- Preserve main and archive/production-before-restructure-2027-01-01.
- Candidate retains the existing Supabase endpoint, survivor_save_slots table, guest slot prefix and saved-progress key list (source comparison against main).
- No schema migration is intended.
- Before deployment: pass static and browser tests, verify authenticated sign-in and existing save read with a consenting test account, verify gameplay and physical mobile devices.
- Do not use a real player's save for destructive testing.
- Record baseline and candidate frame time and load time under matching settings.
- Deploy only after gates pass. Keep old commit available for rollback.
- After deployment check root entry, direct current release URL, auth redirect, service worker updates and save continuation.
- Historical version URLs are not preserved by the candidate; archival branch retains files.

## Cutover evidence — 2027-01-01
- Backup verified: 6d9f217134efa0158be2bbbc39ff7480e02e0502.
- Candidate inspected: 1d4b3972d39e35104959aad899b1808fe7b033f2.
- Account source comparison: identical Supabase endpoint, save table, guest prefix and all 24 matched storage/save identifiers. This is not a live authentication test.
- Canonical entry: index.html; legacy R20.4e URL preserves query and hash.
- Latest full browser gate for the interior fixture: run 53198752174, pending at inspection.
- Candidate repository: 232 blobs, 547835157 bytes; last measured distribution 361448518 bytes. Repository includes research assets excluded from packaging.
## Cutover procedure
1. Require a successful workflow for the exact candidate commit. Record its artifact and test evidence.
2. Verify authenticated sign-in and existing save read with a consenting account; do not overwrite real saves. Check physical PC and Android.
3. Re-read main and backup refs. If main changed, reconcile rather than overwrite.
4. Promote a reviewed production-only tree to main, preserving history and rollback commit. Do not publish unapproved NPC research assets. Ensure the actual Pages source matches the intended production tree.
5. Verify root and legacy URLs, account redirects, service worker, district loading and save continuation on the live site.
6. If a release-blocking regression occurs, restore the previous production tree in a new commit; avoid rewriting main history. Verify Pages redeployment.

## Live backend metadata verification
Read-only SQL metadata inspection confirmed public.survivor_save_slots has user_id uuid, slot smallint, progress jsonb, updated_at timestamptz; RLS enabled; authenticated SELECT granted; own_slots ALL policy uses auth.uid() = user_id for USING and WITH CHECK. No player rows accessed and no changes made. End-to-end authenticated browser test remains required.
