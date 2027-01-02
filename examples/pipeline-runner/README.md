# pipeline-runner: a Function that starts a run with its own steps (Python)

A **Python** pair of Functions (funcd ADR-0381), the sibling of funcd-typescript's `examples/pipeline-runner`.
`pypipelines` turns a list of operations, which a user chose, into the steps of a run and starts it. No Workflow is
declared: the run carries its steps. `pytransform` is the Function that each step calls.

```
{"id":"7","text":" funcd ","operations":["trim","upper"]} ──▶ pypipelines ──▶ context.workflow.start
                                   the run pytext-7: 1-trim ──▶ 2-upper, each a call of pytransform
```

```
src/pipelines.py             # the handler that starts the run, with its input and output types
src/transform.py             # the handler that the steps call
tests/test_handlers.py       # the author's unit tests, with no platform
pipelines.yaml               # the Function resource; its bindings.links names pytransform, all that a step may call
transform.yaml               # the Function resource of pytransform
pypipelines.contract.yaml    # each artifact's runtime and I/O contract (funcd ADR-0247)
pytransform.contract.yaml
pyproject.toml               # uv project; depends on funcd-shim for the types
```

funcd checks the steps in the call that starts the run, so a mistake in them raises a `WorkflowError` whose
`problem["detail"]` names the step. The run's name comes from the event's `id`, so an event that funcd delivers twice
starts one run.

## Develop

```bash
uv sync            # create the venv with funcd-shim and the dev tools
uv run mypy        # strict typecheck against funcd_shim's FunctionContext
uv run ruff check  # lint
uv run pytest      # the handlers' unit tests
```

## Run it

Neither Function needs a third-party package, so each is pushed as one file, named after the Function, beside its
contract file. Point each `image` at the reference that its push prints, apply `transform.yaml` first, since
`pypipelines` links to it, and call `pypipelines` on funcd's data plane:

```bash
mkdir -p dist && cp py*.contract.yaml dist/
cp src/transform.py dist/pytransform.py && cp src/pipelines.py dist/pypipelines.py
funcdctl push dist/pytransform.py "oci-layout://$PWD/registry:pytransform"
funcdctl push dist/pypipelines.py "oci-layout://$PWD/registry:pypipelines"
funcdctl apply -f transform.yaml
funcdctl apply -f pipelines.yaml
curl -s -X POST -H 'content-type: application/json' -d '{"id":"7","text":" funcd ","operations":["trim","upper"]}' http://127.0.0.1:8081/function/pypipelines
# → {"run":"pytext-7","phase":"Pending"}
funcdctl workflow describe pytext-7
```
