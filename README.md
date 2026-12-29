# AI-assisted pipeline reviewer

A GitHub Actions demo that helps a developer investigate a failed job. Python identifies the first recognized error locally. An optional language model prioritizes three locally defined checks. The developer decides what to do. The tool never executes suggestions or retries deployments.

[Architecture](docs/architecture.md) · [Security model](docs/security.md)

## Reproduce the incident

Use Python 3.9+ and Node.js from the repository root.

```sh
python3 -m unittest discover -s tests
env -u DATABASE_URL node app.js > demo.log 2>&1 || python3 -m triage.cli demo.log
```

The app intentionally exits with an error. The report identifies the missing database setting and suggests checking the job reference, environment access and variable mapping. No account or API key is needed.

## Data flow and limits

- The parser recognizes Python failures, missing DATABASE_URL, a Node module resolution error and a deployment progress deadline. Earlier unrecognized failures may be missed. A matched symptom does not establish root cause.
- Only a fixed description and its reviewed checklist go to the model. Unknown logs receive local guidance. Invalid responses and provider failures fall back to local checks. The validator accepts only a permutation of the supplied check indices. Review suggestions before acting.
- For optional integrations install `python3 -m pip install openai requests`. Use `--ai` with `OPENAI_API_KEY` or `--slack` with `SLACK_WEBHOOK`. Slack receives the report and, in Actions, the run link. Keep credentials out of logs and source control.
- Pushes and pull requests run offline tests. Once merged, manually run **Pipeline reviewer** on main to trigger the intentionally failing demo. Configured repository secrets enable the corresponding integrations. The failure stays visible. The workflow requests read-only contents access and does not upload raw logs.
- The demo runs trusted sample code on the same runner as the reviewer. Isolate untrusted workloads from credentials before extending this to external builds.

## Automatic test failure diagnosis

On pushes and pull requests the unit test step captures output in a runner-local file. A nonzero exit keeps the job red and triggers an offline report in the Actions run summary. No model or Slack credentials are used for this path. The report lists the first recognized symptom and three checks. Generic failures stay unknown. Checkout failures, runner loss and unrelated workflows are outside this integration.

Python signatures include failed assertions, missing modules, import errors, syntax and indentation errors, missing files and permission errors. For a full traceback, reproduce the test locally with the command above. The workflow deliberately omits raw test output from public logs.
