#------------------------------------------------------------------------------
#  Name:  opsInsertUtil.py
#
#  Purpose: Metadata insert functions
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-12-23    Updated to be in synch with SQL Server version
#------------------------------------------------------------------------------
#   $Id: opsInsertUtil.py 1525 2023-01-11 00:48:08Z pclc0\capalmer $: $Revision: 1525 $
import os
import pandas as pd
from sqlalchemy import text

import opsLookupUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2

def getInsertId(MetaEngine):
    try:
        #TODO: I believe this is 
        #       SCOPE_IDENTITY() in MSSQL-Server
        #       LAST_INSERT_ID() in MySQL
        #       lastval() in PostgreSQL     
        sqlQuery = 'SELECT lastval() as LAST_INSERT_ID;'
        sqlQuery = text(sqlQuery)
        resultSet = MetaEngine.execute(sqlQuery).fetchone()

        if resultSet is not None:
            myId = str(resultSet[0])
        else:
            myId = None

        return myId

    except Exception as e:
        errorStr = 'ERROR (getInsertId): ' + str(e)
        print(errorStr)
        raise

def insertDataFile(MetaEngine, filename, object_id=None, file_pattern=None, file_date=None,
    file_received_date=None, file_status=None, file_byte_size=None,
    expected_row_count=None, row_count=None,
    file_path=None, fm_file_id=None, fm_good_record_count=None,
    fm_error_record_count=None,stg_good_record_count=None):
    try:

        filename = str(filename) if filename is not None else None
        object_id = str(object_id) if object_id is not None else None
        file_pattern = str(file_pattern) if file_pattern is not None else None
        file_date = str(file_date) if file_date is not None else None
        file_received_date = str(file_received_date) if file_received_date is not None else None
        file_status = str(file_status) if file_status is not None else None
        file_byte_size = str(file_byte_size) if file_byte_size is not None else None
        expected_row_count = str(expected_row_count) if expected_row_count is not None else None
        row_count = str(row_count) if row_count is not None else None
        file_path = str(file_path) if file_path is not None else None
        fm_file_id = str(fm_file_id) if fm_file_id is not None else None
        fm_good_record_count = str(fm_good_record_count) if fm_good_record_count is not None else None
        fm_error_record_count = str(fm_error_record_count) if fm_error_record_count is not None else None
        stg_good_record_count = str(stg_good_record_count) if stg_good_record_count is not None else None
        
        print("\"insertDataFile-filename\": \"" + str(filename) + "\",")
        if MetaEngine is None:
            print("\"insertDataFile-ERROR\": \"" + "MetaEngine argument is required" + "\",")
            exit(InvalidArgsCode)
        if filename is None:
            print("\"insertDataFile-ERROR\": \"" + "filename argument is required" + "\",")
            exit(InvalidArgsCode)

        print("\"insertDataFile-MSG\": \"" + "....search for file id by filename" + str(filename) + "\",")
        file_id = opsLookupUtil.getFileIdByFilename(MetaEngine, filename)
        if file_id is not None and file_id != "" and file_id != "None":
            print("\"insertDataFile-MSG\": \"" + "File Exists: file_id is:" + str(file_id) + "\",")
            return file_id

        print("\"insertDataFile-MSG\": \"" + "....begin  getDataObjectRecordByFilename" + str(filename) + "\",")
        dataObjectInfo = opsLookupUtil.getDataObjectRecordByFilename(MetaEngine, filename)
        print("\"insertDataFile-MSG\": \"" + "....end  getDataObjectRecordByFilename " + str(dataObjectInfo.object_id[0]) + "\",")

        if object_id is None:
            object_id = dataObjectInfo.object_id[0]

        if file_pattern is None:
            file_pattern = dataObjectInfo.filename_pattern[0]

        if file_status is None:
            file_status = 'RECEIVED'

        print("\"insertDataFile-object_id\": \"" + str(object_id) + "\",")

        sqlQuery = """
        INSERT INTO DATA_FILE (
            object_id, file_pattern, file_date, file_received_date, 
            file_status, file_byte_size, filename, expected_row_count, row_count, fm_file_id, 
            fm_good_record_count, fm_error_record_count, stg_good_record_count, 
            file_path, created_by, modified_by) 
        VALUES ( 
            :object_id, :file_pattern, :file_date, COALESCE(:file_received_date, now()), 
            :file_status, :file_byte_size, :filename, :expected_row_count, :row_count, :fm_file_id, 
            :fm_good_record_count, :fm_error_record_count, :stg_good_record_count, 
            :file_path, user,user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, 
            object_id=object_id, file_pattern=file_pattern, file_date=file_date, 
            file_received_date=file_received_date, file_status=file_status,
            file_byte_size=file_byte_size, filename=filename, expected_row_count=expected_row_count, 
            row_count=row_count, fm_file_id=fm_file_id, 
            fm_good_record_count=fm_good_record_count, fm_error_record_count=fm_error_record_count, 
            stg_good_record_count=stg_good_record_count, file_path=file_path)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertDataFile): ' + str(e)
        print(errorStr)
        raise

def insertBatchDataFile(MetaEngine, batch_id, file_id):
    try:

        if MetaEngine is None:
            print("\"insertBatchDataFile-ERROR\": \"" + "MetaEngine argument is required" + "\",")
            exit(InvalidArgsCode)
        if batch_id is None:
            print("\"insertBatchDataFile-ERROR\": \"" + "batch_id argument is required" + "\",")
            exit(InvalidArgsCode)
        if file_id is None:
            print("\"insertBatchDataFile-ERROR\": \"" + "file_id argument is required" + "\",")
            exit(InvalidArgsCode)

        batch_id = str(batch_id) if batch_id is not None else None
        file_id = str(file_id) if file_id is not None else None

        file_name = opsLookupUtil.getFileNameByFileId(MetaEngine, file_id)
        batch_name = opsLookupUtil.getBatchNameByBatchId(MetaEngine, batch_id)

        if file_name is None or batch_name is None:
            print("\"insertBatchDataFile-ERROR\": \"" + "Batch ID or File ID parameter(s) provided are invalid" + "\",")
            print("\"insertBatchDataFile-ERROR\": \"" + "file_name set to: "+ str(file_name) + "\",")
            print("\"insertBatchDataFile-ERROR\": \"" + "batch_name set to: "+ str(batch_name) + "\",")
            exit(errorCode)

        checkExists = opsLookupUtil.getBatchDataFileRecordByBatchFile(MetaEngine, batch_id, file_id)

        if checkExists.shape[0] != 0:
            myId = checkExists.batch_data_object_id[0]
            return myId

        sqlQuery = """
        INSERT INTO BATCH_DATA_FILE (
            batch_id, file_id, created_by, modified_by) 
        VALUES (
            :batch_id, :file_id,user,user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, batch_id=batch_id, file_id=file_id) 

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertBatchDataFile): ' + str(e)
        print(errorStr)
        raise

