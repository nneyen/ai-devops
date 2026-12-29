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

## Practice a failure

Once the workflow is on the default branch, open **Actions → Pipeline failure practice → Run workflow**. Choose **assertion**, run it, then open the run summary. The sample expects 5 and receives 4. A red run is intentional. Read the diagnosis and three checks, then start a new run with **pass** to see the corrected expectation. Re-running the old run repeats its original input.

Other choices exercise a missing module, a missing file, invalid syntax or an unexplained exit. The last case should report an unknown cause. This manual workflow uses local rules and does not run on pushes or pull requests.

**Notify Slack** is off by default. Enable it on a trusted branch to send one labeled practice alert on failure through the repository’s `SLACK_WEBHOOK`. Passing scenarios stay silent. A green notification step means Slack acknowledged the request. The simulated failure keeps the overall run red.

Try it locally before merging with the following commands.

```sh
python3 examples/practice.py assertion > practice.log 2>&1 || python3 -m triage.cli practice.log
python3 examples/practice.py pass
```

### AI-assisted practice

Select **Use AI to prioritize possible causes** to rank three reviewed cause-and-check pairs for known failures. The repository secret `OPENAI_API_KEY` enables the model call, which may incur API charges. The provider receives the fixed symptom and catalog entries only. Similar failures with the same signature provide identical evidence. Rankings are suggestions, not proof of root cause.

The summary reports **AI ranked** for a validated response, **local fallback** for a provider or validation failure, and **local** when disabled or unrecognized. Slack can be enabled independently. It reconstructs the checklist using the validated index order without a second model request.
