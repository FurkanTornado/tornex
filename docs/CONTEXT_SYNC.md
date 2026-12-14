# Optional Context Synchronization

This profile-independent installation standard applies when a project explicitly enables context synchronization. Tornex does not include or require a synchronization runtime, hosting service, scheduler, Python installation or remote repository for its normal Markdown/Git workflow. The synchronization implementation and publication scope require separate user authorization.

## Project-local layout

```text
project-root/
  .gitignore
  .context-sync/
    sync.py                  # Example Python entry point
    config/
    state/
    logs/
    tests/
    repository/              # Local synchronization repository
    scheduler/               # Rendered scheduler definition and rollback copy
```

The subdirectories are illustrative; create only what the implementation needs. All persistent project-specific synchronization scripts, configuration, working copies, state, logs, tests, evidence and migration backups belong under the project-local `.context-sync/`. Do not store persistent tools in system temporary directories or a separate application-support workspace. Resolve the actual project root and use explicit paths rather than relying on the current shell directory.

Add `/.context-sync/` to the **product repository's root** `.gitignore` before creating the workspace. Check that no synchronization files are already tracked; an ignore rule does not remove tracked files. Never remove tracked files or rewrite history without separate approval. Explicitly exclude this directory from product archives, release assets and synchronization discovery, regardless of Git ignore behavior. Its own local Git repository, if used, is separate and must never be staged in the product repository.

Keep credentials in the OS credential store or another approved credential mechanism. Do not put credentials into configuration, source files, scheduler definitions, logs or exported context.

## Discovery and publication

- Define approved source roots, eligible document types and an explicitly approved destination. Technical context may be synchronized to an authorized private context repository; do not equate private hosting with permission to publish every file.
- Automatically discover newly eligible documents within that scope on each run. Do not use a permanently frozen list of exact filenames as the only discovery mechanism, and do not broaden the approved scope automatically.
- Exclude synchronization workspaces, nested repositories, credentials, logs, caches, raw evidence, product build outputs and other non-approved material. Resolve and verify paths within the approved root without following symlinks or special files. Do not recurse into an unapproved directory.
- Validate all proposed additions, modifications and removals before publication. Apply sensitive-content checks to eligible content on each run; fail closed on ambiguity, unreadable content or a failed check. Keep the last known-good remote state intact if publication is blocked. Do not silently delete remote-managed documents or rewrite remote history; require explicit approval for scope removals.
- Use a dry-run to show a sanitized proposed change summary. Prevent overlapping runs with a project-local lock, keep operations bounded, and make repeated runs idempotent. Recheck the approved scope and destination before publication. No automatic push or publication before authorization.

Store bounded, sanitized logs and state locally; never log secret values or raw sensitive content. Rotate logs and record last success, failure, and blocked publication status. A scheduler invocation is not proof of a successful synchronization.

## macOS LaunchAgent standard

Use a user-level LaunchAgent, not a system-wide daemon. The installed definition is the only project-specific synchronization component that needs to live outside the project root. Keep the rendered definition, template and rollback copy inside `.context-sync/scheduler/` as needed.

Use the [LaunchAgent template](templates/context-sync.launchagent.plist) as a starting point for a Python-based implementation. It is a non-runnable template until all placeholders are replaced; it does not install or implement a synchronizer. An alternative runtime is allowed if its entry point and invocation are explicitly documented.

| Setting | Standard |
| --- | --- |
| Installed location | `~/Library/LaunchAgents/<Label>.plist` |
| Label | Unique, stable, project-specific identifier |
| ProgramArguments | Verified absolute interpreter path and project-local sync entry point; only supported arguments |
| WorkingDirectory | Absolute project-local `.context-sync/` path |
| StartInterval | 300 seconds by default; configurable with approval |
| RunAtLoad | true |
| ProcessType | Background |
| LowPriorityIO | true |
| EnvironmentVariables / PATH | Explicit, verified, minimal tool search path; no credentials |
| StandardOutPath / StandardErrorPath | Separate files under project-local `.context-sync/logs/` |

The scheduler runs with the user's privileges; it must not be used to bypass agent sandbox restrictions or access controls. It is not a real-time delivery guarantee: sleep, logout, network availability and execution duration affect scheduling. Keep sync implementation and state in the project even if a different operating system uses a different scheduler.

### Installation and verification

1. Confirm the intended root, approved discovery scope, remote destination and existing synchronization status. Review existing files before overwriting anything. Verify ignore and packaging exclusions before writing persistent artifacts.
2. Prepare the local implementation and logs directory, check the interpreter and Git paths, then render the template using actual absolute paths. Replace placeholders using an XML-safe serializer; do not leave unresolved placeholders, shell substitutions or tilde paths. Do not add unsupported flags.
3. Check the rendered property list syntax (for example, `plutil -lint` on macOS), its label, interpreter, working directory and log paths. Run only approved, benign verification: a manual dry-run and a bounded normal run against explicitly authorized content and destination. Record the real results; missing tests are not passes.
4. With explicit OS installation and activation authorization, place the rendered definition at the user LaunchAgents location and load it in the appropriate user session. Verify the actual registered definition, job status, last exit status and sanitized log. Do not assume that a loaded job has successfully published.
5. Confirm that an eligible new benign context document is discovered automatically and that the publication scope is unchanged. Confirm that repeat runs do not introduce redundant updates. Record the configuration, platform, observed result and any unverified scope in the private project evidence.

Use the local macOS manuals `launchd.plist(5)` and `launchctl(1)` for platform-specific behavior. See Apple's [Creating Launch Daemons and Agents](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html) for background job conventions.

## Existing installation migration and rollback

Inventory the existing script, scheduler definition, configuration, local mirror, state and logs. Preserve the existing approved scope and destination. Before moving anything, stop or unload the old scheduled job with authorization and verify no synchronization process is active. Back up the relevant files and prior configuration inside the private project workspace (protected against publication).

Stage the new project-local layout and verify it without publishing. Update only the project's own scheduler definition after approval. Check the dry-run, authorized normal operation, job state, and destination before declaring migration complete. Do not run both installations simultaneously. Retain the old installation until the new one is accepted; deletion is a separately authorized cleanup step.

If verification fails, stop the new job, restore the previous definition and preserved state with authorization, and confirm that only the previous job is active. Do not overwrite newer local or remote data or make remote rollback changes without approval.

For removal, disable the scheduler first and preserve evidence/state according to the user's retention decision. Remove the system definition or local workspace only with explicit authorization. The selected Tornex profile remains usable without synchronization.
