#------------------------------------------------------------------------------
#  Name: opsUpdateUtil.py
#
#  Purpose:  Metadata framework update functions 
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-12-27    Updated for PostgreSQL
#  Y.Tawk    2023-03-21    Add updateSouceViewIncremental
#  A.White   2024-02-08    Change updateProcessLog cast to BIGINT for row count fields
#------------------------------------------------------------------------------
#   $Id: opsUpdateUtil.py 1525 2023-01-11 00:48:08Z pclc0\capalmer $: $Revision: 1525 $
import os
import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2

def updateSouceViewIncremental(MetaEngine, source_code, last_pull_date):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if source_code is None:
            print("source_code argument is required")
            exit(InvalidArgsCode)
        if last_pull_date is None:
            print("last_pull_date argument is required")
            exit(InvalidArgsCode)

        source_code = str(source_code)
        last_pull_date = str(last_pull_date)

        #requires the filename_pattern in DATA_OBJECT to contain a SQL wildcard
        sqlQuery = 'UPDATE SOURCE_VIEW_INCREMENTAL '
        sqlQuery += 'SET last_pull_date = COALESCE (:last_pull_date, last_pull_date)'
        sqlQuery += ' WHERE source_code = :source_code;'
        print ('|| Update Query : ' + str(sqlQuery))
        sqlQuery = text(sqlQuery)

        resultObject = MetaEngine.execute(sqlQuery, 
            last_pull_date=last_pull_date, source_code=source_code)

        returnCode = resultObject.rowcount
        return returnCode

    except Exception as e:
        errorStr = 'ERROR (updateDataFile): ' + str(e)
        print(errorStr)
        raise

def updateDataFile(MetaEngine, file_id, object_id=None, file_pattern=None, file_received_date=None, file_status=None, 
    file_byte_size=None, filename=None, expected_row_count=None, row_count=None, 
    fm_file_id=None, fm_good_record_count=None, fm_error_record_count=None, stg_good_record_count=None, file_path=None):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if file_id is None:
            print("file_id argument is required")
            exit(InvalidArgsCode)

        file_id = int(file_id)
        object_id = int(object_id) if object_id is not None else None
        file_received_date = str(file_received_date) if file_received_date is not None else None
        file_status = str(file_status) if file_status is not None else None
        file_byte_size = str(file_byte_size) if file_byte_size is not None else None
        filename = str(filename) if filename is not None else None
        expected_row_count = int(expected_row_count) if expected_row_count is not None else None
        row_count = int(row_count) if row_count is not None else None
        fm_file_id = int(fm_file_id) if fm_file_id is not None else None
        fm_good_record_count = int(fm_good_record_count) if fm_good_record_count is not None else None
        fm_error_record_count = int(fm_error_record_count) if fm_error_record_count is not None else None
        stg_good_record_count = int(stg_good_record_count) if stg_good_record_count is not None else None
        file_path = str(file_path) if file_path is not None else None

        #requires the filename_pattern in DATA_OBJECT to contain a SQL wildcard
        sqlQuery = 'UPDATE DATA_FILE '
        sqlQuery += 'SET object_id = COALESCE(:object_id, object_id), '
        sqlQuery += ' file_pattern = COALESCE(:file_pattern, file_pattern), '
        sqlQuery += ' file_received_date = COALESCE(:file_received_date, file_received_date), '
        sqlQuery += ' file_status = COALESCE(:file_status, file_status), '
        sqlQuery += ' file_byte_size = COALESCE(:file_byte_size, file_byte_size), '
        sqlQuery += ' filename = COALESCE(:filename, filename), '
        sqlQuery += ' expected_row_count = COALESCE(:expected_row_count, expected_row_count), '
        sqlQuery += ' row_count = COALESCE(:row_count, row_count), '
        sqlQuery += ' fm_file_id = COALESCE(:fm_file_id, fm_file_id), '
        sqlQuery += ' fm_good_record_count = COALESCE(:fm_good_record_count, fm_good_record_count), '
        sqlQuery += ' fm_error_record_count = COALESCE(:fm_error_record_count, fm_error_record_count), '
        sqlQuery += ' stg_good_record_count = COALESCE(:stg_good_record_count, stg_good_record_count), '
        sqlQuery += ' file_path = COALESCE(:file_path, file_path), '
        sqlQuery += ' modified_date = now(), modified_by = user'
        sqlQuery += ' WHERE file_id = :file_id;'
        sqlQuery = text(sqlQuery)

        resultObject = MetaEngine.execute(sqlQuery, 
            object_id=object_id, file_pattern=file_pattern,  
            file_received_date=file_received_date, file_status=file_status,
            file_byte_size=file_byte_size, filename=filename, expected_row_count=expected_row_count, 
            row_count=row_count, fm_file_id=fm_file_id, 
            fm_good_record_count=fm_good_record_count, fm_error_record_count=fm_error_record_count, 
            stg_good_record_count=stg_good_record_count, file_path=file_path, file_id=file_id)

        returnCode = resultObject.rowcount
        return returnCode

    except Exception as e:
        errorStr = 'ERROR (updateDataFile): ' + str(e)
        print(errorStr)
        raise

