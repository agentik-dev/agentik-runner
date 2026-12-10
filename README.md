# agentik-runner

`agentik_runner` is the runner core of the agentik suite: a standard-library-only Python package (3.9 and later) that holds what runs work, the `claude` launch, worktrees, the check then the merge, and restarts. It ships no plugin and no installer of its own: each consumer vendors it by commit sha into its own `plugin/lib/agentik_runner/` with `scripts/vendor`, which writes a `PIN` naming the version and the full sha, and a `scripts/runner.sha256` list the consumer's `make hygiene` checks.
