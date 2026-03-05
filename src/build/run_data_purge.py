# $Id: run_data_purge.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-06    Initial SF version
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
parser.add_argument('-purge_category','--purge_category', help='Description', required=True)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
args = parser.parse_args()

batch_name = args.batch_name
purge_category = args.purge_category

#Validate Required Fields
if purge_category is None:
    print('purge_category argument is required.  Valid options: target, party, stage')
    exit(InvalidArgsCode)

if purge_category.lower() not in ['target','party','stage']:
    print('purge_category value is invalid. Valid options: target, party, stage')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'purge_batch'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION

###############################################################################################  START MAIN

print('||-------------run_data_purge.py--------------||')
print('||-----')

process_name = 'run_data_purge.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print(('||     Process Name: ' + str(process_name)))
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

dbUser = getSqlConfig.getEnv('meta_user')
print(('|| connecting to database with user account: ' + dbUser))

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print(('||     process_id: ' + str(process_id)))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print(('||     process_log_id: ' + str(process_log_id)))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

# ------------Lookup Batch
batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)
if batch_id is None:
    print('|| Result: Failure')
    errorMSG = 'No active Batch found.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,batch_id)
    exit(InvalidArgsCode)
# ------------Print
print(('||     batch_name = ' + str(batch_name)))
print(('||     batch_id = ' + str(batch_id)))
print(('||     purge_category = ' + str(purge_category).lower()))
print('||-----')

##################### TARGET ########################
if purge_category.lower() == 'target':

    # Process Log Separately for Reporting
    sub_process_name = 'target_purge'
    sub_process_id = lkp.getProcessIdByProcessName(MetaEngine, sub_process_name)

    if sub_process_id is None or sub_process_id == 'None':
        sub_process_id = ins.insertProcess(MetaEngine, sub_process_name, None, None, None, None, None, None, None)

    #------------Get Purge Data for all TARGET
    print('|| 1. Get Purge Data for all TARGET')
    print('||-----')

    #------------Target Attributes
    tp = lkp.getTargetPurgeInfo(MetaEngine)
    if tp.shape[0] == 0:
        errorMSG = 'There are no TARGET records that require a Purge! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)

    for index, row in tp.iterrows():
        target_id = row.target_id
        schema = row.category.upper()  # schema is set from category field, TARGET table
        table = row.target_name.upper()
        purge_type = row.purge_type.upper()
        purge_column = row.purge_column.lower() if row.purge_column is not None else ''
        purge_max_length = row.purge_max_length
        purge_max_length_type = row.purge_max_length_type.upper()
        sqlQuery = ''
        sub_process_log_id = -1

        print('||-----')
        print(('|| Purge schema: ' + schema))
        print(('|| Purge table: ' + table))
        print(('|| purge_column: ' + purge_column))
        print(('|| purge_type: ' + purge_type))
        print(('|| purge_max_length: ' + str(purge_max_length)))
        print(('|| purge_max_length_type: ' + purge_max_length_type))

        if purge_type == 'DELETE':
            sub_process_log_id = ins.insertProcessLog(MetaEngine, sub_process_id, None, target_id, None, None, None,
                                                      None, None, None, None, None, 'RUNNING', None, None)
            print(('|| sub_process_log_id = ' + str(sub_process_log_id)))

            begin_cnt = ld.getRecordCount(LoadEngine, schema, table, None) # Get Begin Count

            delete_query = ld.getPurgeTargetDelete(LoadEngine, schema, table, purge_column, purge_max_length_type, purge_max_length)
            ld.execLoadDBQuery(LoadEngine, delete_query)

            end_cnt = ld.getRecordCount(LoadEngine, schema, table, None) # Get Final Count
            # Calc Deleted Count for Log
            deleted_cnt = begin_cnt - end_cnt
            print(('|| Deleted Count: ' + str(deleted_cnt)))

            process_message = completedStr + ': ' + schema + '.' + table + ' is deleted'
            print(('|| Message: ' + str(process_message)))
            # Update Sub Log
            upd.updateProcessLog(MetaEngine, sub_process_log_id, None, None, target_id, None, None, None, None, None, None,
                                 deleted_cnt, None, completedStr, process_message, batch_id)

        elif purge_type == 'TRUNCATE':
            # Get Max Date from Field/Table
            # If everything is too old, Truncate...else don't do anything
            truncate_result = ld.getPurgeTargetTruncate(LoadEngine, schema, table, purge_column, purge_max_length_type, purge_max_length)
            deleted_cnt = truncate_result['record_count']
            sqlQuery = truncate_result['sql']
            msg = truncate_result['msg']
            if sqlQuery != '':
                sub_process_log_id = ins.insertProcessLog(MetaEngine, sub_process_id, None, target_id, None, None, None,
                                                          None, None, None, None, None, 'RUNNING', None, None)
                print(('|| sub_process_log_id = ' + str(sub_process_log_id)))

                ld.execLoadDBQuery(LoadEngine, sqlQuery)
                print(('|| Deleted Count: ' + str(deleted_cnt)))
                process_message = completedStr + ': ' + msg
                print(('|| Message: ' + str(process_message)))
                # Update Sub Log
                upd.updateProcessLog(MetaEngine, sub_process_log_id, None, None, target_id, None, None, None, None,
                                     None, None, deleted_cnt, None, completedStr, process_message, batch_id)

        elif purge_type == 'DROP_ARCHIVE':
            # Get Date from Table Name
            # If Date is too old, Drop Archive Table...else don't do anything

            # Execute drop archive
            drop_archive_results = ld.getPurgeTargetDropArchive(LoadEngine, schema, table, purge_max_length_type, purge_max_length)
            if len(drop_archive_results) != 0:
                for drop_archive_result in drop_archive_results:
                    sub_process_log_id = ins.insertProcessLog(MetaEngine, sub_process_id, None, None, None, None,
                                                              None, None, None, None, None, None, 'RUNNING', None, None)
                    print(('|| sub_process_log_id = ' + str(sub_process_log_id)))
                    drop_archive_sql = drop_archive_result['sql']
                    drop_archive_table = drop_archive_result['table']
                    ld.execLoadDBQuery(LoadEngine, drop_archive_sql)
                    process_message = completedStr + ': ' + drop_archive_table + ' is dropped'
                    print(('|| Message: ' + str(process_message)))
                    # Update Sub Log
                    upd.updateProcessLog(MetaEngine, sub_process_log_id, None, None, None, None, None, None, None,
                                         None, None, None, None, completedStr, process_message, batch_id)
            else:
                print(('|| Drop Archive condition is not met. Table:' + table ))

        elif purge_type == 'DROP':
            # Get Max Date from Field/Table
            # If everything is too old, Drop the table...else don't do anything
            drop_result = ld.getPurgeTargetDrop(LoadEngine, schema, table, purge_column, purge_max_length_type,
                                        purge_max_length)
            drop_sql = drop_result['sql']
            if drop_sql != '':
                sub_process_log_id = ins.insertProcessLog(MetaEngine, sub_process_id, None, target_id, None, None, None,
                                                          None, None, None, None, None, 'RUNNING', None, None)
                print(('|| sub_process_log_id = ' + str(sub_process_log_id)))

                ld.execLoadDBQuery(LoadEngine, drop_sql)
                process_message = completedStr + ': ' + drop_result['msg']
                print(('|| Message: ' + str(process_message)))
                # Update Sub Log
                upd.updateProcessLog(MetaEngine, sub_process_log_id, None, None, target_id, None, None, None, None,
                                     None, None, None, None, completedStr, process_message, batch_id)

        print('||-----')


