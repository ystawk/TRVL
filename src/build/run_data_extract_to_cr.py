##################
#------------------------------------------------------------------------------
# Script Name : run_data_extract_to_cr.py
# Purpose: Script to load cdi_input table  when using SF sharing
# Arguments: batch_name : Batch name to wait for
# Assumption: 1. view used to load BATCH_INPUTS should not contain the batch_id for CDI run
#                script will generate the batch_id
#                batch id format is : <meta_batch_id>R<dateformat><timeformat>
#                if no <dateformat><timeformat> provided. Script will default to %Y%m%d%H%M
#             2. A view should be created as <OBJECT_SCHEMA>.<OBJECT_NAME>_REQUESTS
#                View will hold the control file needed for CR Run.
#                View will load BATCH_REQUESTS TABLE.
#                View will consists of 1 column only CONTAINING the control json
#             
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  Y. Tawk   2022-04-24    Initial Version
#  C.Palmer  2022-04-26    Add arguement to skip the cntl file load
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import argparse
from sys import exit
from datetime import datetime
import pandas as pd
#Import ETL Framework Libraries
#   Load DB
import getLoadConfig
import getSqlConfig
from sqlalchemy import text

#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsLoadUtil as ld

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-extract_name','--extract_name', help='The name of the extract in the META table named EXTRACT_CONFIG', required=True)
parser.add_argument('-batch_name','--batch_name', help='The batch name, probably daily_update', required=False)
parser.add_argument('-skip_cntl','--skip_cntl', help='Set to Y the process will NOT load control (requests) table', required=False)
args = parser.parse_args()

## Set variables
extract_name = args.extract_name
batch_name = args.batch_name
skip_cntl = args.skip_cntl

#Validate Required Fields
if extract_name is None:
    print('extract_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'

if skip_cntl is None:
    skip_cntl = 'N'

# Initiate DB connection
MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

print('||-------------run_data_extract_to_cr.py--------------||')

process_name = 'run_data_extract_to_cr.py'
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
    #Get attributes from Metadata needed for process
    print('|| 1. Get Attributes of the Extract')
    print('||-----')
    extractAttr = lkp.getExtractAttributesByName(MetaEngine,extract_name)
    if extractAttr.shape[0] == 0:
        errorMSG = 'No Records Found in EXTRACT_CONFIG! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    extract_id = extractAttr.extract_id[0]
    extract_type = extractAttr.extract_type[0]
    target_schema = extractAttr.target_schema[0]
    target_object = extractAttr.target_object[0]
    object_schema = extractAttr.object_schema[0]
    object_name = extractAttr.object_name[0]
    date_format = extractAttr.date_format[0]
    time_format = extractAttr.time_format[0]
    #------------set things to upper if needed, removed the .upper() from above due to None having issues
    if object_schema is None or object_schema == '':
        print('|| object_schema is not set')
        exit(errorCode)
    if object_name is None or object_name == '':
        print('|| object_name is not set')
        exit(errorCode)
    if date_format is None or date_format == '':
        date_format = '%Y%m%d'
    if time_format is None or time_format == '':
        time_format = '%H%M'

    object_schema = object_schema.upper()
    object_name = object_name.upper()

    print('|| extract_id: ' + str(extract_id))
    print('|| extract_type: ' + str(extract_type))
    print('|| target_schema = ' + str(target_schema))
    print('|| target_object = ' + str(target_object))
    print('|| extract_name = ' + str(extract_name))
    print('|| process_id = ' + str(process_id))
    print('|| object_schema = ' + str(object_schema))
    print('|| object_name = ' + str(object_name))
    print('|| date_format = ' + str(date_format))
    print('|| time_format = ' + str(time_format))
    print('||-----')
    print('|| 2. Verify Necessary Data for Extract Type')
    print('||-----')

    # Check for extract_type = 'TABLE'
    if extract_type.upper() != 'TABLE':
        errorMSG = 'Extract Type of TABLE required! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    print('|| batch_name: ' + str(batch_name))
    print('||-----')
    print('|| 3. Get Attributes of the Batch')
    print('||-----')
    batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
    if batchAttr.shape[0] == 0:
        errorMSG = 'No Active Records Found in BATCH! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    batch_id = batchAttr.batch_id[0]
    print(('|| batch_id = ' + str(batch_id)))

    source = object_schema + '.' + object_name
    target = target_schema + '.' + target_object
    source_request = source + '_REQUESTS' #####
    dateformat = date_format + time_format
    
    print ('|| source: ' + source)
    print ('|| target: ' + target)
    print ('|| dateformat: ' + dateformat)
    print ('|| -------------------------------')
    print ('|| Starting Load of CDI Input')

    # set cr_batch
    print('||-----')
    print('|| 4. Build CR Batch Query')
    print('||-----')
    batch_time =  datetime.now().strftime(dateformat)
    cr_batch = str(batch_id) + 'R' + str(batch_time)

    sqlQuery =  """ INSERT INTO {0}
                    SELECT '{1}'
                         , *
                      FROM {2}
    """.format(target, cr_batch, source)
    
    print ('|| Batch Time is : ' + str(batch_time))
    print ('|| CR generated Batch is : ' + str(cr_batch))
    print('||-----')
    print('|| 5. Determine Record Count')
    print('||-----')
    record_count = ld.getRecordCount(LoadEngine=LoadEngine, sqlquery=source)
    print ('|| record_count is : ' + str(record_count))

    #------------
    print('|| 6. Insert Into EXTRACT_DATA_FILE')
    print('||-----')
    extract_file_id = ins.insert_extract_data_file(MetaEngine, extract_id, batch_id, target, 'REGISTERED', record_count)

    #------------
    print('|| 7. Execute Extract Statement')
    print('||-----')

    #Insert into BATCH_INPUT
    result = ld.execLoadDBQuery(LoadEngine,sqlQuery)
    
    result = 'BATCH_INPUT LOADED' if result.rowcount >= 0 else 'BATCH_INPUT NOT LOADED'
    print('|| Result: ' + str(result))
    print('||-----')

    if skip_cntl.upper() != 'Y': 
        # Load into BATCH_REQUESTS
        sqlQuery =  """ INSERT INTO {0}.BATCH_REQUESTS (BATCH_ID, CTL_OPTIONS)
                        SELECT '{1}'
                             , *
                          FROM {2}
        """.format(target_schema, cr_batch, source_request)

        result = ld.execLoadDBQuery(LoadEngine,sqlQuery)
    
    print('|| 8. Update EXTRACT_DATA_FILE')
    print('||-----')
    upd.update_extract_data_file(MetaEngine, extract_file_id, extract_id, batch_id, 'EXPORTED', record_count)

    process_status = completedStr
    process_message = completedStr + ': ' + process_name + ' for Extract (' + extract_name + ')'

    #Returns a string
    updateCount = upd.updateProcessLog(MetaEngine=MetaEngine, process_log_id=process_log_id, inserted_rows=record_count, status=process_status,
    status_message=process_message, batch_id=batch_id)

    print('|| -----')
    print('|| ----------------SUCCESS----------------||')
    print('|| -----')

except Exception as e:
    errorStr = '|| ATTENTION ATTENTION ATTENTION \n'
    errorStr += '|| Script failed\n'
    errorStr += '|| ERROR :' + str(e)
    print(errorStr)
    exit (errorCode)