def insertProcess(MetaEngine, process_name, parent_process_id=None, process_folder=None, 
    process_qualifier=None, process_type=None, process_group=None, process_text=None, process_path=None):
    try:

        if MetaEngine is None:
            print("\"insertProcess-ERROR\": \"" + "MetaEngine argument is required" + "\",")
            exit(InvalidArgsCode)
        if process_name is None:
            print("\"insertProcess-ERROR\": \"" + "process_name argument is required" + "\",")
            exit(InvalidArgsCode)

        process_name = str(process_name) if process_name is not None else None
        parent_process_id = str(parent_process_id) if parent_process_id is not None else None
        process_folder = str(process_folder) if process_folder is not None else None
        process_qualifier = str(process_qualifier) if process_qualifier is not None else None
        process_type = str(process_type) if process_type is not None else None
        process_group = str(process_group) if process_group is not None else None
        process_text = str(process_text) if process_text is not None else None
        process_path = str(process_path) if process_path is not None else None

        sqlQuery = """
        INSERT INTO PROCESS (
            parent_process_id, process_name, process_folder, 
            process_qualifier, process_type, process_group, process_text, process_path, 
            created_date, created_by, modified_date, modified_by) 
        VALUES (
            :parent_process_id, :process_name, :process_folder, 
            :process_qualifier, :process_type, :process_group, :process_text, :process_path, 
            now(),user,now(),user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, 
            parent_process_id=parent_process_id, process_name=process_name, 
            process_folder=process_folder, process_qualifier=process_qualifier, process_type=process_type, 
            process_group=process_group, process_text=process_text, process_path=process_path)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertProcess): ' + str(e)
        print(errorStr)
        raise

def insertProcessLog(MetaEngine, process_id, source_id=None, target_id=None, src_file_id=None, tgt_file_id=None, 
    process_execute_id=None, end_time=None, inserted_rows=None, updated_rows=None, deleted_rows=None, 
    error_row_count=None, status=None, status_message=None, batch_id=None):
    try:

        if MetaEngine is None:
            print("\"insertProcessLog-ERROR\": \"" + "MetaEngine argument is required" + "\",")
            exit(InvalidArgsCode)
        if process_id is None:
            print("\"insertProcessLog-ERROR\": \"" + "process_id argument is required" + "\",")
            exit(InvalidArgsCode)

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

        sqlQuery = """
        INSERT INTO PROCESS_LOG (
            process_id, source_id, target_id, src_file_id, tgt_file_id, 
            process_execute_id, start_time, end_time, inserted_rows, updated_rows, 
            deleted_rows, error_row_count, status, status_message, batch_id, 
            created_by, modified_by) 
        VALUES ( 
            :process_id, :source_id, :target_id, :src_file_id, :tgt_file_id, 
            :process_execute_id, now(), :end_time, :inserted_rows, :updated_rows, 
            :deleted_rows, :error_row_count, :status, :status_message, :batch_id, 
            user,user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, 
            process_id=process_id, source_id=source_id, target_id=target_id, src_file_id=src_file_id, 
            tgt_file_id=tgt_file_id,process_execute_id=process_execute_id, 
            end_time=end_time, inserted_rows=inserted_rows, updated_rows=updated_rows, 
            deleted_rows=updated_rows, error_row_count=error_row_count, status=status, 
            status_message=status_message, batch_id=batch_id)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertProcess): ' + str(e)
        print(errorStr)
        raise

