#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  Y.Tawk    2023-05-15    Initial Version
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
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

batch_name = args.batch_name

if batch_name is None:
    batch_name = 'daily_update'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

stg_schema = getLoadConfig.stg_schema[0]
warehouse = getLoadConfig.snowWarehouse[0]
cdi_input_prefix = getLoadConfig.getEnv('cdi_input_prefix')
meta_host = getSqlConfig.getEnv('host')
meta_db = getSqlConfig.getEnv('meta_database')


###########################################  END ARGUMENT VALIDATION

###############################################################################################  START MAIN

print('||-------------run_load_cdi_input_tables.py--------------||')
print('||-----')

process_name = 'run_load_cdi_input_tables.py'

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


print('|| 1. Get CR Sources')
print('||-----')

#------------Target Attributes
cdi_sources = lkp.getCDISources(MetaEngine)
if cdi_sources.shape[0] == 0:
    errorMSG = 'No Records Found in SOURCE Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)


#------------Lookup Batch
batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)

#------------Print
print('||     meta_host = ' + str(meta_host))
print('||     meta_db = ' + str(meta_db))
print('||     meta_user = ' + str(dbUser))
print('||     stg_schema = ' + str(stg_schema))
print('||     cdi_input_prefix = ' + str(cdi_input_prefix))
print('||     warehouse = ' + str(warehouse))
print('||     batch_name = ' + str(batch_name))
print('||     batch_id = ' + str(batch_id))

#------------Validate File Status for Batch
print('|| 2. Load CDI input data for Batch')
print('||-----')

vw_name_prefix = 'VW__STG_'
cdi_input_suffix = '_CDI_INPUT'
for index, row in cdi_sources.iterrows():
    source_code = str(row['source_code'])
    cdi_input_view = stg_schema + '.' + vw_name_prefix + source_code + cdi_input_suffix
    cdi_input_table = stg_schema + '.' + cdi_input_prefix + source_code + cdi_input_suffix
    print ('|| Loading CDI Input Table for source : ' + source_code)
    print ('|| CDI Input source View is : ' + cdi_input_view)
    print ('|| CDI Input source Table is : ' + cdi_input_table)

    sqlQuery = 'CREATE OR REPLACE TABLE ' + cdi_input_table + ' AS SELECT * FROM ' + cdi_input_view
    
    # Returns a string
    result = ld.execLoadDBQuery(LoadEngine, sqlQuery)
    print ('|| Result: ' + str(sqlQuery))
    print ('|| CDI Input Table loaded successfully for source : ' + source_code)
    print ('|| -----')

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

#Returns a string
process_status = 'Completed'
process_message = process_status + ': ' + process_name + ' for CDI_INPUT tables'
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, process_id, None, None, None,
    None, None, None, None, None, None, None, process_status, process_message, batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

# ###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

# ###############################################################################################  END MAIN

