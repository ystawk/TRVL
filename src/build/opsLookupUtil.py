#------------------------------------------------------------------------------
#  Name: opsLookupUtil
#
#  Purpose:  Lookup utility functions for metadata framework tables
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-12-23    Updated 
#  C.Palmer  2023-01-04    removed any alias of "do" reserved word 
#                          in postgresql, isnull to coalesce
#  Y.Tawk    2023-03-21    Augment getSourceAttributesByName to get incremental source view data
#  C.Palmer  2022-05-12    Jira 5540 - Add getLastBatchDataFileRecordBySourceId
#  Y.Tawk    2023-07-07    Add upper to source_code in getSourceAttributesByName
#  Y.Tawk    2023-07-10    Adjust query to account for case sensitivity in getTargetAttributesByName
#  Y.Tawk    2023-08-10    set open_batch_status to UPPERCASE
#------------------------------------------------------------------------------
#   $Id: opsLookupUtil.py 1553 2023-05-13 21:23:48Z pclc0\capalmer $: $Revision: 1553 $
import os
import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

#BATCH stuff
def getActiveBatchRecordByBatchName(MetaEngine, batch_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if batch_name is None:
            print('batch_name argument is required')
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None

        sqlQuery = """
        SELECT * 
        FROM BATCH 
        WHERE batch_name = LTRIM(RTRIM(:my_var)) 
        AND end_time IS NULL 
        ORDER BY batch_id;
        """
        sqlQuery = text(sqlQuery)

        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': batch_name})

        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getActiveBatchRecordByBatchName): ' + str(e)
        print(errorStr)
        raise

