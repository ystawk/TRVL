#ops_end_process_log.py
#   $Id: ops_end_process_log.py 1525 2023-01-11 00:48:08Z pclc0\capalmer $: $Revision: 1525 $
import sqlalchemy as sa
import argparse
import pandas as pd

import getSqlConfig 
import opsLookupUtil
import opsInsertUtil
import opsUpdateUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

parser = argparse.ArgumentParser()
parser.add_argument('-process_log_id','--process_log_id', help='Description', required=True)
parser.add_argument('-src_file_id','--src_file_id', help='Description', required=False, default=None)
parser.add_argument('-tgt_file_id','--tgt_file_id', help='Description', required=False, default=None)
parser.add_argument('-source_id','--source_id', help='Description', required=False, default=None)
parser.add_argument('-target_id','--target_id', help='Description', required=False, default=None)
parser.add_argument('-process_execute_id','--process_execute_id', help='Description', required=False, default=None)
parser.add_argument('-inserted_rows','--inserted_rows', help='Description', required=False, default=None)
parser.add_argument('-updated_rows','--updated_rows', help='Description', required=False, default=None)
parser.add_argument('-deleted_rows','--deleted_rows', help='Description', required=False, default=None)
parser.add_argument('-error_row_count','--error_row_count', help='Description', required=False, default=None)
parser.add_argument('-status','--status', help='Description', required=False, default=None)
parser.add_argument('-status_message','--status_message', help='Description', required=False, default=None)
parser.add_argument('-batch_id','--batch_id', help='Description', required=False, default=None)
args = parser.parse_args()

process_log_id = args.process_log_id
src_file_id = args.src_file_id
tgt_file_id = args.tgt_file_id
source_id = args.source_id
target_id = args.target_id
process_execute_id = args.process_execute_id
inserted_rows = args.inserted_rows
updated_rows = args.updated_rows
deleted_rows = args.deleted_rows
error_row_count = args.error_row_count
status = args.status
status_message = args.status_message
batch_id = args.batch_id

if process_log_id is None:
    print("process_log_id argument is required")
    exit(InvalidArgsCode)

if source_id == "None":
    source_id = None
if target_id == "None":
    target_id = None
if src_file_id == "None":
    src_file_id = None
if tgt_file_id == "None":
    tgt_file_id = None
if process_execute_id == "None":
    process_execute_id = None
if inserted_rows == "None":
    inserted_rows = None
if updated_rows == "None":
    updated_rows = None
if deleted_rows == "None":
    deleted_rows = None
if error_row_count == "None":
    error_row_count = None
if status == "None":
    status = None
if status_message == "None":
    status_message = None
if batch_id == "None":
    batch_id = None

print("{")
print("\"begin-msg\": \"" + "begin ops_end_process_log.py for " + str(process_log_id)  + "\",")

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\",")
MetaEngine = getSqlConfig.getMetaEngine()

existsCount = "0"
existsEndTime = None
sqlQuery = 'SELECT COUNT(*) as my_count, MAX(end_time) as end_time FROM PROCESS_LOG WHERE process_log_id = :my_var;'
sqlQuery = sa.text(sqlQuery)
resultSet= pd.read_sql(sqlQuery, MetaEngine, params={'my_var': process_log_id})

existsCount = str(resultSet.my_count[0])
existsEndTime = str(resultSet.end_time[0])

if existsCount != "1":
    print("\"error-message\": " + "\"Process log record does not exist for Process Log ID:" + str(process_log_id) + "\"\n}")
    exit(errorCode)

if existsEndTime is not None and existsEndTime != "None":
    print("\"endtime-value\": \"" + str(existsEndTime) + "\",")
    print("\"error-message\": " + "\"Process log already closed for Process Log ID:" + str(process_log_id) + "\"\n}")
    exit(errorCode)

updateCount = opsUpdateUtil.updateProcessLog(MetaEngine, process_log_id, None, 
    source_id, target_id, src_file_id, 
    tgt_file_id, process_execute_id, None, inserted_rows, updated_rows, 
    deleted_rows, error_row_count, status, status_message, batch_id)

print("\"process_log_id\": \"" + str(process_log_id) + "\",")
print("\"update-count:\": \"" + str(updateCount) + "\",")
print("\"end-msg\": \"end ops_end_process_log.py for process_log_id " + str(process_log_id) + "\"")
print("}")

MetaEngine.dispose()
#eof
