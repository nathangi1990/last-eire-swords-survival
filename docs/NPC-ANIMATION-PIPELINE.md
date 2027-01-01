# NPC animation preparation
All eleven permissively labelled candidates remain in the inventory; ten are extracted. Source licence claims are provisional.
1. Preserve original GLBs and hashes. Export derivatives separately under assets/npcs/animated/.
2. Audit skeleton joint names and rest pose using scripts/audit_npc_rigs.py.
3. For six skinned models, map humanoid joints and retarget licensed animation clips in Blender; validate deformation and root motion.
4. For five unskinned models, optimize geometry where needed, create humanoid skeleton and weight paint before retargeting. Recover the oversized scout locally first.
5. Export GLB with embedded Idle, Walk, Run, Work and Attack actions; verify foot placement, clothing, scale and mobile performance.
6. Record animation source, licence, author, modifications and derivative SHA-256. Do not overwrite original hashes.
7. Only enable gameplay after visual approval; runtime requires skeleton and idle/walk clips as a minimum. This is a technical gate, not legal clearance.
No new rigs or animation clips are produced by the audit itself.