def getActiveBatchIdByBatchName(MetaEngine, batch_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if batch_name is None:
            print('batch_name argument is required')
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None

        resultSet = getActiveBatchRecordByBatchName(MetaEngine, batch_name)

        if resultSet.empty:
            return None

        resultSetCount = len(resultSet.index)

        if resultSetCount > 1:
            print('WARNING (getActiveBatchIdByBatchName): MORE THAN ONE RECORD RETURNED (' + str(resultSetCount) + ')')
            resultSet = resultSet.head(1)

        batch_id = str(resultSet.batch_id[0])
        return batch_id

    except Exception as e:
        errorStr = 'ERROR (getActiveBatchIdByBatchName): ' + str(e)
        print(errorStr)
        raise

def getBatchRecordByBatchId(MetaEngine, batch_id):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_id is None:
            print("batch_id argument is required")
            exit(InvalidArgsCode)

        batch_id = str(batch_id) if batch_id is not None else None

        sqlQuery = """
        SELECT * 
        FROM BATCH 
        WHERE batch_id = :my_var;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': batch_id})

        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getBatchRecordByBatchId): ' + str(e)
        print(errorStr)
        raise

def getBatchNameByBatchId(MetaEngine, batch_id):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_id is None:
            print("batch_id argument is required")
            exit(InvalidArgsCode)

        batch_id = str(batch_id) if batch_id is not None else None

        resultSet = getBatchRecordByBatchId(MetaEngine, batch_id)

        if resultSet.empty:
            return None

        if len(resultSet.index) > 1:
            print("WARNING (getBatchNameByBatchId): MORE THAN ONE RECORD RETURNED")
            resultSet = resultSet.head(1)

        return str(resultSet.batch_name[0])

    except Exception as e:
        errorStr = 'ERROR (getBatchNameByBatchId): ' + str(e)
        print(errorStr)
        raise

def getCompletedBatchByFilename(MetaEngine, filename):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if filename is None:
            print("filename argument is required")
            exit(InvalidArgsCode)

        filename = str(filename) if filename is not None else None

        sqlQuery = """
        SELECT b.*
        FROM BATCH b
        JOIN (
          SELECT max(b.batch_id) as batch_id
          FROM BATCH b
          JOIN BATCH_DATA_FILE bdf
          ON b.batch_id = bdf.batch_id
          JOIN DATA_FILE df
          ON bdf.file_id = df.file_id
          WHERE b.batch_status = 'COMPLETED'
            AND df.filename = LTRIM(RTRIM(:my_var))
      UNION ALL
      SELECT MAX(b.batch_id) as batch_id
      FROM BATCH b
      JOIN EXTRACT_DATA_FILE edf
      ON b.batch_id = edf.batch_id
      where b.batch_status = 'COMPLETED'
      AND edf.extract_filename = LTRIM(RTRIM(:my_var))
        ) mb
        ON b.batch_id = mb.batch_id;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': str(filename)})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getCompletedBatchByFilename): ' + str(e)
        print(errorStr)
        raise


#DATA_FILE stuff
def getDataFileRecordByFileId(MetaEngine, file_id):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if file_id is None:
            print("file_id argument is required")
            exit(InvalidArgsCode)

        open_batch_status = 'STARTED'
        file_id = str(file_id) if file_id is not None else None

        sqlQuery = """
        SELECT df.*, b.batch_id 
        FROM DATA_FILE df 
        LEFT JOIN ( 
          SELECT bdf.file_id, b.batch_id 
          FROM BATCH b 
          JOIN BATCH_DATA_FILE bdf 
          ON b.batch_id = bdf.batch_id 
          WHERE b.batch_status = :batch_status ) b 
        ON df.file_id = b.file_id 
        WHERE df.file_id = :my_var;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': file_id, 'batch_status': open_batch_status})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getDataFileRecordByFileId): ' + str(e)
        print(errorStr)
        raise

def getDataFileRecordByFilename(MetaEngine, filename):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if filename is None:
            print("filename argument is required")
            exit(InvalidArgsCode)

        open_batch_status = 'STARTED'

        filename = str(filename) if filename is not None else None

        sqlQuery = """
        SELECT df.*, b.batch_id 
        FROM DATA_FILE df 
        LEFT JOIN ( 
          SELECT bdf.file_id, b.batch_id 
          FROM BATCH b 
          JOIN BATCH_DATA_FILE bdf 
          ON b.batch_id = bdf.batch_id 
          WHERE b.batch_status = :batch_status 
        ) b  
        ON df.file_id = b.file_id  
        WHERE df.filename = LTRIM(RTRIM(:my_var)) 
        ORDER BY file_id;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': filename, 'batch_status': open_batch_status})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getDataFileRecordByFilename): ' + str(e)
        print(errorStr)
        raise

def getFileIdByFilename(MetaEngine, filename):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if filename is None:
            print("filename argument is required")
            exit(InvalidArgsCode)

        filename = str(filename) if filename is not None else None
        resultSet = getDataFileRecordByFilename(MetaEngine, filename)

        if resultSet.empty:
            return None

        if len(resultSet.index) != 1:
            print("WARNING (getFileIdByFilename): MORE THAN ONE RECORD RETURNED")
            resultSet = resultSet.head(1)

        return str(resultSet.file_id[0])

    except Exception as e:
        errorStr = 'ERROR (getFileIdByFilename): ' + str(e)
        print(errorStr)
        raise

def getFileNameByFileId(MetaEngine, file_id):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if file_id is None:
            print("file_id argument is required")
            exit(InvalidArgsCode)

        file_id = str(file_id) if file_id is not None else None

        resultSet = getDataFileRecordByFileId(MetaEngine, file_id)

        if resultSet.empty:
            return None

        return str(resultSet.filename[0])

    except Exception as e:
        errorStr = 'ERROR (getFileNameByFileId): ' + str(e)
        print(errorStr)
        raise

def getFileAttributesByFileId(MetaEngine, file_id):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if file_id is None:
            print("file_id argument is required")
            exit(InvalidArgsCode)

        file_id = str(file_id) if file_id is not None else None

        sqlQuery = """
        SELECT a.file_path, 
                COALESCE(a.expected_row_count,0) as expected_row_count, 
                b.column_delimiter, 
                b.row_delimiter, 
                COALESCE(b.header_row_count,0) as header_row_count, 
                COALESCE(b.field_count,0) as field_count, 
                a.filename, 
                b.object_id, 
                b.object_name, 
                b.file_format, 
                b.schema_name, 
                b.landing_directory 
        FROM DATA_FILE a 
        JOIN DATA_OBJECT b 
        ON a.object_id = b.object_id 
        WHERE a.file_id = :my_var;
        """

        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': file_id})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getFileAttributesByFileId): ' + str(e)
        print(errorStr)
        raise

def getFileAttributesByFileName(MetaEngine, filename):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if filename is None:
            print("filename argument is required")
            exit(InvalidArgsCode)

        filename = str(filename) if filename is not None else None

        file_id = getFileIdByFilename(MetaEngine, filename)
        if file_id is None:
            print("file_id not found")
            return errorStr

        print("file_id: " + str(file_id))
 
        myOutputData = getFileAttributesByFileId(MetaEngine, file_id)
        return myOutputData

    except Exception as e:
        errorStr = 'ERROR (getFileAttributesByFileName): ' + str(e)
        print(errorStr)
        raise

# BATCH_DATA_FILE stuff
def getBatchDataFileRecordBySourceCode(MetaEngine, batch_name, object_id):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_name is None:
            print("batch_name argument is required")
            exit(InvalidArgsCode)
        if object_id is None:
            print("object_id argument is required")
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None
        object_id = str(object_id) if object_id is not None else None

        open_batch_status = 'STARTED'
        file_status = 'STAGED'

        sqlQuery = """
        SELECT df.*, b.batch_id
        FROM BATCH b
        JOIN BATCH_DATA_FILE bdf
          ON b.batch_id = bdf.batch_id
        JOIN DATA_FILE df
          ON bdf.file_id = df.file_id
        WHERE df.object_id = :object_id
          AND b.batch_name = :batch_name
          AND b.batch_status = :open_batch_status
          AND df.file_status = :file_status
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'object_id': object_id, 'batch_name': batch_name, 'open_batch_status': open_batch_status, 'file_status': file_status})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getBatchDataFileRecordBySourceCode): ' + str(e)
        print(errorStr)
        raise

def getLastBatchDataFileRecordBySourceId(MetaEngine, batch_name, object_id):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_name is None:
            print("batch_name argument is required")
            exit(InvalidArgsCode)
        if object_id is None:
            print("object_id argument is required")
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None
        object_id = str(object_id) if object_id is not None else None

        open_batch_status = 'STARTED'

        sqlQuery = """
        SELECT df.*, b.batch_id
        FROM BATCH b
        JOIN BATCH_DATA_FILE bdf
          ON b.batch_id = bdf.batch_id
        JOIN DATA_FILE df
          ON bdf.file_id = df.file_id
        WHERE df.object_id = :object_id
          AND b.batch_name = :batch_name
          AND b.batch_status = :open_batch_status
          AND df.file_status IN ('STAGED', 'REGISTERED')
        ORDER BY df.file_id DESC
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'object_id': object_id, 'batch_name': batch_name, 'open_batch_status': open_batch_status})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getLastBatchDataFileRecordBySourceId): ' + str(e)
        print(errorStr)
        raise


