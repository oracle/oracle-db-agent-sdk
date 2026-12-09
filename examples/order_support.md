# Explain an order using database data

Give the workflow an order ID. Oracle Database calls `ORDER_SERVICE.GET_STATUS`
to read the shipped and backordered quantities, then passes the status text to
the model for a customer reply. Python submits both steps with one
call to `execute()`. [Python example](sequential_order_support.py)

## Set up the sample orders

Use the Python environment from the README quickstart. If you installed from PyPI,
get the example files first.

```sh
git clone https://github.com/oracle/oracle-db-agent-sdk.git
cd oracle-db-agent-sdk
```

Run the following commands from the repository root.
Use a demo schema that can run Agent Engine workflows, has the `CREATE TABLE`
and `CREATE PROCEDURE` privileges, and has tablespace quota. The setup creates
`SDK_DEMO_ORDERS` and `ORDER_SERVICE` in that schema. Choose a schema where
both names are available.

Set your demo schema username and connection string. Run the
setup once with SQL*Plus and enter the database password when prompted.

```sh
export DB_USER='your_demo_user'
export DB_DSN='your_host:1521/your_service'
sqlplus -L "$DB_USER@$DB_DSN" @examples/order_support_setup.sql
```

The setup inserts these rows. [Setup SQL](order_support_setup.sql)

| Order ID | Items shipped | Items on backorder |
| --- | ---: | ---: |
| ORDER-100 | 2 | 0 |
| ORDER-101 | 1 | 1 |

## Run the workflow

Configure the model and database connection as described in the
[examples guide](README.md#configuration). Run both lookups from the repository root:

```sh
python -m examples.run order-support --order-id ORDER-100
python -m examples.run order-support --order-id ORDER-101
```

Compare the replies with the rows above. For `ORDER-100`, a typical response is

```json
{"answer": "Both of your items have shipped."}
```

For `ORDER-101`, the change in the stored quantities should produce a reply like

```json
{"answer": "One of your items has shipped, and the other is on backorder."}
```

The exact wording can vary between runs.

## Clean up

To remove the two objects you created for this walkthrough, run the following
in the same demo schema.

```sql
drop package order_service;
drop table sdk_demo_orders;
```