def insertBatch(MetaEngine, batch_name, batch_description=None, batch_type=None, batch_status=None, status_message=None):
    try:

        if MetaEngine is None:
            print("\"insertBatch-ERROR\": \"" + "MetaEngine argument is required" + "\",")
            exit(InvalidArgsCode)
        if batch_name is None:
            print("\"insertBatch-ERROR\": \"" + "batch_name argument is required" + "\",")
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None
        batch_description = str(batch_description) if batch_description is not None else None
        batch_type = str(batch_type) if batch_type is not None else None
        batch_status = str(batch_status) if batch_status is not None else None
        status_message = str(status_message) if status_message is not None else None

        # if you have an active batch id for this batch, just return that instead of creating new one
        activeBatchId = opsLookupUtil.getActiveBatchIdByBatchName(MetaEngine, batch_name)
        if activeBatchId:
            return activeBatchId

        sqlQuery = """
        INSERT INTO BATCH (
            batch_name, batch_description, batch_type, batch_status, status_message, 
            start_time, created_by, modified_by) 
        VALUES ( 
            :batch_name, :batch_description, :batch_type, :batch_status, :status_message, 
            now(), user,user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, 
            batch_name=batch_name, batch_description=batch_description, batch_type=batch_type, 
            batch_status=batch_status, status_message=status_message)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertBatch): ' + str(e)
        print(errorStr)
        raise


def insertDataFileSimple(MetaEngine, filename, object_id=None, file_pattern=None, file_date=None,
    file_received_date=None, file_status=None, file_byte_size=None,
    expected_row_count=None, row_count=None,
    file_path=None, fm_file_id=None, fm_good_record_count=None,
    fm_error_record_count=None,stg_good_record_count=None):
    try:

        print(("\"insertDataFile-filename\": \"" + str(filename) + "\","))
        if MetaEngine is None:
            print(("\"insertDataFile-ERROR\": \"" + "MetaEngine argument is required" + "\","))
            exit(InvalidArgsCode)
        if filename is None:
            print(("\"insertDataFile-ERROR\": \"" + "filename argument is required" + "\","))
            exit(InvalidArgsCode)

        filename = str(filename) if filename is not None else None
        object_id = str(object_id) if object_id is not None else None
        file_pattern = str(file_pattern) if file_pattern is not None else None
        file_date = str(file_date) if file_date is not None else None
        file_received_date = str(file_received_date) if file_received_date is not None else None
        file_status = str(file_status) if file_status is not None else None
        file_byte_size = str(file_byte_size) if file_byte_size is not None else None
        expected_row_count = str(expected_row_count) if expected_row_count is not None else None
        row_count = str(row_count) if row_count is not None else None
        file_path = str(file_path) if file_path is not None else None
        fm_file_id = str(fm_file_id) if fm_file_id is not None else None
        fm_good_record_count = str(fm_good_record_count) if fm_good_record_count is not None else None
        fm_error_record_count = str(fm_error_record_count) if fm_error_record_count is not None else None
        stg_good_record_count = str(stg_good_record_count) if stg_good_record_count is not None else None

        if file_status is None:
            file_status = 'RECEIVED'

        print(("\"insertDataFile-object_id\": \"" + str(object_id) + "\","))

        sqlQuery = """
        INSERT INTO DATA_FILE (
            object_id, file_pattern, file_date, file_received_date,
            file_status, file_byte_size, filename, expected_row_count, row_count, fm_file_id,
            fm_good_record_count, fm_error_record_count, stg_good_record_count,
            file_path, created_by, modified_by)
        VALUES (
            :object_id, :file_pattern, :file_date, COALESCE(:file_received_date, now()),
            :file_status, :file_byte_size, :filename, :expected_row_count, :row_count, :fm_file_id,
            :fm_good_record_count, :fm_error_record_count, :stg_good_record_count,
            :file_path, user,user);
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery,
            object_id=object_id, file_pattern=file_pattern, file_date=file_date,
            file_received_date=file_received_date, file_status=file_status,
            file_byte_size=file_byte_size, filename=filename, expected_row_count=expected_row_count,
            row_count=row_count, fm_file_id=fm_file_id,
            fm_good_record_count=fm_good_record_count, fm_error_record_count=fm_error_record_count,
            stg_good_record_count=stg_good_record_count, file_path=file_path)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insertDataFile): ' + str(e)
        print(errorStr)
        raise


def insert_extract_data_file(MetaEngine, extract_id, batch_id = None, file_name = None, status = None, record_count = None):
    try:

        if MetaEngine is None:
            print(("\"insert_extract_data_file-ERROR\": \"" + "MetaEngine argument is required" + "\","))
            exit(InvalidArgsCode)
        if extract_id is None:
            print(("\"insert_extract_data_file-ERROR\": \"" + "extract_id argument is required" + "\","))
            exit(InvalidArgsCode)

        extract_id = str(extract_id) if extract_id is not None else None
        batch_id = str(batch_id) if batch_id is not None else None
        file_name = str(file_name) if file_name is not None else None
        status = str(status) if status is not None else None
        record_count = str(record_count) if record_count is not None else None

        sqlQuery = """
            INSERT INTO EXTRACT_DATA_FILE (
                extract_id,
                batch_id,
                extract_filename,
                file_status,
                record_count,
                created_date,
                created_by,
                modified_date,
                modified_by)
            VALUES (
                :extract_id,
                :batch_id,
                :file_name,
                :status,
                :record_count,
                now(),
                user,
                now(),
                user
            )
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, extract_id = extract_id, batch_id = batch_id,
            status = status, file_name = file_name, record_count = record_count)

        myId = getInsertId(MetaEngine)

        return myId

    except Exception as e:
        errorStr = 'ERROR (insert_extract_data_file): ' + str(e)
        print(errorStr)
        raise

