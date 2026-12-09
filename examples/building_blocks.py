##
## Copyright (c) 2026 Oracle and/or its affiliates.
## Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
##

"""Define a standalone calculator agent that calls a PL/SQL tool.

Use orchestrator() with agent_tool() when a coordinator needs to call sub-agents.

See examples/README.md to run the calculator against the database.
"""

from collections.abc import Mapping

import oracledb

from examples.settings import example_model
from oracle_db_agent_sdk import (
    JSONValue,
    agent,
    execute,
    llm_config,
    llm_node,
    plsql_tool,
    tool_node,
)

database_llm = llm_config(
    provider="openai",
    model_id="gpt-5.4",
    url="https://api.openai.com/v1/chat/completions",
    credential_name="OPENAI_CREDENTIAL",
)

add_numbers = plsql_tool(
    name="add_numbers",
    description="Add two numbers and return their sum.",
    package="MATH_PACKAGE",
    procedure="ADD_NUMBERS",
    inputs={"left": "number", "right": "number"},
    outputs={"sum": "number"},
)

add_step = tool_node(
    name="add",
    tool=add_numbers,
)

summarize_step = llm_node(
    name="summarize",
    llm=database_llm,
    prompt="Explain the calculation result {{sum}}.",
    inputs={"sum": "number"},
    outputs={"answer": "string"},
)


def build_calculator(model):
    """Build the calculator with the selected database model configuration."""
    return agent(
        name="calculator",
        description="Perform calculations using database tools.",
        llm=model,
        instruction="Use add_numbers to add {{left}} and {{right}}.",
        tools=[add_numbers],
        inputs={"left": "number", "right": "number"},
        outputs={"sum": "number"},
    )


calculator = build_calculator(database_llm)


def run_calculator(connection: oracledb.Connection, inputs: Mapping[str, JSONValue]) -> JSONValue:
    """Run the calculator in the schema containing MATH_PACKAGE."""
    return execute(connection=connection, workflow=build_calculator(example_model()), inputs=inputs)
