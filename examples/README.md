# Run the SDK examples

Use a clone of this repository and run the commands below from its root. In a
Python 3.10–3.14 virtual environment, install the SDK with `python -m pip install .`.

## Configuration

Use a demo schema that can run Agent Engine workflows. The database must be able
to reach the selected model endpoint. Set the connection and model details once
in your shell. For example, with OpenAI and an existing database credential:

```sh
export DB_USER='your_demo_user'
export DB_DSN='your_host:1521/your_service'
export LLM_PROVIDER='openai'
export LLM_MODEL='gpt-5.4'
export LLM_URL='https://api.openai.com/v1/chat/completions'
export LLM_CREDENTIAL='OPENAI_CREDENTIAL'
```

The runner prompts for the database password. For unattended runs, supply
`DB_PASSWORD` through your environment's secret manager. `LLM_CREDENTIAL` is
the name of the database-managed credential for an authenticated endpoint.

For a credential-free OpenAI-compatible or Ollama endpoint, set `LLM_HOST=local`
and unset `LLM_CREDENTIAL`. For example, keep the database settings above and set
the model details for your OpenAI-compatible server:

```sh
export LLM_HOST='local'
unset LLM_CREDENTIAL
export LLM_PROVIDER='openai'
export LLM_MODEL='your-model-id'
export LLM_URL='http://your-model-host:8000/v1/chat/completions'
```

Use a URL reachable from the database. When switching back to a credential-backed
endpoint, unset `LLM_HOST` and set `LLM_CREDENTIAL` to the database credential name.

## Run a workflow

Each command opens a connection, submits the example with sample inputs, and
prints the database response as JSON. Run the setup listed for your example
once in the same demo schema, using SQL*Plus from the repository root.
The model's wording can vary.

| Example | Pattern | One-time setup | Run | What to look for |
| --- | --- | --- | --- | --- |
| Order support | `sequential` — pass the order lookup result to the explanation step | `sqlplus -L "$DB_USER@$DB_DSN" @examples/order_support_setup.sql` | `python -m examples.run order-support --order-id ORDER-100` | A reply explaining that both items shipped. Try `ORDER-101` for a partial shipment. |
| Case support | `orchestrator` — let a coordinator call a lookup tool and consult a specialist | `sqlplus -L "$DB_USER@$DB_DSN" @examples/case_support_setup.sql` | `python -m examples.run case-support` | A resolution based on the case awaiting customer confirmation. |
| Calculator | `agent` — give one model a PL/SQL tool it can call | `sqlplus -L "$DB_USER@$DB_DSN" @examples/calculator_setup.sql` | `python -m examples.run calculator` | The sum of 2 and 3. |
| Claim review | `parallel` — run independent reviews and collect their results | No setup SQL. Database worker sessions must be able to reach the model endpoint. | `python -m examples.run claim-review` | Medical, policy, and fraud review fields for a synthetic claim. The policy review should flag that the notes do not say whether this was a follow-up visit. |
| Ticket routing | `routing` — classify the ticket and run the matching branch | No setup SQL | `python -m examples.run ticket-routing` | A resolution for a sample billing question. |
| Document review | `loop` — revise the draft until it is ready or the iteration limit is reached | No setup SQL | `python -m examples.run document-review` | A revised draft and completion flag. |

The three setup scripts require `CREATE PROCEDURE`. Order support also needs
`CREATE TABLE` and tablespace quota. Use a schema where the object names below
are available. See the [order-support walkthrough](order_support.md) for the
sample rows and expected replies.

## Clean up

In the demo schema, drop only the objects created by the examples you ran:

```sql
-- Order support
drop package order_service;
drop table sdk_demo_orders;

-- Case support
drop package case_service;

-- Calculator
drop package math_package;
```
