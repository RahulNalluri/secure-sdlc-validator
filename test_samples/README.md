# Test ZIP Files

These archives contain intentionally simple source code for testing Secure SDLC Validator.

## secure-project.zip

Expected result: **Passed**, usually 100/100.

- Secrets are loaded from environment variables.
- No unsafe runtime functions are used.
- Dependencies satisfy the local baseline.

## warning-project.zip

Expected result: **Warning**.

- Debug mode is enabled.
- A TODO comment remains.
- Flask and Requests are below the local dependency baseline.

## failed-project.zip

Expected result: **Failed**.

- Dummy password and API key literals are embedded in source.
- `eval()` is used.
- A subprocess runs with `shell=True`.
- Debug mode is enabled.
- Old dependencies are pinned.

All credentials in these fixtures are fake and exist only to trigger scanner rules.
