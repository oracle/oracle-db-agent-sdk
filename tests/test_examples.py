##
## Copyright (c) 2026 Oracle and/or its affiliates.
## Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
##

"""Exercise example workflow construction without a database or LLM."""

import importlib.util
from pathlib import Path

import pytest
from pyagentspec import AgentSpecDeserializer
from pyagentspec.flows.flow import Flow
from pyagentspec.flows.nodes import LlmNode, ParallelFlowNode, ToolNode

from examples.run import EXAMPLES as RUNNABLE_EXAMPLES
from oracle_db_agent_sdk._serialization import _serialize_workflow
from oracle_db_agent_sdk._wrappers import Executable

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
EXAMPLE_INPUTS = {
    "building_blocks": {"left": 2, "right": 3},
    "sequential_order_support": {"order_id": "ORDER-100"},
    "parallel_claim_review": RUNNABLE_EXAMPLES["claim-review"][1],
    "routing_support_ticket": {
        "ticket_text": "Review my invoice",
        "customer_id": "example-customer",
    },
    "loop_document_review": {"task": "Polish the draft.", "draft": "call support", "done": "N"},
    "orchestrator_case_support": {"case_id": "CASE-100"},
}


@pytest.mark.parametrize("module_name", EXAMPLE_INPUTS)
def test_example_workflows_construct_and_serialize(module_name, monkeypatch) -> None:
    path = EXAMPLES / f"{module_name}.py"
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "example-model")
    monkeypatch.setenv("LLM_URL", "https://model.example.invalid")
    monkeypatch.delenv("LLM_HOST", raising=False)
    monkeypatch.setenv("LLM_CREDENTIAL", "EXAMPLE_CREDENTIAL")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    connection = object()
    inputs = EXAMPLE_INPUTS.get(path.stem, {})
    result = {"example": "result"}
    graphs = []

    def fake_execute(**kwargs):
        assert kwargs["connection"] is connection
        assert kwargs["inputs"] is inputs
        graph = AgentSpecDeserializer().from_json(_serialize_workflow(kwargs["workflow"]))
        assert {prop.title for prop in graph.inputs} == set(inputs)
        graphs.append(graph)
        return result

    monkeypatch.setattr(module, "execute", fake_execute, raising=False)
    for name, value in vars(module).items():
        if name.startswith("run_"):
            assert value(connection, inputs) is result
        elif isinstance(value, Executable):
            graphs.extend(
                AgentSpecDeserializer().from_json(spec) for spec in [_serialize_workflow(value)]
            )

    assert graphs
    if path.stem == "sequential_order_support":
        lookup = next(node for node in graphs[0].nodes if isinstance(node, ToolNode))
        assert lookup.tool.configuration["procedure_name"] == "GET_STATUS"
        assert lookup.tool.configuration["package_name"] == "ORDER_SERVICE"
    if path.stem == "parallel_claim_review":
        parallel = next(node for node in graphs[0].nodes if isinstance(node, ParallelFlowNode))
        review_nodes = [
            node
            for branch in parallel.subflows
            for node in branch.nodes
            if isinstance(node, LlmNode)
        ]
        assert len(review_nodes) == 3
        assert len({node.llm_config.id for node in review_nodes}) == 1
        policy = next(node for node in review_nodes if node.outputs[0].title == "policy_result")
        assert {"policy_excerpt", "medical_notes"} <= {prop.title for prop in policy.inputs}
        assert "{{policy_excerpt}}" in policy.prompt_template
        assert "{{medical_notes}}" in policy.prompt_template
    if path.stem == "routing_support_ticket":
        assert isinstance(graphs[0], Flow)
        assert {prop.title for prop in graphs[0].inputs} == {"ticket_text", "customer_id"}
        assert "{{customer_id}}" in graphs[0].nodes[1].prompt_template


@pytest.mark.parametrize("extra", [[], ["--order-id", "ORDER-101"]])
@pytest.mark.parametrize(
    ("provider", "host"), [("openai", None), ("openai", "local"), ("ollama", "local")]
)
def test_order_command_uses_config_and_prints_database_result(
    monkeypatch, capsys, extra, provider, host
):
    import json
    from unittest.mock import MagicMock

    from examples import run, sequential_order_support

    for name in ["DB_USER", "DB_DSN", "LLM_URL", "LLM_MODEL"]:
        monkeypatch.setenv(name, "example")
    monkeypatch.setenv("LLM_PROVIDER", provider)
    if host:
        monkeypatch.setenv("LLM_HOST", host)
        monkeypatch.delenv("LLM_CREDENTIAL", raising=False)
    else:
        monkeypatch.delenv("LLM_HOST", raising=False)
        monkeypatch.setenv("LLM_CREDENTIAL", "EXAMPLE_CREDENTIAL")
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    monkeypatch.delenv("DB_CLIENT_LIB_DIR", raising=False)
    connect = MagicMock()
    monkeypatch.setattr(run.oracledb, "connect", connect)
    monkeypatch.setattr(run.getpass, "getpass", lambda _: "test-password")
    execute = MagicMock(return_value={"answer": "Demo reply"})
    monkeypatch.setattr(sequential_order_support, "execute", execute)
    monkeypatch.setattr("sys.argv", ["examples.run", "order-support", *extra])

    run.main()

    connect.assert_called_once_with(user="example", password="test-password", dsn="example")
    execute.assert_called_once()
    args = execute.call_args.kwargs
    assert args["connection"] is connect.return_value.__enter__.return_value
    assert args["inputs"] == {"order_id": "ORDER-101" if extra else "ORDER-100"}
    graph = AgentSpecDeserializer().from_json(_serialize_workflow(args["workflow"]))
    model = next(node.llm_config for node in graph.nodes if isinstance(node, LlmNode))
    assert model.provider == provider
    assert model.host == host
    assert model.credential_name == (None if host else "EXAMPLE_CREDENTIAL")
    connect.return_value.__exit__.assert_called_once()
    assert json.loads(capsys.readouterr().out) == {"answer": "Demo reply"}


@pytest.mark.parametrize(
    ("host", "credential", "message"),
    [(None, None, "Set LLM_CREDENTIAL"), ("local", "EXAMPLE_CREDENTIAL", "Set only one")],
)
def test_runner_rejects_invalid_auth_before_connect(monkeypatch, capsys, host, credential, message):
    from unittest.mock import Mock

    from examples import run

    for name in ("DB_USER", "DB_DSN", "LLM_PROVIDER", "LLM_MODEL", "LLM_URL"):
        monkeypatch.setenv(name, "example")
    for name, value in (("LLM_HOST", host), ("LLM_CREDENTIAL", credential)):
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)
    monkeypatch.setattr("sys.argv", ["examples.run", "order-support"])
    connect = Mock()
    monkeypatch.setattr(run.oracledb, "connect", connect)

    with pytest.raises(SystemExit) as error:
        run.main()

    assert error.value.code == 2
    assert message in capsys.readouterr().err
    connect.assert_not_called()
