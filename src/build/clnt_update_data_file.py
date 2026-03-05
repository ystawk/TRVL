#clnt_update_data_file.py
#   $Id: clnt_update_data_file.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsUpdateUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

object_id = None 
file_pattern = None 
file_received_date = None 
file_status = None 
file_byte_size = None 
filename = None 
expected_row_count = None 
row_count = None 
fm_file_id = None 
fm_good_record_count = None 
fm_error_record_count = None 
stg_good_record_count = None 
file_path = None

parser = argparse.ArgumentParser()
parser.add_argument('-file_id','--file_id', help='Description', required=True)
parser.add_argument('-object_id','--object_id', help='Description', required=False)
parser.add_argument('-file_pattern','--file_pattern', help='Description', required=False)
parser.add_argument('-file_received_date','--file_received_date', help='Description', required=False)
parser.add_argument('-file_status','--file_status', help='Description', required=False)
parser.add_argument('-file_byte_size','--file_byte_size', help='Description', required=False)
parser.add_argument('-filename','--filename', help='Description', required=False)
parser.add_argument('-expected_row_count','--expected_row_count', help='Description', required=False)
parser.add_argument('-row_count','--row_count', help='Description', required=False)
parser.add_argument('-fm_file_id','--fm_file_id', help='Description', required=False)
parser.add_argument('-fm_good_record_count','--fm_good_record_count', help='Description', required=False)
parser.add_argument('-fm_error_record_count','--fm_error_record_count', help='Description', required=False)
parser.add_argument('-stg_good_record_count','--stg_good_record_count', help='Description', required=False)
parser.add_argument('-file_path','--file_path', help='Description', required=False)

args = parser.parse_args()

file_id = args.file_id
if args.object_id:
    object_id = args.object_id
if args.file_pattern:
    file_pattern = args.file_pattern
if args.file_received_date:
    file_received_date = args.file_received_date
if args.file_status:
    file_status = args.file_status
if args.file_byte_size:
    file_byte_size = args.file_byte_size
if args.filename:
    filename = args.filename
if args.expected_row_count:
    expected_row_count = args.expected_row_count 
if args.row_count:
    row_count = args.row_count
if args.fm_file_id:
    fm_file_id = args.fm_file_id
if args.fm_good_record_count:
    fm_good_record_count = args.fm_good_record_count 
if args.fm_error_record_count:
    fm_error_record_count = args.fm_error_record_count
if args.stg_good_record_count:
    stg_good_record_count = args.stg_good_record_count
if args.file_path:
    file_path = args.file_path

print("{")
print("\"begin-msg\": \"" + "begin clnt_update_data_file.py for file_id for " + str(file_id)  + "\",")

if file_id is None:
    print("\"error-message\": " + "\"file_id argument is required\"\n}")
    exit(InvalidArgsCode)

#print a connecting to db message
dbConnectMsg = getSqlConfig.getSQLAlchemyConnectMsg()
print("\"dbConnectMsg\": \"" + str(dbConnectMsg) + "\",")
MetaEngine = getSqlConfig.getMetaEngine()

updateCount = opsUpdateUtil.updateDataFile(MetaEngine, 
    file_id, object_id, file_pattern, file_received_date, file_status, 
    file_byte_size, filename, expected_row_count, row_count, 
    fm_file_id, fm_good_record_count, fm_error_record_count, stg_good_record_count, file_path)

print("\"update-count:\": \"" + str(updateCount) + "\",")
print("\"end-msg\": \"end clnt_update_data_file.py for file_id " + str(file_id) + "\"")
print("}")

MetaEngine.dispose()
#eof