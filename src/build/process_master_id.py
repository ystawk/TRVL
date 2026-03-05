# process_master_id.py
##################
# SVN Properties #
##################
# $Rev: 1407 $
# $Author: PCLC0\ttran $
# $Date: 2019-11-21 09:45:13 -0500 (Thu, 21 Nov 2019) $
#################
import datetime
import argparse
import mkpUpdateUtil as ud
import getLoadConfig as config
import pandas as pd

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


current_datetime = datetime.datetime.now()
current_datetime_table_str = current_datetime.strftime("%Y%m%d%H%M%S%f")
current_datetime_col_str = current_datetime.strftime("%Y-%m-%d %H:%M:%S")

parser = argparse.ArgumentParser()
parser.add_argument('-stage_table_name', '--stage_table_name', help='Description', required=True)
parser.add_argument('-debug', '--debug', help='Description', required=False, default=False)
args = parser.parse_args()
stage_table_name = args.stage_table_name
debug = args.debug

# set all the table names
schema_name = 'MARTECH_MID_LOAD'
node_table_name = 'NODE'
edge_table_name = 'EDGE'
master_table_name = 'MASTER'
lkp_master_table_name = 'LKP_MASTER'
prst_stage_table_name = 'PRST_STAGE_SOURCE_DATA'

# set temporary working tables that would be dropped after each run
new_edge_working_table = 'NEW_EDGE___TEMP' + current_datetime_table_str
db_engine = config.LoadEngine

# converted bq views to bq table
sqlQuery = "SHOW VIEWS LIKE '" + stage_table_name + "' IN " + schema_name + ";"
view_result = pd.read_sql(sqlQuery, db_engine)
if not view_result.empty:
    view_name = stage_table_name
    stage_table_name = view_name + '_tbl'
    print('     ----')
    print(('     {} is NOT a table. Create a physical table {} from {}: '.format(view_name, stage_table_name, view_name)))
    sqlQuery = "CREATE OR REPLACE TABLE " + schema_name + "." + stage_table_name + " AS SELECT * FROM " + schema_name + "." + view_name + ";"
    print(sqlQuery)
    ud.executeQuery(db_engine, sqlQuery)

print('----')
print(('Start inserting new node: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.insert_node_table(db_engine, schema_name, node_table=node_table_name, stage_table=stage_table_name, current_datetime=current_datetime_col_str)
print('----')
print(('Start creating new edge: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.create_new_edge_table(db_engine, schema_name, new_edge_table=new_edge_working_table, stage_table=stage_table_name, node_table=node_table_name)
print('----')
print(('Start inserting into edge: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.insert_edge_table(db_engine, schema_name, edge_table=edge_table_name, new_edge_table=new_edge_working_table, current_datetime=current_datetime_col_str)
print('----')
print(('Start assigning master_id process: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.update_master_table(db_engine, schema_name, new_edge_table=new_edge_working_table, master_table=master_table_name, edge_table=edge_table_name, current_datetime=current_datetime_col_str)
print('----')
print(('Start updating master_flag on node:' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.update_node_master_flag(db_engine, schema_name, master_table=master_table_name, node_table=node_table_name)
print('----')
print(('Start updating lkp_master:' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.create_lkp_master(db_engine, schema_name, lkp_master_table=lkp_master_table_name, master_table=master_table_name, node_table=node_table_name)
print('----')
print(('Start adding source data into persistent stage: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.insert_prst_stage_table(db_engine, schema_name, stage_table=stage_table_name, prst_stage_table=prst_stage_table_name, current_datetime=current_datetime_col_str)
# drop working tables
if not debug:
    print('----')
    print(('Start droping working table: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    ud.drop_table(db_engine, schema_name, new_edge_working_table)
print('----')
print(('End process_master_id.py: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))



