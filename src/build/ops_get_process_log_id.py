#ops_get_process_log_id.py
#   $Id: ops_get_process_log_id.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsLookupUtil

InvalidArgsCode = 2

parser = argparse.ArgumentParser()
parser.add_argument('-process_name','--process_name', help='Description', required=True)
parser.add_argument('-output_format','--output_format', help='json or string', required=False)
args = parser.parse_args()

process_name = args.process_name
output_format = str(args.output_format)

if process_name.upper() == "NONE":
    process_name = None

if process_name is None:
    print("process_name argument required")
    exit(InvalidArgsCode)

MetaEngine = getSqlConfig.getMetaEngine()
processLogId = opsLookupUtil.getActiveProcessLogIdByName(MetaEngine, process_name)
returnStr = "{\n \"process_log_id\": " + str(processLogId) + " \n}"

if processLogId is None:
    returnStr = "{\n \"process_log_id\": null \n}"

if output_format.upper() == "STRING":
    returnStr = str(processLogId)

print(returnStr)

MetaEngine.dispose()
#eof