def getBatchDataFileRecordByBatchFile(MetaEngine, batch_id, file_id):
    try:
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if batch_id is None:
            print("batch_id argument is required")
            exit(InvalidArgsCode)
        if file_id is None:
            print("file_id argument is required")
            exit(InvalidArgsCode)
        batch_id = str(batch_id) if batch_id is not None else None
        file_id = str(file_id) if file_id is not None else None
        sqlQuery = """
        SELECT  *
        FROM    BATCH_DATA_FILE
        WHERE   batch_id = :batch_id
        AND     file_id = :file_id
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'batch_id': batch_id, 'file_id': file_id})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getBatchDataFileRecordBySourceCode): ' + str(e)
        print(errorStr)
        raise

#DATA_OBJECT stuff
def getDataObjectRecordByFilename(MetaEngine, filename):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if filename is None:
            print("filename argument is required")
            exit(InvalidArgsCode)

        filename = str(filename) if filename is not None else None

        #requires the filename_pattern in DATA_OBJECT to contain a SQL wildcard
        sqlQuery = """
        SELECT DATA_OBJECT.*, s.source_code 
        FROM DATA_OBJECT 
        JOIN SOURCE s ON s.source_id = DATA_OBJECT.object_id 
        WHERE :my_var LIKE DATA_OBJECT.filename_pattern;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': filename})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getDataObjectRecordByFilename): ' + str(e)
        print(errorStr)
        raise

def getDataObjectRecordByObjectId(MetaEngine, object_id):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if object_id is None:
            print("object_id argument is required")
            exit(InvalidArgsCode)

        object_id = str(object_id) if object_id is not None else None

        sqlQuery = 'SELECT * '
        sqlQuery += 'FROM DATA_OBJECT '
        sqlQuery += 'WHERE object_id = :my_var;'
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': object_id})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getDataObjectRecordByObjectId): ' + str(e)
        print(errorStr)
        raise

def getObjectIdByObjectName(MetaEngine, object_name):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if object_name is None:
            print("object_name argument is required")
            exit(InvalidArgsCode)

        object_name = str(object_name) if object_name is not None else None

        sqlQuery = 'SELECT MAX(object_id) as object_id, COUNT(*) as num_rows '
        sqlQuery += 'FROM DATA_OBJECT '
        sqlQuery += 'WHERE object_name = LTRIM(RTRIM(:my_var));'

        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': object_name})

        if resultSet.empty:
            return None

        return str(resultSet.object_id[0])

    except Exception as e:
        errorStr = 'ERROR (getObjectIdByObjectName): ' + str(e)
        print(errorStr)
        raise


#PROCESS and PROCESS_LOG stuff
def getProcessRecordByProcessName(MetaEngine, process_name):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if process_name is None:
            print("process_name argument is required")
            exit(InvalidArgsCode)

        process_name = str(process_name) if process_name is not None else None

        sqlQuery = """
        SELECT * 
        FROM PROCESS 
        WHERE process_name = LTRIM(RTRIM(:my_var));
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': process_name})
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getProcessRecordByProcessName): ' + str(e)
        print(errorStr)
        raise

def getProcessIdByProcessName(MetaEngine, process_name):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if process_name is None:
            print("process_name argument is required")
            exit(InvalidArgsCode)

        process_name = str(process_name) if process_name is not None else None

        resultSet = getProcessRecordByProcessName(MetaEngine, process_name)

        if resultSet.empty:
            return None

        if len(resultSet.index) != 1:
            print("WARNING (getProcessIdByProcessName): MORE THAN ONE RECORD RETURNED")
            resultSet = resultSet.head(1)

        return str(resultSet.process_id[0])

    except Exception as e:
        errorStr = 'ERROR (getProcessIdByProcessName): ' + str(e)
        print(errorStr)
        raise

def getProcessLogRecordById(MetaEngine, process_log_id):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if process_log_id is None:
            print("process_log_id argument is required")
            exit(InvalidArgsCode)

        process_log_id = str(process_log_id) if process_log_id is not None else None

        sqlQuery = """
        SELECT * 
        FROM PROCESS_LOG 
        WHERE process_log_id = :my_var 
        ORDER BY 1;
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': process_log_id})

        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getProcessLogRecordById): ' + str(e)
        print(errorStr)
        raise

def getActiveProcessLogIdByName(MetaEngine, process_name):
    try:

        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if process_name is None:
            print("process_name argument is required")
            exit(InvalidArgsCode)

        process_name = str(process_name) if process_name is not None else None

        processId = getProcessIdByProcessName(MetaEngine, process_name)

        if processId is None:
            print("processId not found")
            exit(errorCode)

        sqlQuery = """
        SELECT MAX(process_log_id) as process_log_id 
        FROM PROCESS_LOG 
        WHERE process_id = :my_var 
        AND   end_time IS NULL; 
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': processId})

        if resultSet.empty:
            return None

        return str(resultSet.process_log_id[0])

    except Exception as e:
        errorStr = 'ERROR (getActiveProcessLogIdByName): ' + str(e)
        print(errorStr)
        raise

#TARGET and TARGET_VIEW stuff
def getTargetAttributesByName(MetaEngine, target_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if target_name is None:
            print('target_name argument is required')
            exit(InvalidArgsCode)

        target_name = str(target_name) if target_name is not None else None

        sqlQuery = """

        SELECT  t.*, tv.*,
                db.object_id as src_object_id,
                s.source_type,
                s.source_code,
                t.target_id as tgt_object_id,
                s.source_id
        FROM TARGET t
        LEFT JOIN TARGET_VIEW tv
          ON t.target_id = tv.target_id
        LEFT JOIN DATA_OBJECT db
          ON UPPER (REPLACE (tv.source_object_name, '__','_')) = UPPER (db.object_name)
        LEFT JOIN SOURCE s
        ON 'VW_STG_' || UPPER (s.source_code) = UPPER (db.object_name)
          OR 'VW__STG_' || UPPER (s.source_code) = UPPER (db.object_name)
        WHERE UPPER (t.target_name) = :my_var
        """

        sqlQuery = text(sqlQuery)
        target = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': target_name.upper()})

        return target

    except Exception as e:
        errorStr = 'ERROR (getTargetAttributesByName)' + str(e)
        print(errorStr)
        raise

def getTargetViewAttribForIDChange(MetaEngine):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)

        # 2019/02/22 add cr ee has site_id_change_col but not implemented across all projects
        sql_site_id_check = "select * from information_schema.columns where table_name = 'TARGET_VIEW' and column_name = 'site_id_change_col'"
        check_result = pd.read_sql(sql_site_id_check, MetaEngine)

        if check_result.empty:
            sqlQuery = """
            SELECT *
            FROM TARGET_VIEW
            WHERE nullif(indiv_id_change_col,'') IS NOT NULL
            OR nullif(add_id_change_col,'') IS NOT NULL
            OR nullif(house_id_change_col,'') IS NOT NULL
            """
        else:
            sqlQuery = """
            SELECT *
            FROM TARGET_VIEW
            WHERE nullif(indiv_id_change_col,'') IS NOT NULL
            OR nullif(add_id_change_col,'') IS NOT NULL
            OR nullif(house_id_change_col,'') IS NOT NULL
            OR nullif(site_id_change_col,'') IS NOT NULL
            """

        sqlQuery = text(sqlQuery)
        target = pd.read_sql(sqlQuery, MetaEngine)

        return target

    except Exception as e:
        errorStr = 'ERROR (getTargetViewAttribForIDChange)' + str(e)
        print(errorStr)
        raise

def getTargetViewColumnOverride(MetaEngine, view_name, target_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if view_name is None:
            print('view_name argument is required')
            exit(InvalidArgsCode)
        if target_id is None:
            print('target_id argument is required')
            exit(InvalidArgsCode)
        view_name = str(view_name) if view_name is not None else None
        target_id = str(target_id) if target_id is not None else None
        sqlQuery = """

        SELECT *, UPPER(column_name) as column_name_upper
        FROM TARGET_VIEW_COLUMN_OVERRIDE
        WHERE target_id = '""" + str(target_id) + """'
          AND view_name = '""" + view_name + """'

        """

        sqlQuery = text(sqlQuery)
        target_cols = pd.read_sql(sqlQuery, MetaEngine)

        return target_cols

    except Exception as e:
        errorStr = 'ERROR (getTargetViewColumnOverride)' + str(e)
        print(errorStr)
        raise
def getTargetPurgeInfo(MetaEngine):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """

            SELECT *
            FROM TARGET
            WHERE COALESCE(purge_type,'') <> ''

        """

        sqlQuery = text(sqlQuery)
        target_purge = pd.read_sql(sqlQuery, MetaEngine)

        return target_purge

    except Exception as e:
        errorStr = 'ERROR (getTargetPurgeInfo)' + str(e)
        print(errorStr)
        raise


def getFileSourcePurgeInfo(MetaEngine):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
                SELECT *
                FROM DATA_FILE df
                JOIN SOURCE s
                ON df.object_id = s.source_id
                JOIN DATA_OBJECT db
                on s.source_id = db.object_id
                WHERE COALESCE(s.purge_type,'') <> ''

        """

        sqlQuery = text(sqlQuery)
        stage_purge = pd.read_sql(sqlQuery, MetaEngine)

        return stage_purge

    except Exception as e:
        errorStr = 'ERROR (getTargetPurgeInfo)' + str(e)
        print(errorStr)
        raise

