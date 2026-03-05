# $Id: run_create_view.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
##################
# SVN Properties #
##################
# $Rev: 1418 $
# $Author: PCLC0\ttran $
# $Date: 2019-12-17 12:28:34 -0500 (Tue, 17 Dec 2019) $
##################
##################
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-29    Initial Version
#  Y. Tawk   2022-01-30    Update variable name user to met_user
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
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

#   Flag for sending ISN into Master Key Process
isn_flag = 'Y'

###########################################  END HEADER

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-object_name','--object_name', help='Description', required=False)
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
parser.add_argument('-view_type','--view_type', help='Description', required=True)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

object_name = args.object_name
schema_name = args.schema_name
view_type = args.view_type
batch_name = args.batch_name

#Validate Required Fields
if view_type is None:
    print('view_type argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'
if schema_name is None:
    schema_name = 'STG'
if object_name is None:
    object_name = ''

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

cr_type = getLoadConfig.getEnv('cr_type')
if cr_type is None:
    cr_type = 'EE'
else:
    cr_type = str(cr_type).upper()

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||-------------run_create_view.py--------------||')
print('||-----')

process_name = 'run_create_view.py'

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
print('|| 1. Get Attributes of the Source')
print('||-----')

#------------batch Attribs
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Records Found in BATCH! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------source Attribs
if object_name != '' and object_name != 'cr_rekey_batch':
    sourceAttr = lkp.getSourceAttributesByName(MetaEngine, object_name)
    if sourceAttr.shape[0] == 0:
        errorMSG = 'No Records Found in Source! Exiting...'
        print('|| ' + errorMSG)
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    stg_table = sourceAttr.stage_name[0]
    cr_flag = sourceAttr.cr_flag[0]
else:
    stg_table = ''
    cr_flag = ''

#------------Print
print('||     object_name = ' + str(object_name))
print('||     schema_name = ' + str(schema_name))
print('||     batch_name = ' + str(batch_name))
print('||     batch_id = ' + str(batch_id))
print('||     view_type = ' + str(view_type))
print('||     stg_table = ' + str(stg_table))
print('||     cr_flag = ' + str(cr_flag))


#Get attributes from Metadata needed for process
print('|| 2. Get Create View Statement')
print('||-----')
mid_schema = 'MARTECH_MID_LOAD'
#Returns a String
sqlQuery = vw.getViewCreate(MetaEngine, batch_id, view_type, object_name, schema_name, stg_table, cr_flag, isn_flag, mid_schema, cr_type=cr_type)
print('|| Result: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 3. Execute Create View Statement')
print('||-----')
sql_list = sqlQuery.split(';')  # split the sql string out to support multiple statements
for sqlQuery in sql_list:
    if sqlQuery != '':
        print('|| Excuting: ' + str(sqlQuery))
        result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())
        print('|| Success!')
        print('||-----')

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for ' + object_name + ' on view_type=' + view_type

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

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN
