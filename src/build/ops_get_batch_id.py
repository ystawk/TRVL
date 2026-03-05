#ops_get_batch_id.py
#   $Id: ops_get_batch_id.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsLookupUtil

InvalidArgsCode = 2

parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=True)
parser.add_argument('-output_format','--output_format', help='json or string', required=False)
args = parser.parse_args()

batch_name = args.batch_name
output_format = str(args.output_format)

if batch_name.upper() == "NONE":
    batch_name = None

if batch_name is None:
    print("batch_name argument required")
    exit(InvalidArgsCode)

MetaEngine = getSqlConfig.getMetaEngine()

activeBatchId = opsLookupUtil.getActiveBatchIdByBatchName(MetaEngine, batch_name)
returnStr = "{\n \"batch_id\": " + str(activeBatchId) + " \n}"

if activeBatchId is None:
    returnStr = "{\n \"batch_id\": null \n}"

if output_format.upper() == "STRING":
    returnStr = str(activeBatchId)

print(returnStr)

MetaEngine.dispose()
#eof
