# proces_mid_backout.py
##################
# SVN Properties #
##################
# $Rev: 890 $
# $Author: pclc0\ttran $
# $Date: 2018-05-17 10:01:04 -0400 (Thu, 17 May 2018) $
##################
import datetime
import mkpUpdateUtil as ud
import getLoadConfig as config

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

current_datetime = datetime.datetime.now()
current_datetime_table_str = current_datetime.strftime("%Y%m%d%H%M%S%f")
current_datetime_col_str = current_datetime.strftime("%Y-%m-%d %H:%M:%S")

db_engine = config.LoadEngine

# set all the table names
schema_name = 'MID'
node_table_name = 'NODE'
edge_table_name = 'EDGE'
master_table_name = 'MASTER'
lkp_master_table_name = 'LKP_MASTER'
prst_stage_table_name = 'PRST_STAGE_SOURCE_DATA'

print(('WARNING: Bad data MUST ALREADY be deleted out of  {}.{} table').format(schema_name, prst_stage_table_name))

##############################################################
print('||-----')
print(('||    Truncate edge: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.truncate_table(db_engine, schema_name, edge_table_name)
print('||-----')
print(('||    Truncate master: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.truncate_table(db_engine, schema_name, master_table_name)

##############################################################
print('||-----')
print(('||    Repopulating edges from prst stage data: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.repopulate_edge(db_engine, schema_name, edge_table=edge_table_name, prst_stage_table=prst_stage_table_name, node_table=node_table_name)
print('||-----')
print(('||    Deleting orphaned nodes: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.delete_orphaned_node(db_engine, schema_name, edge_table=edge_table_name, node_table=node_table_name)
print('||-----')
print(('||    Start populating on master: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.repopulate_master_table(db_engine, schema_name, master_table=master_table_name, edge_table=edge_table_name)
print('||-----')
print(('||    Start updating lkp_master, master_id_change:' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
ud.create_lkp_master(db_engine, schema_name, lkp_master_table=lkp_master_table_name, master_table=master_table_name, node_table=node_table_name)

print(('End process_mid_backout_from_date: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


