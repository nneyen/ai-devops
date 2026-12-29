# Security model

Protect log contents, credentials and deployment authority. Treat logs and model responses as untrusted. Trust the reviewed application code, workflow, runner and installed dependencies. This design does not isolate a compromised runner.

| Threat | Control | Remaining risk |
| --- | --- | --- |
| Secrets in logs | Drop lines with common credential markers locally. Only catalog strings enter model requests. | Patterns miss some secrets and discard useful evidence. Never export sanitized lines. |
| Instructions embedded in errors | No log fragments, repository names or actor names enter the model prompt. | A forged error can select the wrong checklist. Verify the original job before acting. |
| Unexpected model output | Validate the ranking and reconstruct the report from local text. No model tools or command execution. | A valid ranking can be unhelpful. Local fallback handles invalid responses and outages. |
| Untrusted pull requests | Tests request read-only contents access, disable persisted checkout credentials and receive no integration secrets. | Maintainers must review workflow changes before merging. |
| External delivery | Manual main-branch demo only. Slack gets the report and run link. Redirects are disabled. | Slack recipients learn the repository, run and symptom. Leave the webhook unset for private runs. |

## Deployment boundary

The demo executes trusted sample code and the reviewer on the same runner. The reviewer process can read the raw file and both configured integration secrets. Module boundaries are not process isolation. Before using external builds, separate untrusted execution from credentialed delivery, validate the transferred catalog identifier, restrict outbound destinations and pin dependencies. Never grant the reviewer deployment credentials.

## Verification

Run `python3 -m unittest discover -s tests -v`. Provider and Slack tests use mocks. They exercise payload boundaries without contacting external services. They do not certify production isolation or the quality of AI rankings.
