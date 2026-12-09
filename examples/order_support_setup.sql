--
-- Copyright (c) 2026 Oracle and/or its affiliates.
-- Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/
--

whenever oserror exit failure rollback
whenever sqlerror exit failure rollback
set serveroutput on

create table sdk_demo_orders (
    order_number    varchar2(30) primary key,
    shipped_qty     number(5) not null,
    backordered_qty number(5) not null
);

insert into sdk_demo_orders values ('ORDER-100', 2, 0);
insert into sdk_demo_orders values ('ORDER-101', 1, 1);

create package order_service authid current_user as
    procedure get_status(order_id in varchar2, order_status out varchar2);
end order_service;
/

create package body order_service as
    procedure get_status(order_id in varchar2, order_status out varchar2) is
    begin
        select 'Items shipped: ' || shipped_qty || '. Items on backorder: ' || backordered_qty || '.'
          into order_status
          from sdk_demo_orders
         where order_number = order_id;
    exception
        when no_data_found then
            order_status := 'No order was found for the supplied order ID.';
    end get_status;
end order_service;
/

-- Check that the package compiles and the lookup reads the sample data.
declare
    status_text varchar2(200);
begin
    order_service.get_status('ORDER-100', status_text);
    dbms_output.put_line(status_text);
end;
/
exit success
