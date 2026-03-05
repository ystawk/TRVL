#------------------------------------------------------
#-- run_create_user_view.py
#--
#-- creates a view on a existing table of all the columns
#-- 
#-- this could be used for consumption views 
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-2     Created for snowflake
#  Y. Tawk   2022-01-30    Update variable name user to met_user
#------------------------------------------------------------------------------

###########################################  START HEADER
#Import needed Utilities
import pandas as pd
import argparse
from sys import exit
import datetime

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

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER
###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-tgt_object','--tgt_object', help='Target Object', required=True)
parser.add_argument('-tgt_schema','--tgt_schema', help='Target Schema', required=True)
parser.add_argument('-view_name','--view_name', help='View Name', required=True)
parser.add_argument('-view_schema','--view_schema', help='View schema', required=False)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

tgt_object = args.tgt_object
tgt_schema = args.tgt_schema
view_name = args.view_name
view_schema = args.view_schema
batch_name = args.batch_name

#Validate Required Fields
if tgt_object is None:
    print('tgt_object argument is required')
    exit(InvalidArgsCode)

if tgt_schema is None:
    print('tgt_schema argument is required')
    exit(InvalidArgsCode)

if view_name is None:
    print('view_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'
if view_schema is None:
    view_schema = tgt_schema


MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###############################################################################################  START MAIN

print('||---------run_create_user_view.py----------||')
print('||-----')

process_name = 'run_create_user_view.py'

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
#------------batch Attribs
batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Records Found in BATCH! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------ Print Args
print('||     tgt_object = ' + str(tgt_object))
print('||     tgt_schema = ' + str(tgt_schema))
print('||     view_name = ' + str(view_name))
print('||     view_schema = ' + str(view_schema))
print('||     batch_id = ' + str(batch_id))
print('||     batch_name = ' + str(batch_name))


print('|| 1. Build Create View Statement')
print('||-----')

sqlQuery = """

        CREATE OR REPLACE VIEW """ + view_schema + """.""" + view_name + """
        AS SELECT * FROM """ + tgt_schema + """.""" + tgt_object 


print('|| SQL Statement: ' + str(sqlQuery.strip()))
print('||-----')

print('|| 2. Execute Create View Statement')
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('||-----')
print('|| Result: ' + str(result))
print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for ' + view_schema + '.' + view_name + ' on object= ' + tgt_schema + '.' + tgt_object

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

