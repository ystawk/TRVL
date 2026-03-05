#ops_begin_batch.py
#   $Id: ops_begin_batch.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsInsertUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=True)
parser.add_argument('-batch_description','--batch_description', help='Description', required=False, default=None)
parser.add_argument('-batch_type','--batch_type', help='Description', required=False, default=None)
parser.add_argument('-batch_status','--batch_status', help='Description', required=False, default='STARTED')
parser.add_argument('-status_message','--status_message', help='Description', required=False, default='ops_begin_batch.py')
args = parser.parse_args()

batch_name = args.batch_name
batch_description = args.batch_description
batch_type = args.batch_type
batch_status = args.batch_status
status_message = args.status_message

print("{")
print("\"begin-batch_name\": \"" + str(batch_name) + "\",")
print("\"begin-batch_description\": \"" + str(batch_description) + "\",")
print("\"begin-batch_type\": \"" + str(batch_type) + "\",")
print("\"begin-batch_status\": \"" + str(batch_status) + "\",")
print("\"begin-status_message\": \"" + str(status_message) + "\",")

if batch_name == "None":
    batch_name = None
if batch_description == "None":
    batch_description = None
if batch_type == "None":
    batch_type = None
if batch_status == "None" or batch_status is None:
    batch_status = 'STARTED'
if status_message == "None" or status_message is None:
    status_message = 'ops_begin_batch.py'

if batch_name is None:
    print("\"error-message\": " + "\"batch_name argument is required\"\n}")
    exit(InvalidArgsCode)

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\",")
MetaEngine = getSqlConfig.getMetaEngine()

batch_id = opsInsertUtil.insertBatch(MetaEngine, batch_name, batch_description, batch_type, batch_status, status_message)
print("\"batch_id\": \"" + str(batch_id) + "\",")
print("\"end-msg\": \"end ops_begin_batch.py for " + str(batch_name) + "\"")
print("}")

MetaEngine.dispose()
#eof