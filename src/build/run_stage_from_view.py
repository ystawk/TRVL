#------------------------------------------------------------------------------
#  Name:
# $Id: run_stage_from_view.py  1403 2019-11-19 22:07:56Z PCLC0\ttran $
#
#  Purpose: 
#           - stage of the data is registered 
#           - stages data from a database object
#       
#           default:  a new stage is registered and staged into a new stage table
#
#           overwrite:  no    - default 
#                       one   - ensure a single stage of that object in the batch
#                               if there is an existing stage table, it is overwritten
#                              if it doesn't exist, the data is registered and staged 
#                       last  - force and overwrite of the last stage table from that object
#                               for the batch, If it doesn't exist, process returns an ERROR
#                               THIS option is for OPS reruns
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-02     Created for snowflake
#  Y.Tawk    2023-01-30     UPdate variable user to meta_user
#  Y.Tawk    2023-03-21     Allow incremental load from source views.
#  C.Palmer  2022-05-12     Jira 5540 - Add option to overwrite stage
#  Y.Tawk    2023-08-14     Add count from input view check for conditional registration / staging
#------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import argparse
from sys import exit
import os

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
import base64

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'
stage_table_temp_name = ''

###########################################  END HEADER


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-view_database','--view_database', help='Description', required=True)
parser.add_argument('-view_schema','--view_schema', help='Description', required=True)
parser.add_argument('-view_name','--view_name', help='Description', required=True)
parser.add_argument('-source_code','--source_code', help='Description', required=True)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-overwrite','--overwrite', help='Description', required=False)
args = parser.parse_args()

view_database = args.view_database
view_schema = args.view_schema
view_name = args.view_name
source_code = args.source_code
batch_name = args.batch_name
overwrite = args.overwrite

#################
if batch_name is None:
    batch_name = 'daily_update'

if overwrite is None:
    overwrite = 'no'
elif overwrite.lower() == 'one':
    overwrite = 'one'
elif overwrite.lower() == 'last':
    overwrite = 'last'
else:
    overwrite = 'no'


#################


MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

stage_db = getLoadConfig.getEnv('database')

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||-------------run_stage_from_view.py--------------||')
print('||-----')

process_name = 'run_stage_from_view.py'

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
print('|| 1. Get Open batch_id')
print('||-----')
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Active Records Found in BATCH! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#Get attributes from Metadata needed for process
print('|| 2. Get Attributes of the Source')
print('||-----')
#------------All Source-related Attribs
sourceAttr = lkp.getSourceAttributesByName(MetaEngine, str(source_code))
if sourceAttr.shape[0] == 0:
    errorMSG = 'No Records Found in SOURCE_FEED! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None, None, None, None, None, None, None, None,
                         failedStr, errorMSG, batch_id)
    exit(errorCode)

schema_name = sourceAttr.schema_name[0]
target_id = sourceAttr.target_object_id[0]
add_record_id_ind = sourceAttr.add_record_id_ind[0]
stage_name = sourceAttr.stage_name[0]
source_id = sourceAttr.object_id[0]
##YT20230321: INCREMENTAL DATA LOAD
column_name = sourceAttr.column_name[0]
input_sql = sourceAttr.input_sql[0]
last_pull_date = sourceAttr.last_pull_date[0]
##YT20230321
#------------Handle Nulls and Blanks and Logic
if schema_name is None or schema_name == '':
    schema_name = getLoadConfig.getEnv('stg_schema')
if add_record_id_ind is None:
    add_record_id_ind = 0

#------------Print

print('||     source_id = ' + str(source_id))
print('||     batch_id = ' + str(batch_id))
print('||     batch_name = ' + str(batch_name))
print('||     schema_name = ' + str(schema_name))
print('||     target_id = ' + str(target_id))
print('||     add_record_id_ind = ' + str(add_record_id_ind))
print('||     stage_name = ' + str(stage_name))
print('||     overwrite = ' + str(overwrite))
print('||     column_name = ' + str(column_name))
print('||     input_sql = ' + str(input_sql))
print('||     last_pull_date = ' + str(last_pull_date))

#------------Metadata Check
print('||-----')
print('|| 3. Check Metadata before proceeding...')
print('||-----')
if source_id is None:
    print('|| Result: Failure')
    errorMSG = 'There is no Source in DATA_OBJECT that matches the source_code.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None, None, None, None, None, None, None, None,
                         failedStr, errorMSG, batch_id)
    exit(InvalidArgsCode)
elif batch_id is None:
    print('|| Result: Failure')
    errorMSG = 'This file is not registered in an active Batch.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,batch_id)
    exit(InvalidArgsCode)
elif target_id is None:
    print('|| Result: Failure')
    errorMSG = 'This Source has a target defined in target_object_name that has no TARGET record.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,batch_id)
    exit(InvalidArgsCode)
elif (
        stage_name is None or
        stage_name == ''
    ):
    print('|| Result: Failure')
    errorMSG = 'This Source does not have a stage_name populated.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,batch_id)
    exit(InvalidArgsCode)
print('|| Result: Success')
print('||-----')


# Check if incoming view has data.
# Exit process if no data found in the view
input_count = ld.getRecordCount (LoadEngine=LoadEngine,database_name=view_database, schema_name=schema_name, object_name=view_name, input_sql= input_sql, last_pull_date= last_pull_date)

if input_count == 0:
    print ('|| No data found in the source input view. Exiting Staging process!')
    print('||-----')
    exit (successCode)
else:
    print ('|| Data found in the source input view. Proceeding to registration and Staging!')
    print('||-----')
    
register = 'Y'
#----------------Check Overwrite flag
if overwrite != 'no':

    #-- get the last data file stage for the batch

    print('||-------------------')
    print('|| 4. Overwrite Set - Lookup data file')
    print('||-------------------')
    batch_data_file = lkp.getLastBatchDataFileRecordBySourceId(MetaEngine, batch_name, source_id)
    if batch_data_file.shape[0] == 0:
        if overwrite == 'last':
            #-- ERROR  last option has to have a record
            errorMSG = 'No Existing Data File Found to Overwrite Staging! Exiting...'
            print('|| ' + errorMSG)
            upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
            exit(errorCode)

    else:
        #-- existing record(s) set the file id to stage 
        register = 'N'
        file_id = batch_data_file.file_id[0]
        print('||  Staging will overwrite file_id: ' + str(file_id))
        
#-- Set the file name for data file and process logging
filename = view_database + '.' + view_schema + '.' + view_name
print('|| filename = ' + filename)

#----------------Check register flag
if register == 'Y':

    #-- Need to Register the datafile

    print('||-------------------')
    print('|| 5a. Register on Data File')
    print('||-------------------')
    file_id = ins.insertDataFileSimple(MetaEngine,filename,source_id,None,None,None,'REGISTERED',None,None,None,None,None,None,None,None)
    print('||     file_id = ' + str(file_id))

    print('||-------------------')
    print('|| 5b. Insert into Batch Data File')
    print('||-------------------')
    ins.insertBatchDataFile(MetaEngine, batch_id, file_id)




print('||-------------------')
print('|| 6. Prep stage table')
print('||-------------------')
print('|| 6a. Get Stage Table Create Statement')
print('||-----')
tableName = lkp.getStageTableName(MetaEngine, file_id)
stage_table_name = tableName.table_name[0]

sqlCreateTable = ld.getStageTableCreate(MetaEngine, source_id, schema_name, stage_table_name, add_record_id_ind)
print('||     stage_table_name = ' + str(stage_table_name))
print('||-----')
print('|| Create SQL = ' + str(sqlCreateTable))
print('||-----')
print('|| 6b. Execute Stage Table Create Statement')
ld.execLoadDBQuery(LoadEngine, sqlCreateTable)
print('||-----')
print('|| Execute SQL Result: = success')


print('||-------------------')
print('|| 6c. Load view to stage table: ')
print('||-------------------')

sqlQuery = ld.getTableInsertAsSelectAll(MetaEngine, source_id, stage_db, schema_name, stage_table_name, view_database, view_schema, view_name, input_sql, last_pull_date)
print('''|| SQL TO BE EXECUTED:
{}'''.format(sqlQuery))
ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('||-----')
print('|| Execute SQL Result: = success')

print('|| 6d. Get staging count')
inserted_rows = ld.getRecordCount(LoadEngine, schema_name, stage_table_name)
print('|| inserted_rows = ' + str(inserted_rows))
print('||-----')
#if inserted_rows != 0:
#    print('|| 5e. Create index on stage table')
#    ccidx_sql = sst.create_clustered_columnstore_index(LoadEngine, schema_name, stage_table_name)
#    print('|| SQL = ' + str(ccidx_sql))

##YT20230321: INCREMENTAL DATA LOAD
if column_name is not None and column_name != '':
    print('|| 5e. Get last load date')
    max_load_date = ld.getMaxLoadDate(LoadEngine, schema_name, stage_table_name, column_name)
    print('|| max_load_date = ' + str(max_load_date))
    print('||-----')
    print('|| Update last Load Date')
    if max_load_date is not None:
        result = upd.updateSouceViewIncremental (MetaEngine, source_code, max_load_date)
        print('|| Result: ' + str(result))
##YT20230321: INCREMENTAL DATA LOAD

print('||-------------------')
print('|| 7. Capture process error and status')
print('||-------------------')

load_status = 'COMPLETED'
file_status = 'STAGED'
process_status = 'COMPLETED'
process_message = load_status + ': ' + process_name + ' for ' + filename

print('||     Inserted_Rows: ' + str(inserted_rows))
print('||     Load Status: ' + str(load_status))
print('||     File Status: ' + str(file_status))
print('||     Process Status: ' + str(process_status))
print('||     Process Message: ' + str(process_message))
print('||-----')

print('|| 8. Update data file')
result = upd.updateDataFile(MetaEngine, file_id, None, None, None, file_status, None, None, None, inserted_rows, None, inserted_rows, None, inserted_rows, None)
print('|| Result: ' + str(result))

# fail the process/EXIT ERROR if one of the bcp command fail
if load_status == 'FAILED':
    print('||-----')
    print('|| 99. End Process Log')
    print('||-----')
    print('||     Process Name: ' + str(process_name))
    print('||     process_log_id: ' + str(process_log_id))
    print('||     process_message: ' + process_message)
    upd.updateProcessLog(MetaEngine, process_log_id, None, source_id, target_id, file_id, None, None, None,
                         inserted_rows, None, None, None, process_status, process_message, batch_id)
    exit(InvalidArgsCode)


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, source_id, target_id, file_id,
    None, None, None, inserted_rows, None, None, None, process_status,
    process_message, batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

if process_status.upper() == 'FAILED':
    print('|| Result: Failure')
    print('|| ' + process_message)
    exit(errorCode)

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN
