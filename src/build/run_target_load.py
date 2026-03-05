# $Id: run_target_load.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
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
#  C.Palmer  2022-06-22    Updated use snowflake DMC SP
#  Y.Tawk    2023-01-25    Add parameter p_schema_stg
#                          Adjusted param value names when calling getSqlConfig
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

#   DMC Scripts as Library
import dmc_besting as dmc

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  END HEADER


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-target_name','--target_name', help='Description', required=True)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-stg_schema','--stg_schema', help='Description', required=False)
parser.add_argument('-tgt_schema','--tgt_schema', help='Description', required=False)
args = parser.parse_args()

target_name = args.target_name
batch_name = args.batch_name
stg_schema = args.stg_schema
tgt_schema = args.tgt_schema


#Validate Required Fields
if target_name is None:
    print('target_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

if stg_schema is None:
    stg_schema = getLoadConfig.stg_schema[0]
if tgt_schema is None:
    tgt_schema = getLoadConfig.tgt_schema[0]
# CAP - see if we can remove
dmc_path = getLoadConfig.dmc_path[0]

tgt_user = getLoadConfig.snowUser[0]
tgt_account = getLoadConfig.snowAccount[0]
tgt_db = getLoadConfig.snowDatabase[0]
schema = getLoadConfig.snowSchema[0]
warehouse = getLoadConfig.snowWarehouse[0]
meta_host = getSqlConfig.getEnv('host')
meta_db = getSqlConfig.getEnv('meta_database')
rekey_sub_category = getLoadConfig.getEnv('rekey_sub_category')

if stg_schema is None:
    stg_dataset = getLoadConfig.getEnv('stg_dataset')
else:
    stg_dataset = stg_schema

if tgt_schema is None:
    tgt_dataset = getLoadConfig.getEnv('tgt_dataset')
else:
    tgt_dataset = tgt_schema

###########################################  END ARGUMENT VALIDATION

###############################################################################################  START MAIN

print('||-------------run_target_load.py--------------||')
print('||-----')

process_name = 'run_target_load.py'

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


#------------Get Attributes of the Target/Source
print('|| 1. Get Attributes of the Target/Source')
print('||-----')

#------------Target Attributes
target_attrib = lkp.getTargetAttributesByName(MetaEngine, target_name)
if target_attrib.shape[0] == 0:
    errorMSG = 'No Records Found in TARGET_VIEW, TARGET, and/or DATA_OBJECT! Exiting...'
    print('|| ' + errorMSG)
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

vw_source_id = target_attrib.src_object_id[0]
source_id = target_attrib.source_id[0]
target_id = target_attrib.tgt_object_id[0]
source_code = target_attrib.source_code[0]
source_type = target_attrib.source_type[0]
view_name = target_attrib.view_name[0]
source_object_name = target_attrib.source_object_name[0]
stage_table_name = str(target_attrib.stage_table_name[0]).upper()  # force upper case
mdb_table_name = target_attrib.mdb_table_name[0]
full_refresh_ind = target_attrib.full_refresh_ind[0]
cr_ind = target_attrib.cr_ind[0]
archive_table_ind = target_attrib.archive_table_ind[0]
fact_or_dimension = target_attrib.fact_or_dimension[0]
dynamic_view_ind = target_attrib.dynamic_view_ind[0]
natural_key = target_attrib.natural_key[0]
order_by_cols = target_attrib.order_by_cols[0]
surrogate_key = target_attrib.surrogate_key[0]
generate_surr_key_ind = target_attrib.generate_surr_key_ind[0]
static_view_sql = target_attrib.static_view_sql[0]
archive_ret_copies = target_attrib.archive_ret_copies[0]  # not use anywhere
source_data_2_best = target_attrib.source_data_2_best[0]
partition_by_cols = target_attrib.partition_by_cols[0]
indiv_id_change_col = target_attrib.indiv_id_change_col[0]
add_id_change_col = target_attrib.add_id_change_col[0]
house_id_change_col = target_attrib.house_id_change_col[0]
site_id_change_col = target_attrib.site_id_change_col[0]
check_existing = target_attrib.check_existing[0]
replace_existing = target_attrib.replace_existing[0]
batch_table = target_attrib.batch_table[0]
id_change_table = target_attrib.id_change_table[0]
retain_col_list = target_attrib.retain_col_list[0]
drop_stg_tables = target_attrib.drop_stg_tables[0]
sub_category = target_attrib.sub_category[0]

if target_name == 'cr_rekey_batch':
    print('||----------------------------------------------------------------')
    print('||   THIS IS A REKEY BATCH...NO TARGET LOADS...ENDING SUCCESSFULLY')
    print('||----------------------------------------------------------------')
    exit(successCode)
elif batch_name == 'cr_rekey_batch' and sub_category.upper() != rekey_sub_category.upper():
    print('||--------------------------------------------------------------------------------------')
    print('||   THIS IS A REKEY BATCH...AND THIS TARGET IS NOT TO BE RELOADED...ENDING SUCCESSFULLY')
    print('||--------------------------------------------------------------------------------------')
    exit(successCode)


#------------Lookup Batch
batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)