#Combination Stuff
def getSourceAttributesById(MetaEngine, source_id):
    try:
        
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if source_id is None:
            print("source_id argument is required")
            exit(InvalidArgsCode)
        
        source_id = str(source_id) if source_id is not None else None

        sqlQuery = """
        
        SELECT *, sf.source_id as source_feed_id, t.target_id as target_object_id
        FROM SOURCE s
        JOIN DATA_OBJECT
        on s.source_id = DATA_OBJECT.object_id
        LEFT JOIN SOURCE_FEED sf
        on s.source_id = sf.source_id
        LEFT JOIN TARGET t
        on sf.target_object_name = t.target_name
        WHERE s.source_id = :my_var
        
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': source_id})
        
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getSourceAttributesById): ' + str(e)
        print(errorStr)
        raise

def getSourceAttributesByName(MetaEngine, object_name):
    try:
        
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        if object_name is None:
            print("object_name argument is required")
            exit(InvalidArgsCode)
        
        object_name = str(object_name) if object_name is not None else None
        
        sqlQuery = """
        
        SELECT *, t.target_id as target_object_id
          FROM SOURCE s
          JOIN DATA_OBJECT
            on s.source_id = DATA_OBJECT.object_id
          LEFT JOIN SOURCE_FEED sf
            on s.source_id = sf.source_id
          LEFT JOIN TARGET t
            on sf.target_object_name = t.target_name
          LEFT JOIN SOURCE_VIEW_INCREMENTAL SII
            ON SII.SOURCE_ID = S.SOURCE_ID
         WHERE UPPER (s.source_code) = :my_var
        
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': object_name.upper()})
        
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getSourceAttributesByName): ' + str(e)
        print(errorStr)
        raise

def getCDISources(MetaEngine):
    try:
        
        if MetaEngine is None:
            print("MetaEngine argument is required")
            exit(InvalidArgsCode)
        
        sqlQuery = """
        
        SELECT source_id, source_code
          FROM SOURCE s
         WHERE s.cr_flag = 'Y'
         ORDER BY SOURCE_ID
        
        """
        sqlQuery = text(sqlQuery)
        resultSet= pd.read_sql(sqlQuery, MetaEngine)
        
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getCDISources): ' + str(e)
        print(errorStr)
        raise

# Generates Party cR Details
def getPartyDetails(MetaEngine, batch_name, cr_type='KB'):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if batch_name is None:
            print('batch_name argument is required')
            exit(InvalidArgsCode)

        batch_name = str(batch_name) if batch_name is not None else None
        cr_type = str(cr_type) if cr_type is not None else None

        if cr_type is None:
            cr_source_code = 'KB_Match_Output'
        elif cr_type == 'KB':
            cr_source_code = 'KB_Match_Output'
        elif cr_type == 'EE':
            if batch_name == 'suppression_batch':
                cr_source_code = 'crcdi_ee_overlay_output'
            else:
                cr_source_code = 'crcdi_ee_client_output'
        else:
            cr_source_code = 'KB_Match_Output'

        sqlQuery = """
        SELECT df.file_id, bdf.batch_id
        FROM DATA_FILE df
        JOIN BATCH_DATA_FILE bdf
          ON df.file_id = bdf.file_id
        JOIN SOURCE s
          ON df.object_id = s.source_id
        WHERE s.source_code = :cr_source_code
          AND bdf.batch_id = (
            SELECT max(batch_id)
            FROM BATCH
            WHERE batch_status = 'STARTED'
            AND batch_name = :batch_name
        )
        """

        result = pd.read_sql(text(sqlQuery), MetaEngine, params={'batch_name': batch_name, 'cr_source_code': cr_source_code})
        return result

    except Exception as e:
        errorStr = 'ERROR (getPartyDetails)' + str(e)
        print(errorStr)
        raise


# Generates the Stage Table name for a file_id
def getStageTableName(MetaEngine, file_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if file_id is None:
            print('file_id argument is required')
            exit(InvalidArgsCode)

        file_id = str(file_id) if file_id is not None else None

        sqlQuery = """
        SELECT  UPPER(MAX(LOWER(c.stage_name) || '_' || 
                RIGHT('0000000000000' || CAST(a.file_id AS VARCHAR), 7))) as table_name 
        FROM    DATA_FILE a
		JOIN	SOURCE c
		  ON	a.object_id = c.source_id
        WHERE   a.file_id = :my_var
        """
        sqlQuery = text(sqlQuery)
        resultSet = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': int(file_id)})

        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getStageTableName)' + str(e)
        print(errorStr)
        raise


# Returns Source Feed Columns data
def getSourceFeedColumnsById(MetaEngine, source_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)

        source_id = str(source_id) if source_id is not None else None

        sqlQuery = """

        SELECT  column_id,
                ordinal_position,
                column_name, 
                data_type,
                max_length,
                scale,
                fixed_width_start_position,
                fixed_width_length, 
                column_property
        FROM    source_feed_column
        WHERE   source_id = :my_var
        ORDER BY ordinal_position, column_id        

        """

        sqlQuery = text(sqlQuery)
        feed_columns = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': source_id})

        return feed_columns

    except Exception as e:
        errorStr = 'ERROR (getSourceFeedColumnsById)' + str(e)
        print(errorStr)
        raise


