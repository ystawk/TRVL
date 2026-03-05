# $Id: run_party_rekey_load.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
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
#  C.Palmer  2022-06-23    Updated - removed opsFileUtil, Added cr_type logic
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
#import opsFileUtil as f

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-view_name','--view_name', help='Description', required=True)
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
args = parser.parse_args()

batch_name = args.batch_name
view_name = args.view_name
schema_name = args.schema_name

#Validate Required Fields
if view_name is None:
    print('view_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'cr_rekey_batch'
if schema_name is None:
    schema_name = 'STG'

if batch_name != 'cr_rekey_batch':
    print('||-------------------------------------------------------')
    print('||   THIS IS NOT A REKEY BATCH...ENDING SUCCESSFULLY')
    print('||-------------------------------------------------------')
    exit(successCode)

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

cr_type = getLoadConfig.getEnv('cr_type')
if cr_type is None:
    cr_type = 'EE'
else:
    cr_type = str(cr_type).upper()

###########################################  END ARGUMENT VALIDATION




###############################################################################################  START MAIN

print('||-------------run_party_rekey_load.py--------------||')
print('||-----')

process_name = 'run_party_rekey_load.py'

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

#------------Get Party cR Details
print('|| 1. Get Party cR Details')
print('||-----')

#------------Party Details
fileAttr = lkp.getPartyDetails(MetaEngine, batch_name, cr_type)
if fileAttr.shape[0] == 0:
    errorMSG = 'No Records Found in DATA_FILE for Party cR Output! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

file_id = fileAttr.file_id[0]
batch_id = fileAttr.batch_id[0]

table_name = 'PARTY_CR_' + str(file_id).zfill(7)
new_table_name = table_name + '_NEW'
rekey_table_name = table_name + '_REKEY'

#------------Print Variables
print('||     file_id = ' + str(file_id))
print('||     batch_id = ' + str(batch_id))
print('||     table_name = ' + str(table_name))
print('||     schema_name = ' + str(schema_name))
print('||     view_name = ' + str(view_name))
print('||-----')


#------------Create a New Party cR Table
print('|| 2. Create a New Party cR Table')
print('||-----')

sqlQuery = ld.getCreateTableAsAll(schema_name, new_table_name, schema_name, view_name)

print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('|| Result: ' + str(result))
print('||-----')


#------------Rename Party Table to Rekey
print('|| 3. Rename Party Table to Rekey')
print('||-----')

sqlQuery = ld.getRenameTable(schema_name, table_name, rekey_table_name)

print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

ld.execTableDrop(LoadEngine, schema_name, rekey_table_name)
result = ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('|| Result: ' + str(result))
print('||-----')


#------------Rename New Party Table
print('|| 4. Rename New Party Table')
print('||-----')

sqlQuery = ld.getRenameTable(schema_name, new_table_name, table_name)

print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery)

print('|| Result: ' + str(result))
print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for Party cR (' + table_name + ')'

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

