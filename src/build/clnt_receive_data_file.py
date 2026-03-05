#clnt_receive_data_file.py
#   $Id: clnt_receive_data_file.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $: $Revision: 1418 $

import argparse
import getSqlConfig
import opsLookupUtil
import opsInsertUtil
import s3Tools as gs

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

parser = argparse.ArgumentParser()
parser.add_argument('-filename','--filename', help='Description', required=True)
parser.add_argument('-record_count','--record_count', help='Description', required=False)
parser.add_argument('-expected_row_count','--expected_row_count', help='Num of data records from control file', required=False)
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-status','--status', help='Description', required=False)
args = parser.parse_args()

filename = args.filename
record_count = args.record_count
expected_row_count = args.expected_row_count
batch_name = args.batch_name
status = args.status

print("{")
print(("\"begin-msg\": \"" + "begin clnt_receive_data_file.py for " + str(filename)  + "\","))
print(("\"begin-filename\": \"" + str(filename) + "\","))
print(("\"begin-record_count\": \"" + str(record_count) + "\","))
print(("\"begin-expected_row_count\": \"" + str(expected_row_count) + "\","))
print(("\"begin-batch_name\": \"" + str(batch_name) + "\","))
print(("\"begin-status\": \"" + str(status) + "\","))


if filename is None:
    print(("\"error-message\": " + "\"filename argument is required\"\n}"))
    exit(InvalidArgsCode)

if not batch_name or batch_name == "None":
    batch_name = 'daily_update'

if not status or status == "None":
    status = 'RECEIVED'

if record_count == "None":
    record_count = None

if expected_row_count == "None":
    expected_row_count = None

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print(("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\","))
MetaEngine = getSqlConfig.getMetaEngine()

print(("\"msg01\": \"" + "lookup the data_object info for filename: " + str(filename) + "\","))
dataObjectInfo = opsLookupUtil.getDataObjectRecordByFilename(MetaEngine, str(filename))
object_id = int(dataObjectInfo.object_id[0])
object_name = str(dataObjectInfo.object_name[0])
filename_pattern = str(dataObjectInfo.filename_pattern[0])
landing_directory = str(dataObjectInfo.landing_directory[0])
compression_type = str(dataObjectInfo.compression_type[0])
print(("\"object_id\": \"" + str(object_id) + "\","))
print(("\"object_name\": \"" + str(object_name) + "\","))
print(("\"filename_pattern\": \"" + str(filename_pattern) + "\","))
print(("\"landing_directory\": \"" + str(landing_directory) + "\","))
print(("\"compression_type\": \"" + str(compression_type) + "\","))

print(("\"msg02\": \"" + "lookup the batch id for current batch: " + str(batch_name) + "\","))
batch_id = opsLookupUtil.getActiveBatchIdByBatchName(MetaEngine, batch_name)
print(("\"batch_id\": \"" + str(batch_id) + "\","))

if not record_count:
    try:
        print(("\"msg02b\": \"" + "get the record_count: " + str(batch_name) + "\","))
        # modify the file name for record_count cal only:
        if compression_type.lower() == 'gzip' and filename[-3:].lower() != '.gz':
            gz_filename = filename + ".gz"
        else:
            gz_filename = filename

        bucket = landing_directory.split('/')[2]
        blob = landing_directory.split(bucket)[1] + '/' + gz_filename
        blob = blob[1:]
        myMsg = gs.read_s3_file(bucket, blob)
        record_count = myMsg['line_count']
    except Exception as e:
        errorStr = 'WARNING: ERROR setting record_count (clnt_receive_data_file.py): ' + str(e)
        print(errorStr)
        print(('WARNING continued: bucket: ' + str(bucket)))
        print(('WARNING continued: blob: ' + str(blob)))
        record_count = None

print(("\"msg03\": \"" + "register the new data file" + "\","))
file_id = opsInsertUtil.insertDataFile(MetaEngine, 
    filename, object_id, filename_pattern, None, None, status, None, expected_row_count, record_count, landing_directory, None, None, None, None)

print(("\"file_id\": \"" + str(file_id) + "\","))

print(("\"msg04\": \"" + "register file in batch data file" + "\","))
batch_data_object_id = opsInsertUtil.insertBatchDataFile(MetaEngine, batch_id=batch_id, file_id=file_id)
print(("\"batch_data_object_id\": \"" + str(batch_data_object_id) + "\","))

print(("\"end-msg\": \"end clnt_receive_data_file.py for " + str(filename) + "\""))
print("}")

MetaEngine.dispose()
#eof