# Returns EXTRACT_CONFIG data
def getExtractAttributesByName(MetaEngine, extract_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if extract_name is None:
            print('extract_name argument is required')
            exit(InvalidArgsCode)

        extract_name = str(extract_name) if extract_name is not None else None

        sqlQuery = """

        SELECT *
        FROM EXTRACT_CONFIG 
        WHERE extract_name = :my_var

        """

        sqlQuery = text(sqlQuery)
        extract = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': extract_name})

        return extract

    except Exception as e:
        errorStr = 'ERROR (getExtractAttributesByName)' + str(e)
        print(errorStr)
        raise


# Provider
def getProviderByName(MetaEngine, provider_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if provider_name is None:
            print('provider_name argument is required')
            exit(InvalidArgsCode)
        provider_name = str(provider_name) if provider_name is not None else None

        sqlQuery = """

        SELECT *
        FROM PROVIDER 
        WHERE provider_name = :my_var

        """

        sqlQuery = text(sqlQuery)
        provider = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': provider_name})

        return provider

    except Exception as e:
        errorStr = 'ERROR (getProviderByName)' + str(e)
        print(errorStr)
        raise


def getProviderByID(MetaEngine, provider_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if provider_id is None:
            print('provider_id argument is required')
            exit(InvalidArgsCode)
        provider_id = str(provider_id) if provider_id is not None else None

        sqlQuery = """

        SELECT *
        FROM PROVIDER 
        WHERE provider_id = :my_var

        """

        sqlQuery = text(sqlQuery)
        provider = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': provider_id})

        return provider

    except Exception as e:
        errorStr = 'ERROR (getProviderByID)' + str(e)
        print(errorStr)
        raise

# Receiver
def getReceiverByName(MetaEngine, receiver_name):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if receiver_name is None:
            print('receiver_name argument is required')
            exit(InvalidArgsCode)
        receiver_name = str(receiver_name) if receiver_name is not None else None

        sqlQuery = """

        SELECT *
        FROM RECEIVER 
        WHERE receiver_name = :my_var

        """

        sqlQuery = text(sqlQuery)
        receiver = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': receiver_name})

        return receiver

    except Exception as e:
        errorStr = 'ERROR (getReceiverByName)' + str(e)
        print(errorStr)
        raise


def getReceiverByID(MetaEngine, receiver_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if receiver_id is None:
            print('receiver_id argument is required')
            exit(InvalidArgsCode)
        receiver_id = str(receiver_id) if receiver_id is not None else None

        sqlQuery = """

        SELECT *
        FROM RECEIVER 
        WHERE receiver_id = :my_var

        """

        sqlQuery = text(sqlQuery)
        receiver = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': receiver_id})

        return receiver

    except Exception as e:
        errorStr = 'ERROR (getProviderByID)' + str(e)
        print(errorStr)
        raise



def getSourceRecordByObjectId(MetaEngine, object_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if object_id is None:
            print('object_id argument is required')
            exit(InvalidArgsCode)
        object_id = str(object_id) if object_id is not None else None

        sqlQuery = """

            SELECT *
            FROM SOURCE 
            WHERE source_id = :my_var

            """

        sqlQuery = text(sqlQuery)
        source = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': object_id})

        return source

    except Exception as e:
        errorStr = 'ERROR (getSourceRecordByObjectId)' + str(e)
        print(errorStr)
        raise


def getSourceListForFiles(MetaEngine):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """

            SELECT *
            FROM SOURCE 
            WHERE source_type = 'file'
              AND category <> 'CDI'

            """

        sqlQuery = text(sqlQuery)
        source = pd.read_sql(sqlQuery, MetaEngine)

        return source

    except Exception as e:
        errorStr = 'ERROR (getSourceRecordByObjectId)' + str(e)
        print(errorStr)
        raise


def getTargetRecordByObjectId(MetaEngine, object_id):
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if object_id is None:
            print('object_id argument is required')
            exit(InvalidArgsCode)

        object_id = str(object_id) if object_id is not None else None

        sqlQuery = """

            SELECT *
            FROM TARGET 
            WHERE target_id = :my_var

            """

        sqlQuery = text(sqlQuery)
        target = pd.read_sql(sqlQuery, MetaEngine, params={'my_var': object_id})

        return target

    except Exception as e:
        errorStr = 'ERROR (getTargetRecordByObjectId)' + str(e)
        print(errorStr)
        raise


#Master Key Lookup
def getNodeListBySourceCode(MetaEngine, source_code, isn_flag=None, cr_flag=None):
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_code is None:
            print('source_code argument is required')
            exit(InvalidArgsCode)
        source_code = str(source_code) if source_code is not None else None
        isn_flag = str(isn_flag) if isn_flag is not None else None
        cr_flag = str(cr_flag) if cr_flag is not None else None

        if isn_flag == 'Y':
            isn_str = """ UNION ALL SELECT 'ISN', 'ISN' """
        else:
            isn_str = ''

        if cr_flag == 'Y':
            cr_str = """ UNION ALL SELECT 'cr_indiv_key', 'cr_indiv_key' """
        else:
            cr_str = ''

        sqlQuery = """

            SELECT
                a.column_name as left_col, 
                b.column_name as right_col,
                a.masterid_column_name as left_master,
                b.masterid_column_name as right_master
            FROM (
            SELECT CASE WHEN column_property = 'master_key_node' THEN 'masterID' ELSE column_name END as column_name,
                    column_name as masterid_column_name
                FROM SOURCE_FEED_COLUMN sfc
                JOIN SOURCE s
                  ON sfc.source_id = s.source_id
                WHERE column_property in ('key_node','master_key_node')
                AND s.source_code = '""" + source_code + """'
                """ + cr_str + """
                """ + isn_str + """
                ) a
            JOIN (
            SELECT CASE WHEN column_property = 'master_key_node' THEN 'masterID' ELSE column_name END as column_name,
                    column_name as masterid_column_name
                FROM SOURCE_FEED_COLUMN sfc
                JOIN SOURCE s
                  ON sfc.source_id = s.source_id
                WHERE column_property in ('key_node','master_key_node')
                AND s.source_code = '""" + source_code + """'
                """ + cr_str + """
                """ + isn_str + """
                ) b
            ON a.column_name < b.column_name
        """

        sqlQuery = text(sqlQuery)
        nodes = pd.read_sql(sqlQuery, MetaEngine)

        return nodes

    except Exception as e:
        errorStr = 'ERROR (getTargetRecordByObjectId)' + str(e)
        print(errorStr)
        raise

# DataSource Append Lookup

def get_datasource_attrib_name_field_by_source_id(MetaEngine, source_id):
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        source_id = str(source_id) if source_id is not None else None

        df = getSourceFeedColumnsById(MetaEngine, source_id)
        result = df.loc[df.column_property == 'ds_attrib_name']

        if result.shape[0] == 0:
            return None
        else:
            return result.iloc[0].column_name

    except Exception as e:
        errorStr = 'ERROR (get_datasource_attrib_name_field_by_source_id)' + str(e)
        print(errorStr)
        raise


def get_datasource_attrib_value_field_by_source_id(MetaEngine, source_id):
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        source_id = str(source_id) if source_id is not None else None

        df = getSourceFeedColumnsById(MetaEngine, source_id)
        result = df.loc[df.column_property == 'ds_attrib_value']

        if result.shape[0] == 0:
            return None
        else:
            return result.iloc[0].column_name

    except Exception as e:
        errorStr = 'ERROR (get_datasource_attrib_value_field_by_source_id)' + str(e)
        print(errorStr)
        raise


def get_datasource_attrib_datatype_field_by_source_id(MetaEngine, source_id):
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        source_id = str(source_id) if source_id is not None else None

        df = getSourceFeedColumnsById(MetaEngine, source_id)
        result = df.loc[df.column_property == 'ds_attrib_datatype']

        if result.shape[0] == 0:
            return None
        else:
            return result.iloc[0].column_name

    except Exception as e:
        errorStr = 'ERROR (get_datasource_attrib_datatype_field_by_source_id)' + str(e)
        print(errorStr)
        raise


def get_datasource_natural_keys_by_source_id(MetaEngine, source_id):
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        source_id = str(source_id) if source_id is not None else None

        df = getSourceFeedColumnsById(MetaEngine, source_id)
        result = df.loc[df.column_property == 'ds_natural_key']
        result = result[['column_name', 'data_type', 'max_length', 'scale']]
        result = result.reset_index(drop=True)

        if result.shape[0] == 0:
            return None
        else:
            return result

    except Exception as e:
        errorStr = 'ERROR (get_datasource_natural_keys_by_source_id)' + str(e)
        print(errorStr)
        raise


def get_required_file_count_and_freq_by_batch_id(MetaEngine, p_batch_id, p_excl_no_row_staged_file):
    """Query meta for number of files received by source
then compare that frequency to time passed.

    :param MetaEngine(dbconnection):        the sql alchemy database connction
                                            on which this will run

    :param p_batch_id(int):                   batch id that the query will run on

    :param p_excl_no_row_staged_file(string):    Flag indicating whether or not to include
                                            files containing 0 row counts as viable
                                            files contributing to the batch

    :return resultSet(pandas df):           The returning values from the select query
                                            fired by the function
    """
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if p_batch_id is None:
            print('p_batch_id argument is required')
            exit(InvalidArgsCode)
        if p_excl_no_row_staged_file is None:
            print('p_excl_no_row_staged_file arguement is required')
            exit(InvalidArgsCode)
        p_batch_id = str(p_batch_id) if p_batch_id is not None else None
        p_excl_no_row_staged_file = str(p_excl_no_row_staged_file) if p_excl_no_row_staged_file is not None else None

        if p_excl_no_row_staged_file.upper() == 'N':
            sqlQuery = '''SELECT * FROM
                  (select s.source_id
                  ,s.source_code
                  ,MAX(bdf.batch_id) as batch_last_receiving_file
                  ,COALESCE(batch_count.current_batch_file_count, 0) as current_batch_file_count
                  ,s.receipt_frequency
                  ,expected_number_of_files
                  ,db.required_ind
                  from SOURCE s
                  INNER JOIN  DATA_OBJECT db
                  ON db.object_id = s.source_id
                  LEFT JOIN DATA_FILE df
                  ON df.object_id = db.object_id
                  LEFT JOIN BATCH_DATA_FILE bdf
                  ON bdf.file_id = df.file_id
                  LEFT JOIN (
                               select COALESCE(COUNT(df.file_id),0) as current_batch_file_count, s.source_id
                               from BATCH b
                               INNER JOIN BATCH_DATA_FILE bdf
                               ON b.batch_id = bdf.batch_id
                               INNER JOIN DATA_FILE df
                               ON bdf.file_id = df.file_id
                               INNER JOIN DATA_OBJECT db
                               ON df.object_id = db.object_id
                               INNER JOIN SOURCE s
                               ON db.object_id = s.source_id
                               where b.batch_id = {0}
                               group by s.source_id
                  ) batch_count
                  ON s.source_id = batch_count.source_id
                  LEFT JOIN (
                               select s.source_id,
                               CASE
                               WHEN UPPER(s.receipt_frequency) = 'DAILY' THEN CAST(EXTRACT(DAY FROM MAX(bdf.modified_date) - NOW()) as int)
                               WHEN UPPER(s.receipt_frequency) = 'WEEKLY' THEN CAST(EXTRACT(WEEK FROM MAX(bdf.modified_date) - NOW()) as int)
                               WHEN UPPER(s.receipt_frequency) = 'MONTHLY' THEN CAST(EXTRACT(MONTH FROM MAX(bdf.modified_date) - NOW()) as int)
                               WHEN UPPER(s.receipt_frequency) = 'QUARTERLY' THEN CAST(EXTRACT(QUARTER FROM MAX(bdf.modified_date) - NOW()) as int)
                               END AS expected_number_of_files
                               from BATCH b
                               INNER JOIN BATCH_DATA_FILE bdf
                               ON b.batch_id = bdf.batch_id
                               INNER JOIN DATA_FILE df
                               ON bdf.file_id = df.file_id
                               INNER JOIN DATA_OBJECT db
                               ON df.object_id = db.object_id
                               INNER JOIN SOURCE s
                               ON db.object_id = s.source_id
                               where b.batch_id < {0}
                               group by s.source_id, s.receipt_frequency
                  ) nonbatch_count
                  ON s.source_id = nonbatch_count.source_id
                  WHERE LTRIM(RTRIM(COALESCE(s.receipt_frequency,''))) != ''
                  AND db.required_ind ='Y'
                  AND s.source_type like '%%file%%'
                  group by s.source_id, source_code, batch_count.current_batch_file_count, s.receipt_frequency, expected_number_of_files, db.required_ind
                  ) s1 WHERE current_batch_file_count < expected_number_of_files;
                  '''.format(p_batch_id)

        elif p_excl_no_row_staged_file.upper() == 'Y':
            sqlQuery = '''SELECT * FROM
                (SELECT s.source_id
                ,s.source_code
                ,MAX(bdf.batch_id) AS batch_last_receiving_file
                ,COALESCE(batch_count.current_batch_file_count, 0) AS current_batch_file_count
                ,s.receipt_frequency
                ,expected_number_of_files
                ,db.required_ind
                FROM SOURCE s
                INNER JOIN  DATA_OBJECT db
                ON db.object_id = s.source_id
                LEFT JOIN DATA_FILE df
                ON df.object_id = db.object_id
                LEFT JOIN BATCH_DATA_FILE bdf
                ON bdf.file_id = df.file_id
                LEFT JOIN (
                             SELECT COALESCE(COUNT(df.file_id),0) AS current_batch_file_count, s.source_id
                             FROM BATCH b
                             INNER JOIN BATCH_DATA_FILE bdf
                             ON b.batch_id = bdf.batch_id
                             INNER JOIN DATA_FILE df
                             ON bdf.file_id = df.file_id
                             INNER JOIN DATA_OBJECT db
                             ON df.object_id = db.object_id
                             INNER JOIN SOURCE s
                             ON db.object_id = s.source_id
                             WHERE b.batch_id = {0}
                             AND COALESCE(df.stg_good_record_count,0) != 0
                             GROUP BY s.source_id
                ) batch_count
                ON s.source_id = batch_count.source_id
                LEFT JOIN (
                             SELECT s.source_id,
                             CASE
                             WHEN UPPER(s.receipt_frequency) = 'DAILY' THEN CAST(EXTRACT(DAY FROM MAX(bdf.modified_date) - NOW()) as int)
                             WHEN UPPER(s.receipt_frequency) = 'WEEKLY' THEN CAST(EXTRACT(WEEK FROM MAX(bdf.modified_date) - NOW()) as int)
                             WHEN UPPER(s.receipt_frequency) = 'MONTHLY' THEN CAST(EXTRACT(MONTH FROM MAX(bdf.modified_date) - NOW()) as int)
                             WHEN UPPER(s.receipt_frequency) = 'QUARTERLY' THEN CAST(EXTRACT(QUARTER FROM MAX(bdf.modified_date) - NOW()) as int)
                             END AS expected_number_of_files
                             from BATCH b
                             INNER JOIN BATCH_DATA_FILE bdf
                             ON b.batch_id = bdf.batch_id
                             INNER JOIN DATA_FILE df
                             ON bdf.file_id = df.file_id
                             INNER JOIN DATA_OBJECT db
                             ON df.object_id = db.object_id
                             INNER JOIN SOURCE s
                             ON db.object_id = s.source_id
                             WHERE b.batch_id < {0}
                             AND  COALESCE(df.stg_good_record_count,0) != 0
                             GROUP BY s.source_id, s.receipt_frequency
                ) nonbatch_count
                ON s.source_id = nonbatch_count.source_id
                WHERE LTRIM(RTRIM(COALESCE(s.receipt_frequency,''))) != ''
                AND  COALESCE(df.stg_good_record_count,0) != 0
                AND db.required_ind ='Y'
                AND s.source_type like '%%file%%'
                GROUP BY s.source_id, source_code, batch_count.current_batch_file_count, s.receipt_frequency, expected_number_of_files, db.required_ind
                ) s1 WHERE current_batch_file_count < expected_number_of_files;
            '''.format(p_batch_id)

        else:
            print('''p_excl_no_row_staged_file contains invalid value, must equal 'Y' or 'N' ''')

        resultSet = pd.read_sql(sqlQuery, MetaEngine)
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (get_required_file_count_and_freq_by_batch_id)' + str(e)
        print(errorStr)
        raise