##################### STAGE ########################
elif purge_category.lower() == 'stage':
    # Process Log Separately for Reporting
    sub_process_name = 'stage_purge'
    sub_process_id = lkp.getProcessIdByProcessName(MetaEngine, sub_process_name)

    if sub_process_id is None or sub_process_id == 'None':
        sub_process_id = ins.insertProcess(MetaEngine, sub_process_name, None, None, None, None, None, None, None)

    # ------------Get Purge Data for all STAGE
    print('|| 1. Get Purge Data for all STAGE')
    print('||-----')

    # ------------Target Attributes
    sp = lkp.getFileSourcePurgeInfo(MetaEngine)
    if sp.empty:
        errorMSG = 'There are no DATA_FILE and SOURCE records that require a Purge! Exiting...'
        print(('|| ' + errorMSG))
        upd.updateProcessLog(MetaEngine, sub_process_id, None, None, None, None, None, None, None, None, None, None,
                             None, failedStr, errorMSG, None)
        exit(errorCode)

    for index, row in sp.iterrows():
        print('||-----')
        purge_type = row.purge_type.upper()
        print(('|| purge_type: ' + purge_type))
        purge_max_length = row.purge_max_length
        print(('|| purge_max_length: ' + str(purge_max_length)))
        purge_max_length_type = row.purge_max_length_type.upper()
        print(('|| purge_max_length_type: ' + purge_max_length_type))
        file_id = int(row.file_id)
        print(('|| file_id: ' + str(file_id)))
        file_received_date = row.file_received_date
        print(('|| file_received_date: ' + str(file_received_date)))
        schema = row.schema_name
        if ld.is_empty(schema):
            schema = 'stg'
        print(('|| schema: ' + schema))
        table = lkp.getStageTableName(MetaEngine, file_id).table_name[0]
        print(('|| table: ' + table))

        drop_result = ld.getPurgeStageDrop(LoadEngine, schema, table, file_received_date, purge_max_length_type, purge_max_length)
        drop_sql = drop_result['sql']

        if drop_sql != '':
            print(('|| drop_sql = ' + str(drop_sql)))
            sub_process_log_id = ins.insertProcessLog(MetaEngine, sub_process_id, None, None, None, None, None,
                                                      None, None, None, None, None, 'RUNNING', None, None)
            print(('|| sub_process_log_id = ' + str(sub_process_log_id)))

            print('|| Executing DROP')
            # dropping stage table and error table if found - Snowflake requires each sql to be executed individually
            drop_sql_list = drop_sql.split(';')
            for _sql in drop_sql_list:
                if _sql != '':
                    ld.execLoadDBQuery(LoadEngine, _sql)

            print('|| Updating Data File Status to Purged')
            upd.updateDataFile(MetaEngine, file_id, file_status='PURGED')

            process_message = completedStr + ': ' + drop_result['msg']
            print(('|| Message: ' + str(process_message)))
            # Update Sub Log
            upd.updateProcessLog(MetaEngine, sub_process_log_id, None, None, None, None, None, None, None, None,
                                 None, None, None, completedStr, process_message, batch_id)

        else:
            print(('|| Purge condition is not met. Stage table ' + table + 'is not dropped'))
###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||     process_log_id: ' + str(process_log_id))
print('||-----')
process_message = completedStr + ': ' + process_name
#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
    None, None, None, None, None, None,None, completedStr,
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