def updateProcessLog(MetaEngine, process_log_id, process_id=None, source_id=None, target_id=None, src_file_id=None, 
    tgt_file_id=None, process_execute_id=None, end_time=None, inserted_rows=None, updated_rows=None, 
    deleted_rows=None, error_row_count=None, status=None, status_message=None, batch_id=None):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if process_log_id is None:
            print("process_log_id argument is required")
            exit(InvalidArgsCode)

        process_log_id = str(process_log_id) if process_log_id is not None else None
        process_id = str(process_id) if process_id is not None else None
        source_id = str(source_id) if source_id is not None else None
        target_id = str(target_id) if target_id is not None else None
        src_file_id = str(src_file_id) if src_file_id is not None else None
        tgt_file_id = str(tgt_file_id) if tgt_file_id is not None else None
        process_execute_id = str(process_execute_id) if process_execute_id is not None else None
        end_time = str(end_time) if end_time is not None else None
        inserted_rows = str(inserted_rows) if inserted_rows is not None else None
        updated_rows = str(updated_rows) if updated_rows is not None else None
        deleted_rows = str(deleted_rows) if deleted_rows is not None else None
        error_row_count = str(error_row_count) if error_row_count is not None else None
        status = str(status) if status is not None else None
        status_message = str(status_message) if status_message is not None else None
        batch_id = str(batch_id) if batch_id is not None else None

        #requires the filename_pattern in DATA_OBJECT to contain a SQL wildcard
        sqlQuery = 'UPDATE PROCESS_LOG '
        sqlQuery += 'SET process_id = COALESCE(CAST(:process_id AS INTEGER), process_id), '
        sqlQuery += 'source_id = COALESCE(CAST(:source_id AS INTEGER), source_id ), '
        sqlQuery += 'target_id = COALESCE(CAST(:target_id AS INTEGER), target_id), '
        sqlQuery += 'src_file_id = COALESCE(CAST(:src_file_id AS INTEGER), src_file_id), '
        sqlQuery += 'tgt_file_id = COALESCE(CAST(:tgt_file_id AS INTEGER), tgt_file_id), '
        sqlQuery += 'process_execute_id=COALESCE(CAST(:process_execute_id AS INTEGER), process_execute_id), '
        sqlQuery += 'end_time = COALESCE(:end_time, now()), '
        sqlQuery += 'inserted_rows = COALESCE(CAST(:inserted_rows AS BIGINT), inserted_rows), '
        sqlQuery += 'updated_rows = COALESCE(CAST(:updated_rows AS BIGINT), updated_rows), '
        sqlQuery += 'deleted_rows = COALESCE(CAST(:deleted_rows AS BIGINT), deleted_rows), '
        sqlQuery += 'error_row_count = COALESCE(CAST(:error_row_count AS INTEGER), error_row_count), '
        sqlQuery += 'status = COALESCE(:status, status), '
        sqlQuery += 'status_message = COALESCE(:status_message, status_message), '
        sqlQuery += 'batch_id = COALESCE(CAST(:batch_id AS INTEGER), batch_id), '
        sqlQuery += 'modified_date = now(), modified_by = user '
        sqlQuery += ' WHERE process_log_id = :process_log_id;'
        sqlQuery = text(sqlQuery)

        resultObject = MetaEngine.execute(sqlQuery, 
            process_id=process_id, 
            source_id=source_id, target_id=target_id, 
            src_file_id=src_file_id, tgt_file_id=tgt_file_id, 
            process_execute_id=process_execute_id, end_time=end_time, inserted_rows=inserted_rows, 
            updated_rows=updated_rows, deleted_rows=deleted_rows, error_row_count=error_row_count, 
            status=status, status_message=status_message, batch_id=batch_id,process_log_id=process_log_id)

        returnCode = resultObject.rowcount
        return returnCode

    except Exception as e:
        errorStr = 'ERROR (updateProcessLog): ' + str(e)
        print(errorStr)
        raise