#------------Print
print('||     meta_host = ' + str(meta_host))
print('||     meta_db = ' + str(meta_db))
print('||     stg_schema = ' + str(stg_schema))
print('||     tgt_schema = ' + str(tgt_schema))
print('||     dmc_path = ' + str(dmc_path))
print('||     tgt_user = ' + str(tgt_user))
print('||     tgt_account = ' + str(tgt_account))
print('||     tgt_db = ' + str(tgt_db))
print('||     schema = ' + str(schema))
print('||     warehouse = ' + str(warehouse))
print('||')
print('||     target_name = ' + str(target_name))
print('||     batch_name = ' + str(batch_name))
print('||     batch_id = ' + str(batch_id))
print('||     vw_source_id = ' + str(vw_source_id) + '(of the vw_stg_ view)')
print('||     target_id = ' + str(target_id))
print('||     source_code = ' + str(source_code))
print('||     source_type = ' + str(source_type))
print('||     view_name = ' + str(view_name))
print('||     source_object_name = ' + str(source_object_name))
print('||     stage_table_name = ' + str(stage_table_name))
print('||     mdb_table_name = ' + str(mdb_table_name))
print('||     full_refresh_ind = ' + str(full_refresh_ind))
print('||     cr_ind = ' + str(cr_ind))
print('||     archive_table_ind = ' + str(archive_table_ind))
print('||     fact_or_dimension = ' + str(fact_or_dimension))
print('||     dynamic_view_ind = ' + str(dynamic_view_ind))
print('||     natural_key = ' + str(natural_key))
print('||     order_by_cols = ' + str(order_by_cols))
print('||     surrogate_key = ' + str(surrogate_key))
print('||     generate_surr_key_ind = ' + str(generate_surr_key_ind))
print('||     static_view_sql = ' + str(static_view_sql))
print('||     archive_ret_copies = ' + str(archive_ret_copies))
print('||     source_data_2_best = ' + str(source_data_2_best))
print('||     partition_by_cols = ' + str(partition_by_cols))
print('||     indiv_id_change_col = ' + str(indiv_id_change_col))
print('||     add_id_change_col = ' + str(add_id_change_col))
print('||     house_id_change_col = ' + str(house_id_change_col))
print('||     site_id_change_col = ' + str(site_id_change_col))
print('||     check_existing = ' + str(check_existing))
print('||     replace_existing = ' + str(replace_existing))
print('||     batch_table = ' + str(batch_table))
print('||     id_change_table = ' + str(id_change_table))
print('||     retain_col_list = ' + str(retain_col_list))
print('||     drop_stg_tables = ' + str(drop_stg_tables))

#------------Validate File Status for Batch
print('|| 2. Validate File Status for Batch')
print('||-----')

if batch_name != 'cr_rekey_batch':
    if source_type == 'file':
        batch_data_file = lkp.getBatchDataFileRecordBySourceCode(MetaEngine, batch_name, source_id)
        if batch_data_file.shape[0] == 0:
            process_message = 'SUCCESS: No file for this source in current batch.'
            process_status = completedStr
            print('|| ' + process_message)
            upd.updateProcessLog(MetaEngine, process_log_id, None, source_id, target_id, None, None, None, None,
                                 None, None, None, None, process_status, process_message, batch_id)
            print('||-----')
            print('||----------------SUCCESS----------------||')
            print('||-----')
            exit(successCode)

        else:
            print('|| New files are found for this feed. Proceeding with creating view')
    else:
        print('|| This feed is not file driven. Proceeding with creating view')
else:
    print('|| This run is a cR-KB Rekey Batch, so no file check. Proceeding with creating view')

print('||-----')


#------------Build Create View Statement
print('|| 3. Build Create View Statement')
print('||-----')

if dynamic_view_ind == 'Y':
    if fact_or_dimension != 'COPY':
        override = lkp.getTargetViewColumnOverride(MetaEngine, view_name, target_id)
        tgt_cols = ld.getObjectColumns(LoadEngine, tgt_schema, target_name)
        vw_cols = ld.getObjectColumns(LoadEngine, stg_schema, source_object_name)

        df1 = tgt_cols.merge(vw_cols,left_on='column_name_upper',right_on='column_name_upper',how='left',suffixes=('_tgt','_stg'))
        build_cols = df1.merge(override,left_on='column_name_upper',right_on='column_name_upper',how='left',suffixes=('','_over'))

        sql_query = ld.getLoadViewCreate(build_cols, cr_ind, stg_schema, tgt_schema, source_object_name, view_name, process_log_id, natural_key)
        print(('||     cr_ind: ' + str(cr_ind)))
        print(('||     stg_dataset: ' + str(stg_dataset)))
        print(('||     tgt_dataset: ' + str(tgt_dataset)))
        print(('||     stg_schema: ' + str(stg_schema)))
        print(('||     tgt_schema: ' + str(tgt_schema)))
        print(('||     source_object_name: ' + str(source_object_name)))
        print('||     natural_key = ' + str(natural_key))


    else:
        vw_cols = ld.getObjectColumns(LoadEngine, stg_schema, source_object_name)
        sql_query = ld.getCopyViewCreate(vw_cols, stg_schema, source_object_name, view_name, process_log_id)
else:
    sql_query = ld.getLoadStaticViewCreate(stg_schema, view_name, process_log_id, static_view_sql)

# Returns a string
result = ld.execLoadDBQuery(LoadEngine, sql_query)
print('|| Result: ' + str(sql_query))
print('||-----')

#------------Archive if Requested
print('|| 4. Archive if Requested')
print('||-----')
if archive_table_ind == 'Y':
    archive_target_name = ld.getTableArchive(target_name)
    archive_sql = ld.getCreateTableAsAll(stg_schema, archive_target_name, tgt_schema, target_name) ## YTAWK 2022-01-24 change table owner to STG instead of MDB
    result = ld.execLoadDBQuery(LoadEngine, archive_sql)
    print('|| Result: ' + str(archive_sql))
    print('||-----')
else:
    print('|| Result: No Archiving Requested')
    print('||-----')


#------------Branch based on value of fact_or_dimension
if fact_or_dimension == 'COPY':
    #------------Create Table from View in Step 3
    print('|| 5. Create Table from View in Step 3')
    print('||-----')
    copy_sql = ld.getCreateTableAsAll(tgt_schema, target_name, stg_schema, view_name)
    result = ld.execLoadDBQuery(LoadEngine, copy_sql)
    print('|| Result: ' + str(copy_sql))
    print('||-----')


else:
    #-------------Create DBA Stage Table from View in Step 3
    print('|| 5a. Create DBA Stage Table from View in Step 3')
    print('||-----')
    copy_sql = ld.getCreateTableAsAll(stg_schema, stage_table_name, stg_schema, view_name) ## YTAWK 2022-01-24 change table owner to STG instead of MDB
    result = ld.execLoadDBQuery(LoadEngine, copy_sql)
    print('|| Result: ' + str(copy_sql))
    print('||-----')

    print('|| 5b. Call DMC Scripts')
    print('||-----')

    process_cmd = ''

#    if fact_or_dimension == 'DIMENSION':
#        dmc.run_dmc(MetaEngine=MetaEngine, schema_name=tgt_schema, table_name=target_name, natural_key=natural_key,
#                partition_by_cols=partition_by_cols, order_by_cols=order_by_cols, truncate=full_refresh_ind,
#                source_data_2_best=source_data_2_best, generate_surr_key=generate_surr_key_ind,
#                surrogate_key=surrogate_key, id_change_table=id_change_table, indiv_id_change_col=indiv_id_change_col,
#                retain_col_list=retain_col_list, add_id_change_col=add_id_change_col,
#                house_id_change_col=house_id_change_col, drop_stg_tables=drop_stg_tables,
#                replace_existing=replace_existing)
#    if fact_or_dimension == 'FACT':
#        dmc.run_dmc(MetaEngine=MetaEngine, schema_name=tgt_schema, table_name=target_name, natural_key=natural_key,
#                partition_by_cols=partition_by_cols, order_by_cols=order_by_cols, truncate=full_refresh_ind,
#                source_data_2_best=source_data_2_best, generate_surr_key=generate_surr_key_ind,
#                surrogate_key=surrogate_key, id_change_table=id_change_table, indiv_id_change_col=indiv_id_change_col,
#                retain_col_list=retain_col_list, add_id_change_col=add_id_change_col,
#                house_id_change_col=house_id_change_col, drop_stg_tables=drop_stg_tables,
#                replace_existing=replace_existing)

    dmc.run_dmc(dbEngine=LoadEngine, schema_name=tgt_schema, table_name=target_name, truncate=full_refresh_ind, source_data_2_best=source_data_2_best, natural_key=natural_key
, generate_surr_key=generate_surr_key_ind, surrogate_key=surrogate_key, retain_col_list=retain_col_list, replace_existing=replace_existing, partition_by_cols=partition_by_cols
, order_by_cols=order_by_cols, id_change_table=id_change_table, indiv_id_change_col=indiv_id_change_col, add_id_change_col=add_id_change_col, house_id_change_col=house_id_change_col
, site_id_change_col=site_id_change_col,drop_stg_tables=drop_stg_tables, schema_stg=stg_schema) ## ytawk 2022-01-24 added schema_stg param



#------------
print('|| 6. Collect Load Statistics')
print('||-----')
load_stats = ld.getTableStats(LoadEngine, tgt_schema, target_name, process_log_id)

if load_stats.shape[0] == 0:
    errorMSG = 'WARNING!  Table is empty! '
    print('|| ' + errorMSG)

inserted_rows = load_stats.insert_cnt[0]
updated_rows = load_stats.update_cnt[0]
process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for ' + target_name

print('||     Inserted_Rows: ' + str(inserted_rows)) 
print('||     Updated Rows: ' + str(updated_rows))
print('||     Process Status: ' + str(process_status))
print('||     Process Message: ' + str(process_message))
print('||-----')


###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, vw_source_id, target_id, None,
    None, None, None, inserted_rows, updated_rows, None, None, process_status,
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

