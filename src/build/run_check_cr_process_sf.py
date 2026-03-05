##################
#------------------------------------------------------------------------------
# Purpose: Script to run and check KB run is complete when using SF sharing
# Arguments: batch_name : Batch name to wait for
#            database : Database name for the CRKB Share
#            schema : Schema name for the CRKB share schema
#            Wait : Wait time in hours before force failing the job. Default is 4 hours.
# Assumption: Script will assume that the KB batch_ID for the KB run
#             always starts with with Meta batch_id
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  Y. Tawk   2023-04-24    Initial Version
#  C.Palmer  2023-04-26    Add process logging, change method to get batch_id
#  Y. Tawk   2023-08-13    Add DATEADD function to only look for past 30 minutes. Allowing same DLF batch ID multiple runs.
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import argparse
from sys import exit
import time
#Import ETL Framework Libraries
#   Meta
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load DB
import getLoadConfig
import getSqlConfig
import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=True)
parser.add_argument('-database','--database', help='Description', required=True)
parser.add_argument('-schema','--schema', help='Description', required=True)
parser.add_argument('-wait','--wait', help='Wait Time in hours before proces fails', required=False, default=4)
args = parser.parse_args()

## Set variables
batch_name = args.batch_name
share_database = args.database
share_schema = args.schema
wait = args.wait
wait_time = int(wait) * 3600
elapsed_time = int(0)

stg_schema = getLoadConfig.getEnv('stg_schema')
#Validate Required Fields
if batch_name is None:
    print('batch_name argument is required')
    exit(InvalidArgsCode)

if share_database is None:
    print('database argument is required')
    exit(InvalidArgsCode)

if share_schema is None:
    print('schema argument is required')
    exit(InvalidArgsCode)

# Initiate DB connection
LoadEngine = getLoadConfig.LoadEngine
MetaEngine = getSqlConfig.MetaEngine

print('||-------------run_check_cr_process_sf.py--------------||')
process_name = 'run_check_cr_process_sf.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print('|| Process Name: ' + str(process_name))
print('||-----')

dbUser = getSqlConfig.getEnv('meta_user')
print(('|| connecting to database with user account: ' + dbUser))

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

if process_id:
    print(('|| process_id: ' + str(process_id)))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('|| process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print(('|| process_log_id: ' + str(process_log_id)))
print('||-----')
###########################################  END STANDARD BEGIN PROCESS LOG BLOCK


try:
    print('||-----')
    print('|| Batch_name: ' + str(batch_name))
    batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
    if batchAttr.shape[0] == 0:
        errorMSG = 'No Active Records Found in BATCH! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    batch_id = batchAttr.batch_id[0]
    print('|| Batch_id = ' + str(batch_id))
    print('|| Waiting for KB Run')
    print('||-----')

    # Loop and Wait for Batch data to comeBack
    sqlQuery = """SELECT COUNT (1) AS result_count
                    FROM {0}.{1}.JOB_STATUS
                WHERE STARTSWITH(BATCH_ID,{2})
                    AND STATUS = 'RESULTS_UPLOADED'
                    AND UPDATED >= TIMEADD(MINUTE, - 60, CURRENT_TIMESTAMP)
    """.format(share_database, share_schema, batch_id)

    resultSet= pd.read_sql(sqlQuery, LoadEngine)
    result_count = resultSet.result_count[0]
    
    while result_count == 0:
        
        # Check if wait time is over 4 hours. Exit the process
        if elapsed_time > wait_time:
            print ('Waited for ' + str(wait) + ' hours')
            print ('Exiting with Error')
            exit (errorCode)

        print ('|| KB Run not complete. Sleeping for 10 minutes')
        sleep_time = int(600)
        time.sleep(sleep_time)
        ## Loop until count > 0
        sqlQuery = """SELECT COUNT (1) AS result_count
                        FROM {0}.{1}.JOB_STATUS
                WHERE STARTSWITH(BATCH_ID,{2})
                    AND STATUS = 'RESULTS_UPLOADED'
                    AND UPDATED >= TIMEADD(MINUTE, - 60, CURRENT_TIMESTAMP)
    """.format(share_database, share_schema, batch_id)

        resultSet= pd.read_sql(sqlQuery, LoadEngine)
        result_count = resultSet.result_count[0]
        elapsed_time += sleep_time
        
        
    print ('----------------------------------------------')
    print ('|| Kb Run is complete for Batch_ID : ' + str(batch_id))
    print ('|| Batch cycle can be resumed!')

    process_status = completedStr
    process_message = completedStr + ': ' + process_name + ' for Batch (' + str(batch_id) + ')'

    #Returns a string
    updateCount = upd.updateProcessLog(MetaEngine=MetaEngine, process_log_id=process_log_id, status=process_status, status_message=process_message, batch_id=batch_id)

    print('||-----')
    print('||----------------SUCCESS----------------||')
    print('||-----')

except Exception as e:
    errorStr = '|| ATTENTION ATTENTION ATTENTION \n'
    errorStr += '|| Script failed\n'
    errorStr += '|| ERROR :' + str(e)
    print(errorStr)
    exit (errorCode)
