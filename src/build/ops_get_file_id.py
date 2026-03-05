#ops_get_file_id.py
#   $Id: ops_get_file_id.py 884 2018-05-11 15:21:49Z PCLC0\MWalton $: $Revision: 884 $
import argparse

import getSqlConfig 
import opsLookupUtil

InvalidArgsCode = 2

parser = argparse.ArgumentParser()
parser.add_argument('-filename','--filename', help='Description', required=True)
parser.add_argument('-output_format','--output_format', help='json or string', required=False)
args = parser.parse_args()

filename = args.filename
output_format = str(args.output_format)

if filename.upper() == "NONE":
    filename = None

if filename is None:
    print("filename argument required")
    exit(InvalidArgsCode)

MetaEngine = getSqlConfig.getMetaEngine()
fileId = opsLookupUtil.getFileIdByFilename(MetaEngine, filename)
returnStr = "{\n \"file_id\": " + str(fileId) + " \n}"

if fileId is None:
    returnStr = "{\n \"file_id\": null \n}"

if output_format.upper() == "STRING":
    returnStr = str(fileId)

print(returnStr)

MetaEngine.dispose()
#eof
