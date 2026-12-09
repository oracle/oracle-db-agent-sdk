-- Copyright (c) 2026 Oracle and/or its affiliates.
-- Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/

whenever oserror exit failure rollback
whenever sqlerror exit failure rollback

create package math_package authid current_user as
    procedure add_numbers(left in number, right in number, sum out number);
end math_package;
/
create package body math_package as
    procedure add_numbers(left in number, right in number, sum out number) is
    begin
        sum := left + right;
    end;
end math_package;
/
declare
    actual number;
begin
    math_package.add_numbers(2, 3, actual);
    if actual is null or actual <> 5 then
        raise_application_error(-20001, 'Unexpected demo sum');
    end if;
end;
/
exit success