def updateBatch(MetaEngine, batch_id, batch_name=None, batch_description=None, 
    batch_type=None, batch_rows=None, batch_status=None, status_message=None):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_id is None:
            print("batch_id argument is required")
            exit(InvalidArgsCode)

        batch_id = str(batch_id) if batch_id is not None else None
        batch_name = str(batch_name) if batch_name is not None else None
        batch_description = str(batch_description) if batch_description is not None else None
        batch_type = str(batch_type) if batch_type is not None else None
        batch_rows = str(batch_rows) if batch_rows is not None else None
        batch_status = str(batch_status) if batch_status is not None else None
        status_message = str(status_message) if status_message is not None else None

        #requires the filename_pattern in DATA_OBJECT to contain a SQL wildcard
        sqlQuery = 'UPDATE BATCH '
        sqlQuery += 'SET batch_name = COALESCE(:batch_name, batch_name), '
        sqlQuery += ' batch_description = COALESCE(:batch_name, batch_description), '
        sqlQuery += ' batch_type = COALESCE(:batch_type, batch_type), '
        sqlQuery += ' batch_rows = COALESCE(CAST(:batch_rows as INTEGER), batch_rows), '
        sqlQuery += ' batch_status = COALESCE(:batch_status, batch_status), '
        sqlQuery += ' status_message = COALESCE(:status_message, status_message), '
        sqlQuery += ' end_time = now(), modified_date = now(), modified_by = user'
        sqlQuery += ' WHERE batch_id = :batch_id;'
        sqlQuery = text(sqlQuery)

        resultObject = MetaEngine.execute(sqlQuery, 
            batch_name=batch_name, batch_description=batch_description, 
            batch_type=batch_type, batch_rows=batch_rows, batch_status=batch_status, 
            status_message=status_message, batch_id=batch_id)

        returnCode = resultObject.rowcount
        return returnCode

    except Exception as e:
        errorStr = 'ERROR (updateBatch): ' + str(e)
        print(errorStr)
        raise

def update_extract_data_file(MetaEngine, extract_file_id, extract_id=None, batch_id=None, status=None, record_count=None):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if extract_file_id is None:
            print("extract_file_id argument is required")
            exit(InvalidArgsCode)
        extract_file_id = str(extract_file_id) if extract_file_id is not None else None
        extract_id = str(extract_id) if extract_id is not None else None
        batch_id = str(batch_id) if batch_id is not None else None
        status = str(status) if status is not None else None
        record_count = str(record_count) if record_count is not None else None

        sqlQuery = 'UPDATE EXTRACT_DATA_FILE SET '
        sqlQuery += 'extract_id = COALESCE(:extract_id, extract_id), '
        sqlQuery += ' batch_id = COALESCE(:batch_id, batch_id), '
        sqlQuery += ' file_status = COALESCE(:status, file_status), '
        sqlQuery += ' record_count = COALESCE(CAST(:record_count as INTEGER), record_count), '
        sqlQuery += ' modified_date = now(), modified_by = user'
        sqlQuery += ' WHERE extract_file_id = :extract_file_id;'

        sqlQuery = text(sqlQuery)

        resultObject = MetaEngine.execute(sqlQuery, extract_file_id=extract_file_id, extract_id=extract_id, batch_id=batch_id, status=status,
                    record_count=record_count)

        returnCode = resultObject.rowcount
        return returnCode

    except Exception as e:
        errorStr = 'ERROR (update_extract_config): ' + str(e)
        print(errorStr)
        raise

