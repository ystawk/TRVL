#ops_end_batch.py
#   $Id: ops_end_batch.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import sqlalchemy as sa
import argparse

import getSqlConfig 
import opsLookupUtil
import opsUpdateUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=True)
parser.add_argument('-batch_id','--batch_id', help='Description', required=False, default=None)
args = parser.parse_args()

batch_name = args.batch_name
batch_id = args.batch_id

print("{")
print("\"begin-batch-name\": \"" + str(batch_name) + "\",")
print("\"begin-batch-id\": \"" + str(batch_id) + "\",")

if batch_name == "None":
    batch_name = None
if batch_id == "None":
    batch_id = None

if batch_name is None and batch_id is None:
    print("\"error-message\": " + "\"batch_name OR batch_id argument required\"\n}")
    exit(InvalidArgsCode)

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\",")
MetaEngine = getSqlConfig.getMetaEngine()

if batch_id is None:
    try:
        batch_id = opsLookupUtil.getActiveBatchIdByBatchName(MetaEngine, batch_name)
    except Exception as e:
        batch_id = None

if batch_name is None and batch_id:
    batch_name = opsLookupUtil.getBatchNameByBatchId(MetaEngine, batch_id)

print("\"lookup-batch-name\": \"" + str(batch_name) + "\",")
print("\"lookup-batch-id\": \"" + str(batch_id) + "\",")

if batch_id is None:
    print("\"error-message\": " + "\"No Active batch_id\"\n}")
    exit(errorCode)

batch_status = str('COMPLETED')
status_message = str('ops_end_batch.py')
batch_id = str(batch_id)
batch_name = str(batch_name)

updateCount = opsUpdateUtil.updateBatch(MetaEngine, batch_id, batch_name, None, 
    None, None, batch_status, status_message)

print("\"records-updated\": \"" + str(updateCount) + "\",")
print("\"process-end-batchId\": \"" + str(batch_id) + "\"")
print("}")

MetaEngine.dispose()
#eof
