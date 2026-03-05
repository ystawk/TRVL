#ops_begin_process_log.py
#   $Id: ops_begin_process_log.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsLookupUtil
import opsInsertUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

parser = argparse.ArgumentParser()
parser.add_argument('-process_name','--process_name', help='Description', required=True)
args = parser.parse_args()

process_name = args.process_name

print("{")
print("\"begin-msg\": \"" + "begin ops_begin_process_log.py for " + str(process_name)  + "\",")

if process_name == "None":
    process_name = None

if process_name is None:
    print("\"error-message\": " + "\"process_name argument is required - exiting\"\n}")
    exit(InvalidArgsCode)

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\",")
MetaEngine = getSqlConfig.getMetaEngine()

process_id = opsLookupUtil.getProcessIdByProcessName(MetaEngine, process_name)

if process_id:
    print("\"process_id-01\": \"" + str(process_id) + "\",")

if process_id is None or process_id == "None":
    print("\"process_id-create\": \"" + "YES" + "\",")
    process_id = opsInsertUtil.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)
    process_id = str(process_id)
    print("\"process_id-02\": \"" + str(process_id) + "\",")

if process_id is None:
    print("\"error-message\": " + "\"process_id is not set - exiting\"\n}")
    exit(errorCode)

process_log_id = opsInsertUtil.insertProcessLog(MetaEngine, process_id, None, None, None, None, 
    None, None, None, None, None, None, 'RUNNING', None, None)

print("\"process_log_id\": \"" + str(process_log_id) + "\",")
print("\"end-msg\": \"end ops_begin_process_log.py for " + str(process_name) + "\"")
print("}")

MetaEngine.dispose()
#eof