# $Id: run_metadata_copy.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
##################
# SVN Properties #
##################
# $Rev: 1418 $
# $Author: PCLC0\ttran $
# $Date: 2019-12-17 12:28:34 -0500 (Tue, 17 Dec 2019) $
##################
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-29    Initial Version
#  Y. Tawk   2022-01-30    Update variable name user to met_user
#  Y. Tawk   2023-08-08    Update Load to SF to bypass SF limitation
#  A. White  2024-04-01    Add loops to insert stmt to split the dataframe into smaller chunks to avoid compilation error https://community.snowflake.com/s/article/maxi-expressions-exceeded
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import pandas as pd
import argparse
from sys import exit

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
#   Load DB
import getLoadConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsLoadUtil as ld
import opsViewUtil as vw

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

schema_name = args.schema_name
batch_name = args.batch_name

#Validate Required Fields
if batch_name is None:
    batch_name = 'daily_update'
if schema_name is None:
    schema_name = 'STG'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||---------run_metadata_copy.py----------||')
print('||-----')

process_name = 'run_metadata_copy.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

dbUser = getSqlConfig.getEnv('meta_user')
print('|| connecting to database with user account: ' + dbUser)

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print('||     process_id: ' + str(process_id))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print('||     process_log_id: ' + str(process_log_id))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

#Get attributes from Metadata needed for process
print('|| 1. Get Attributes of the Batch')
print('||-----')

#------------batch Attribs
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Records Found in BATCH! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------Print
print('||     schema_name = ' + str(schema_name))
print('||     batch_name = ' + str(batch_name))
print('||     batch_id = ' + str(batch_id))


#------------SOURCE Table from META
print('|| 2a. Drop SOURCE Table Query')
print('||-----')
sqlQuery = """

    DROP TABLE IF EXISTS """ + schema_name + """.META_SOURCE

    """

print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 2b. Drop SOURCE Table Execute')
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

for row in result:
                print('|| Result: ' + str(dict(row)))
print('||-----')

print('|| 2c. Get SOURCE Table Query')
print('||-----')

strSQL = """

    SELECT 
        source_id,
        source_code,
        stage_name as stg_table_prefix,
        sub_category as file_type,
        cr_rekey_flag
    FROM SOURCE

    """

print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 2d. Get SOURCE Table Execute')
print('||-----')

source_sql = pd.read_sql_query(strSQL, MetaEngine)

print('|| 2e. Push SOURCE to Target')
print('||-----')

##YT20230807 
# Method 1:
# to_sql method cannot be used with SF if schema contains more then 10k tables. Internal error
# track issue: https://github.com/snowflakedb/snowflake-sqlalchemy/issues/406
#result = source_sql.to_sql('META_SOURCE', LoadEngine, index=False, schema=schema_name)

# Method2:
target_table = 'META_SOURCE'
column_names = source_sql.columns.tolist()
column_dtypes = source_sql.dtypes.to_dict()
sqlQuery = """CREATE TABLE %s.%s (""" % (schema_name,target_table)

for column_name, dtype in column_dtypes.items():
    if dtype == 'int64':
        dtype = 'BIGINT' 
    elif dtype == 'float64':
        dtype = 'NUMBER(38,4)'
    else:
        dtype = 'VARCHAR(2000)'
    sqlQuery += str(column_name) + " " + str(dtype) + ","

sqlQuery = sqlQuery.rstrip(',')
sqlQuery += ")"

print ("|| Running Query: " + sqlQuery)

## Create Table Query:
result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

