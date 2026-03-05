#------------------------------------------------------------------------------
# $Id: run_id_changes.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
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
# C.Palmer  2022-06-29    Added functionality based on sql version
#                          cr type, site_id
# C.Palmer  2022-07-02    Initial Verison for Snowflake
# Y. Tawk   2022-01-30    Update variable name user to meta_user
#                         Update variable name database to meta_database
# C.Palmer  2023-02-17    Jira 5527 - fixed update statement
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
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
args = parser.parse_args()

batch_name = args.batch_name
schema_name = args.schema_name

#Validate Required Fields
if batch_name is None:
    batch_name = 'cr_id_change_batch'
if schema_name is None:
    schema_name = 'MDB'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

stg_schema = getLoadConfig.getEnv('stg_schema')
tgt_database = getLoadConfig.getEnv('database')
tgt_schema = getLoadConfig.getEnv('tgt_schema')

cr_type = getLoadConfig.getEnv('cr_type')
if cr_type is None:
    cr_type = 'KB'
else:
    cr_type = str(cr_type).upper()

###########################################  END ARGUMENT VALIDATION


###############################################################################################  START MAIN

print('||-------------run_id_change.py--------------||')
print('||-----')

process_name = 'run_id_change.py'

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

#------------Get Target View Details
print('|| 1. Get Target View Details')
print('||-----')

#------------Database Details for DMC scripts
sql_db = getSqlConfig.getEnv('meta_database')
sql_host = getSqlConfig.getEnv('host')

#------------Lookup Batch
batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)
if batch_id is None:
    print('|| Result: Failure')
    errorMSG = 'No active Batch found.'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,batch_id)
    exit(InvalidArgsCode)

#------------Print Variables
print('||     sql_db = ' + str(sql_db))
print('||     sql_host = ' + str(sql_host))
print('||     batch_id = ' + str(batch_id))
print('||     batch_name = ' + str(batch_id))
print('||     schema_name = ' + str(schema_name))
print('||-----')

#------------Target View Details
targetViews = lkp.getTargetViewAttribForIDChange(MetaEngine)
# combine indiv_id_change_col, add_id_change_col, and house_id_change_col into id_change_col
#df = targetViews[['indiv_id_change_col', 'mdb_table_name', 'id_change_table']]
#df.columns = ['id_change_col', 'mdb_table_name', 'id_change_table']
#add_df = targetViews[['add_id_change_col', 'mdb_table_name', 'id_change_table']]
#add_df.columns = ['id_change_col', 'mdb_table_name', 'id_change_table']
#hh_df = targetViews[['house_id_change_col', 'mdb_table_name', 'id_change_table']]
#hh_df.columns = ['id_change_col', 'mdb_table_name', 'id_change_table']
#df = df.append(add_df, ignore_index=True)
#df = df.append(hh_df, ignore_index=True)

#reassign targetViews to re-use existing code
#targetViews = df

#for x, y in targetViews.iterrows():
#    if not ld.is_empty(targetViews.id_change_col[x]) and not ld.is_empty(targetViews.mdb_table_name[x]) and not ld.is_empty(targetViews.id_change_table[x]):
#        sqlQuery = """
#            UPDATE """ + tgt_schema + """.""" + targetViews.mdb_table_name[x].lower() + """ a
#            SET a.""" + targetViews.id_change_col[x] + """ = id.new_id 
#            FROM """ + tgt_schema + """.""" + targetViews.id_change_table[x].lower() + """ id
#            WHERE a.""" + targetViews.id_change_col[x] + """ = id.old_id
#        """

for id_change_column_type in ['indiv_id_change_col', 'add_id_change_col', 'house_id_change_col', 'site_id_change_col']:
    # site_id_change_col may not be in TARGET_VIEW def of some projects
    if id_change_column_type in list(targetViews.keys()):

        # temp_df contains all tables that would have id_change applied for the current type
        temp_df = targetViews[[id_change_column_type, 'mdb_table_name', 'id_change_table']][targetViews[id_change_column_type] != ''][targetViews[id_change_column_type].notnull()]
        temp_df.columns = ['id_change_col', 'mdb_table_name', 'id_change_table']  # rename indiv/house/add/site_id_change_col to id_change_col

        if id_change_column_type == 'indiv_id_change_col':
            id_type = 'I'
        elif id_change_column_type == 'add_id_change_col':
            id_type = 'A'
        elif id_change_column_type == 'house_id_change_col':
            id_type = 'H'
        elif id_change_column_type == 'site_id_change_col':
            id_type = 'S'

        # loop through all mdb table
        for i, row in temp_df.iterrows():
            mdb_table_name = row.mdb_table_name.lower().strip()

            # KB id_change may not have batch_id and id_type in it
            id_change_table = row.id_change_table.lower().strip()

            # id_change can be a comma delim list such as 
            #     "bill_to_indiv_key, ship_to_indiv_key"
            id_change_col_list = row.id_change_col.split(',')  

            for id_change_column in id_change_col_list:
                print('||  mdb table:' + mdb_table_name + ' id change col:' + id_change_column)
                print('||-----')

                if not ld.is_empty(id_change_column):
                    sqlQuery = """
                            UPDATE """ + tgt_database + """.""" + tgt_schema + """.""" + mdb_table_name + """ t
                            SET t.""" + id_change_column + """ = idc.new_id
                            FROM (
                            SELECT old_id, new_id FROM """ + tgt_database + """.""" + tgt_schema + """.""" + id_change_table + """ i
                            JOIN """ +  tgt_database + """.""" + tgt_schema + """.""" + mdb_table_name + """ m
                            on i.old_id = m. """ + id_change_column


                    sqlQuery += """ AND id_type = '""" + id_type + """'"""

                    sqlQuery += """ ) idc
                            WHERE idc.old_id = t.""" + id_change_column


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

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN

