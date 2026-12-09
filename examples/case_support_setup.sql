-- Copyright (c) 2026 Oracle and/or its affiliates.
-- Licensed under the Universal Permissive License v 1.0 as shown at https://oss.oracle.com/licenses/upl/

whenever oserror exit failure rollback
whenever sqlerror exit failure rollback

create package case_service authid current_user as
    procedure get_status(case_id in varchar2, status out varchar2);
end case_service;
/
create package body case_service as
    procedure get_status(case_id in varchar2, status out varchar2) is
    begin
        status := case case_id when 'CASE-100' then 'Awaiting customer confirmation'
                               else 'Case not found' end;
    end;
end case_service;
/
declare
    actual varchar2(200);
begin
    case_service.get_status('CASE-100', actual);
    if actual is null or actual <> 'Awaiting customer confirmation' then
        raise_application_error(-20001, 'Unexpected demo case status');
    end if;
end;
/
exit success
