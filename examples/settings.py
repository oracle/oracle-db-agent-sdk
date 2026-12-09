##
## Copyright (c) 2026 Oracle and/or its affiliates.
## Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
##

"""Configuration shared by the runnable examples."""

import os

from oracle_db_agent_sdk import llm_config


def required_setting(name: str) -> str:
    value = os.environ.get(name)
    if not value or not value.strip():
        raise ValueError(f"Set {name} before running the example (see examples/README.md).")
    return value


def example_model():
    """Configure a credential-backed or local model reachable from the database."""
    host = os.environ.get("LLM_HOST", "").strip() or None
    credential = os.environ.get("LLM_CREDENTIAL", "").strip() or None
    if host and credential:
        raise ValueError("Set only one of LLM_HOST and LLM_CREDENTIAL.")
    if not host and not credential:
        raise ValueError(
            "Set LLM_CREDENTIAL, or set LLM_HOST=local for a credential-free endpoint."
        )
    return llm_config(
        provider=required_setting("LLM_PROVIDER"),
        model_id=required_setting("LLM_MODEL"),
        url=required_setting("LLM_URL"),
        host=host,
        credential_name=credential,
    )
