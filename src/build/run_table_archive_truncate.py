# $Id: run_table_archive_truncate.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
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
#  C.Palmer  2022-06-27    Added archive extension option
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

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-table_name','--table_name', help='Description', required=True)
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-archive_ext','--archive_ext', help='archive table name extension', required=False)
args = parser.parse_args()

table_name = args.table_name
schema_name = args.schema_name
batch_name = args.batch_name
archive_ext = args.archive_ext

#Validate Required Fields
if table_name is None:
    print('table_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'
if schema_name is None:
    schema_name = 'STG'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||---------run_table_archive_truncate.py----------||')
print('||-----')

process_name = 'run_table_archive_truncate.py'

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

#------------Table Attributes for Logging
if table_name != '':
    targetAttr = lkp.getTargetAttributesByName(MetaEngine, table_name)
    if targetAttr.shape[0] == 0:
        errorMSG = 'No Records Found in TARGET! Exiting...'
        print('|| ' + errorMSG)
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    target_id = targetAttr.tgt_object_id[0]
else:
    target_id = 0

if archive_ext is None:
    archive_table_name = ld.getTableArchive(table_name)
else:
    archive_table_name = table_name + '_' + str(archive_ext)

#------------Print
print('||     table_name = ' + str(table_name))
print('||     schema_name = ' + str(schema_name))
print('||     batch_name = ' + str(batch_name))
print('||     archive_ext = ' + str(archive_ext))
print('||     batch_id = ' + str(batch_id))
print('||     target_id = ' + str(target_id))
print('||     archive_table_name = ' + str(archive_table_name))


#------------Archive Table
print('|| 2. Archive Table')
print('||-----')

sqlQuery = ld.getCreateTableAsAll(schema_name, archive_table_name, schema_name, table_name)

print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('|| Result: ' + str(result))
print('||-----')

#------------Create New Table
print('|| 3. Create New Empty Table from Archive Table')
print('||-----')

sqlQuery = ld.getCreateTableAsEmpty(schema_name, table_name, archive_table_name)

print('|| SQL Query: ' + str(sqlQuery.strip()))
print('||-----')

result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

print('|| Result: ' + str(result))
print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for ' + table_name

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, target_id, None,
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
