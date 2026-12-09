##
## Copyright (c) 2026 Oracle and/or its affiliates.
## Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
##

"""Demonstrate three independent claim-review branches in one workflow.

See examples/README.md for configuration and the command to run this workflow.
"""

from __future__ import annotations

from collections.abc import Mapping

import oracledb

from examples.settings import example_model
from oracle_db_agent_sdk import JSONValue, execute, llm_node, parallel


def run_claim_reviews(
    connection: oracledb.Connection,
    inputs: Mapping[str, JSONValue],
) -> JSONValue:
    """Run medical, policy, and fraud review branches.

    Args:
        connection: Open, caller-owned connection with database agent access.
        inputs: String values for ``claim_id``, ``medical_notes``,
            ``policy_number``, ``policy_excerpt``, and ``transaction_history``.

    Returns:
        The decoded database JSON response. The workflow declares distinct
        ``medical_result``, ``policy_result``, and ``fraud_result`` outputs.

    Raises:
        OracleDBAgentsError: SDK construction, serialization, or execution fails.

    This example illustrates composition, not validated medical, insurance, or
    fraud decision-making. It leaves connection and transaction control to the
    caller and does not guarantee a particular concurrency level or speedup.
    """
    review_llm = example_model()
    medical_review = llm_node(
        name="medical_review",
        llm=review_llm,
        prompt="Review the medical notes for claim {{claim_id}}: {{medical_notes}}",
        inputs={"claim_id": "string", "medical_notes": "string"},
        outputs={"medical_result": "string"},
    )
    policy_review = llm_node(
        name="policy_review",
        llm=review_llm,
        prompt=(
            "Review policy {{policy_number}} for claim {{claim_id}}.\n"
            "Policy excerpt: {{policy_excerpt}}\nMedical notes: {{medical_notes}}\n"
            "Use only these facts. In two sentences identify the applicable rule "
            "and say what information is missing."
        ),
        inputs={
            "claim_id": "string",
            "policy_number": "string",
            "policy_excerpt": "string",
            "medical_notes": "string",
        },
        outputs={"policy_result": "string"},
    )
    fraud_review = llm_node(
        name="fraud_review",
        llm=review_llm,
        prompt="Review the transaction history: {{transaction_history}}",
        inputs={"transaction_history": "string"},
        outputs={"fraud_result": "string"},
    )
    workflow = parallel(name="claim_review", steps=[medical_review, policy_review, fraud_review])

    return execute(
        connection=connection,
        workflow=workflow,
        inputs=inputs,
    )
