##
## Copyright (c) 2026 Oracle and/or its affiliates.
## Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
##

"""Run one SDK example. Use python -m examples.run --help to list the examples."""

import argparse
import getpass
import json
import os

import oracledb

from examples.building_blocks import run_calculator
from examples.loop_document_review import run_document_review
from examples.orchestrator_case_support import run_case_support
from examples.parallel_claim_review import run_claim_reviews
from examples.routing_support_ticket import run_support_ticket
from examples.sequential_order_support import run_order_support
from examples.settings import example_model, required_setting
from oracle_db_agent_sdk import BuildingBlockError

EXAMPLES = {
    "order-support": (run_order_support, {"order_id": "ORDER-100"}),
    "case-support": (run_case_support, {"case_id": "CASE-100"}),
    "calculator": (run_calculator, {"left": 2, "right": 3}),
    "claim-review": (
        run_claim_reviews,
        {
            "claim_id": "CLAIM-100",
            "medical_notes": "Synthetic record of one outpatient visit.",
            "policy_number": "POLICY-100",
            "policy_excerpt": (
                "This policy covers one outpatient consultation per visit. "
                "Follow-up visits require a referral."
            ),
            "transaction_history": "One consultation charge.",
        },
    ),
    "ticket-routing": (
        run_support_ticket,
        {"customer_id": "CUSTOMER-100", "ticket_text": "Please explain a charge on my invoice."},
    ),
    "document-review": (
        run_document_review,
        {"task": "Write a polite one-sentence request.", "draft": "call support", "done": "N"},
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="example", required=True)
    for name in EXAMPLES:
        command = commands.add_parser(name)
        if name == "order-support":
            command.add_argument("--order-id", help="Order number from the demo table")
    args = parser.parse_args()
    run, inputs = EXAMPLES[args.example]
    if args.example == "order-support" and args.order_id:
        inputs = {"order_id": args.order_id}
    try:
        user = required_setting("DB_USER")
        dsn = required_setting("DB_DSN")
        example_model()
    except (ValueError, BuildingBlockError) as exc:
        parser.error(str(exc))
    if os.environ.get("DB_CLIENT_LIB_DIR"):
        oracledb.init_oracle_client(lib_dir=os.environ["DB_CLIENT_LIB_DIR"])
    password = os.environ.get("DB_PASSWORD") or getpass.getpass("Database password: ")
    with oracledb.connect(user=user, password=password, dsn=dsn) as connection:
        result = run(connection=connection, inputs=inputs)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