# Load the data
# AWHITE 20240401 added loop to split the dataframe into smaller chunks to avoid compilation error https://community.snowflake.com/s/article/maxi-expressions-exceeded
split_qty = 16384
num_loops = (source_sql.shape[0] // split_qty) + 1
print('|| count of meta_source: ' + str(source_sql.shape[0]))
print('|| number of loops: ' + str(num_loops))
split_start = 0
split_end = split_qty
counter = 0

while counter < num_loops:
    split_df = source_sql.iloc[split_start:split_end]
    print('|| record in split df: ' + str(split_df.shape[0]))
    ## End AWHITE 20240401

    # buil Insert query
    insertQuery = """ INSERT INTO %s.%s VALUES """ % (schema_name,target_table)
    for i, row in split_df.iterrows():# iterate through df records
        values='('
        for j in column_names: #iterate through the table columns to get values
            values += "'" + str(row[j]) + "',"
        values = values.rstrip(',') # values per line
        insertQuery += values + "),\n" # Final Insert statement to execute
    insertQuery = insertQuery.rstrip(',\n') + ';'
    print ('|| Insert statement to execute: ' + insertQuery)

    ## Insert Query:
    result = ld.execLoadDBQuery(LoadEngine, insertQuery.strip())
    for row in result:
                print('|| Result: ' + str(dict(row)))
    print('||-----')
    # ## End YT20230807 

    ## AWHITE 20240401
    split_start = split_start + split_qty
    split_end = split_end + split_qty
    counter = counter + 1
    ## End AWHITE 20240401

#------------DATA_FILE Table from META
print('|| 3a. Drop DATA_FILE Table Query')
print('||-----')
sqlQuery = """DROP TABLE IF EXISTS """ + schema_name + """.META_DATA_FILE"""

print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 3b. Drop DATA_FILE Table Execute')
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

for row in result:
                print('|| Result: ' + str(dict(row)))
print('||-----')

print('|| 3c. Get DATA_FILE Table Query')
print('||-----')

strSQL = """SELECT file_id,
                   filename,
                   object_id,
                   CAST(file_received_date as varchar(50)) as file_received_date
              FROM DATA_FILE
             WHERE file_status = 'STAGED'
    """

print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 3d. Get DATA_FILE Table Execute')
print('||-----')

data_file_sql = pd.read_sql_query(strSQL, MetaEngine)

print('|| 3e. Push DATA_FILE to Target')
print('||-----')

# Method1:
# result = data_file_sql.to_sql('META_DATA_FILE', LoadEngine, index=False, schema=schema_name)
## YT20230807 
# Method2:
target_table = 'META_DATA_FILE'
column_names = data_file_sql.columns.tolist()
column_dtypes = data_file_sql.dtypes.to_dict()
sqlQuery = """CREATE TABLE %s.%s (""" % (schema_name,target_table)

for column_name, dtype in column_dtypes.items():
    if dtype == 'int64':
        dtype = 'BIGINT' 
    elif dtype == 'float64':
        dtype = 'NUMBER(38,4)'
    else:
        dtype = 'VARCHAR(2000)'
    sqlQuery += str(column_name) + " " + str(dtype) + ","

sqlQuery = sqlQuery.rstrip(',')
sqlQuery += ")"

print ("|| Running Query: " + sqlQuery)

## Create Table Query:
result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

# Load the data
# AWHITE 20240401 added loop to split the dataframe into smaller chunks to avoid compilation error https://community.snowflake.com/s/article/maxi-expressions-exceeded
split_qty = 16384
num_loops = (data_file_sql.shape[0] // split_qty) + 1
print('|| count of meta_data_file: ' + str(data_file_sql.shape[0]))
print('|| number of loops: ' + str(num_loops))
split_start = 0
split_end = split_qty
counter = 0

while counter < num_loops:
    split_df = data_file_sql.iloc[split_start:split_end]
    print('|| record in split df: ' + str(split_df.shape[0]))
    ## End AWHITE 20240401

    # buil Insert query
    insertQuery = """ INSERT INTO %s.%s VALUES """ % (schema_name,target_table)
    for i, row in split_df.iterrows():# iterate through df records
        values='('
        for j in column_names: #iterate through the table columns to get values
            values += "'" + str(row[j]) + "',"
        values = values.rstrip(',') # values per line
        insertQuery += values + "),\n" # Final Insert statement to execute
    insertQuery = insertQuery.rstrip(',\n') + ';'
    print ('|| Insert statement to execute: ' + insertQuery)

    ## Insert Query:
    result = ld.execLoadDBQuery(LoadEngine, insertQuery.strip())
    for row in result:
                print('|| Result: ' + str(dict(row)))
    print('||-----')
    # ## End YT20230807 

    ## AWHITE 20240401
    split_start = split_start + split_qty
    split_end = split_end + split_qty
    counter = counter + 1
    ## End AWHITE 20240401

#------------BATCH_DATA_FILE Table from META
print('|| 4a. Drop BATCH_DATA_FILE Table Query')
print('||-----')
sqlQuery = """
    DROP TABLE IF EXISTS """ + schema_name + """.META_BATCH_DATA_FILE;
    """
for row in result:
                print('|| Result: ' + str(dict(row)))
print('|| 4b. Drop BATCH_DATA_FILE Table Execute')
print('||-----')
result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())
for row in result:
                print('|| Result: ' + str(dict(row)))
print('||-----')


print('|| 4c. Get BATCH_DATA_FILE Table Query')
print('||-----')

sqlQuery = """

SELECT  a.batch_id,
        b.file_id, 
        c.filename,
        d.stage_name || '_' || RIGHT('0000000000000' || CAST(b.file_id AS VARCHAR), 7) as stage_table_name,
        a.batch_name, 
        a.batch_type, 
        a.batch_status, 
        c.file_status,
        TO_CHAR(a.end_time, 'YYYYMMDD') as end_day,
        d.source_id,
        d.source_code
FROM batch a
JOIN batch_data_file b ON a.batch_id = b.batch_id
JOIN data_file c ON b.file_id = c.file_id
JOIN source d ON c.object_id = d.source_id

    """

print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 4d. Get BATCH_DATA_FILE Table Execute')
print('||-----')

batch_data_file_sql = pd.read_sql_query(sqlQuery, MetaEngine)

print('|| 4e. Push BATCH_DATA_FILE to Target')
print('||-----')

# Mehod 1
#result = batch_data_file_sql.to_sql('META_BATCH_DATA_FILE', LoadEngine, index=False,  schema=schema_name)
## YT20230807 
# Method2:
target_table = 'META_BATCH_DATA_FILE'
column_names = batch_data_file_sql.columns.tolist()
column_dtypes = batch_data_file_sql.dtypes.to_dict()
sqlQuery = """CREATE TABLE %s.%s (""" % (schema_name,target_table)

for column_name, dtype in column_dtypes.items():
    if dtype == 'int64':
        dtype = 'BIGINT' 
    elif dtype == 'float64':
        dtype = 'NUMBER(38,4)'
    else:
        dtype = 'VARCHAR(2000)'
    sqlQuery += str(column_name) + " " + str(dtype) + ","

sqlQuery = sqlQuery.rstrip(',')
sqlQuery += ")"

print ("|| Running Query: " + sqlQuery)

## Create Table Query:
result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

# Load the data
## AWHITE 20240401 added loop to split the dataframe into smaller chunks to avoid compilation error https://community.snowflake.com/s/article/maxi-expressions-exceeded
split_qty = 16384
num_loops = (batch_data_file_sql.shape[0] // split_qty) + 1
print('|| count of meta_batch_data_file: ' + str(batch_data_file_sql.shape[0]))
print('|| number of loops: ' + str(num_loops))
split_start = 0
split_end = split_qty
counter = 0

while counter < num_loops:
    split_df = batch_data_file_sql.iloc[split_start:split_end]
    print('|| record in split df: ' + str(split_df.shape[0]))
    ## End AWHITE 20240401

    # buil Insert query
    insertQuery = """ INSERT INTO %s.%s VALUES """ % (schema_name,target_table)
    for i, row in split_df.iterrows():# iterate through df records
        values='('
        for j in column_names: #iterate through the table columns to get values
            values += "'" + str(row[j]) + "',"
        values = values.rstrip(',') # values per line
        insertQuery += values + "),\n" # Final Insert statement to execute
    insertQuery = insertQuery.rstrip(',\n') + ';'
    print ('|| Insert statement to execute: ' + insertQuery)

    ## Insert Query:
    result = ld.execLoadDBQuery(LoadEngine, insertQuery.strip())
    for row in result:
                print('|| Result: ' + str(dict(row)))
    print('||-----')
    # ## End YT20230807

    ## AWHITE 20240401
    split_start = split_start + split_qty
    split_end = split_end + split_qty
    counter = counter + 1
    ## End AWHITE 20240401

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
    None, None, None, None, None, None, None, process_status,
    process_message, batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

##########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN
