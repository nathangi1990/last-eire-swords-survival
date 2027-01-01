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
