#---------------------------------------------------------------------
# $Id: run_data_extract.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
##################
# SVN Properties #
##################
# $Rev: 1418 $
# $Author: PCLC0\ttran $
# $Date: 2019-12-17 12:28:34 -0500 (Tue, 17 Dec 2019) $
##################
#------------------------------------------------------
# date       author   change
#------------------------------------------------------
# 7/02/22  C.Palmer   Initial Verison for Snowflake
# 1/30/23  Y.Tawk     UPdate variable user to meta_user
# 3/3/23   C.Palmer   Add check for extract type
#------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import base64
import pandas as pd
import argparse
from sys import exit
import datetime
import boto3

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
#   Load DB
import getLoadConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsLoadUtil as ld


successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'Complete'


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-extract_name','--extract_name', help='The name of the extract in the META table named EXTRACT_CONFIG', required=True)
parser.add_argument('-batch_name','--batch_name', help='The batch name, probably daily_update', required=False)
parser.add_argument('-count_file_extension','--count_file_extension', help='if set, the code will create a filename.count_file_extension count file', required=False)
args = parser.parse_args()

extract_name = args.extract_name
batch_name = args.batch_name
count_file_extension = args.count_file_extension

# Validate Required Fields
if extract_name is None:
    print('extract_name argument is required')
    exit(InvalidArgsCode)

if batch_name is None:
    batch_name = 'daily_update'

MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||-------------run_data_extract.py--------------||')
print('||-----')

process_name = 'run_data_extract.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print(('||     Process Name: ' + str(process_name) ))
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

dbUser = getSqlConfig.getEnv('meta_user')
print(('|| connecting to database with user account: ' + dbUser))

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print(('||     process_id: ' + str(process_id)))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print(('||     process_log_id: ' + str(process_log_id)))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

#Get attributes from Metadata needed for process
print('|| 1. Get Attributes of the Extract and Batch')
print('||-----')

#------------file Attribs
extractAttr = lkp.getExtractAttributesByName(MetaEngine,extract_name)
if extractAttr.shape[0] == 0:
    errorMSG = 'No Records Found in EXTRACT_CONFIG! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

extract_id = extractAttr.extract_id[0]
extract_type = extractAttr.extract_type[0]
format_type = extractAttr.format_type[0]
compression_str = extractAttr.compression_str[0]
record_delimiter = extractAttr.record_delimiter[0]
field_delimiter = extractAttr.field_delimiter[0]
file_extension = extractAttr.file_extension[0]
escape_character = extractAttr.escape_character[0]
escape_unenclosed_field = extractAttr.escape_unenclosed_field[0]
date_format = extractAttr.date_format[0]
time_format = extractAttr.time_format[0]
timestamp_format = extractAttr.timestamp_format[0]
binary_format = extractAttr.binary_format[0]
field_optionally_enclosed_by = extractAttr.field_optionally_enclosed_by[0]
null_if = extractAttr.null_if[0]
overwrite = extractAttr.overwrite[0]
single = extractAttr.single[0]
max_file_size = extractAttr.max_file_size[0]
object_schema = extractAttr.object_schema[0]
object_name = extractAttr.object_name[0]
sql_query = extractAttr.sqlquery[0]
location = extractAttr.location[0]
file_name = extractAttr.file_name[0]
file_name_has_datetime_ind = extractAttr.file_name_has_datetime_ind[0]
header = extractAttr.header[0]

#------------set things to upper if needed, removed the .upper() from above due to None having issues
record_delimiter = ld.clean_none_value(record_delimiter)
field_delimiter = ld.clean_none_value(field_delimiter)
escape_character = ld.clean_none_value(escape_character)
escape_unenclosed_field = ld.clean_none_value(escape_unenclosed_field)
field_optionally_enclosed_by = ld.clean_none_value(field_optionally_enclosed_by)
if compression_str is not None:
    compression_str = compression_str.upper()
if null_if is not None:
    null_if = null_if.upper()
if object_schema is not None:
    object_schema = object_schema.upper()
if object_name is not None:
    object_name = object_name.upper()
if file_name_has_datetime_ind is not None:
    file_name_has_datetime_ind = file_name_has_datetime_ind.upper()
if header is not None:
    header = header.upper()

#------------Handle Nulls and Blanks and Logic
if format_type is None or format_type == '':
    format_type = 'CSV'
if compression_str is None or compression_str == '':
    compression_str = 'NONE'
if field_delimiter is None or field_delimiter == '':
    field_delimiter = 'NONE'
if object_schema is None or object_schema == '':
    object_schema = 'NONE'
if object_name is None or object_name == '':
    object_name = 'NONE'
if sql_query is None or sql_query == '':
    sql_query = 'NONE'
if file_name_has_datetime_ind is None or file_name_has_datetime_ind == '':
    file_name_has_datetime_ind = 'NONE'
if date_format is None or date_format == '':
    date_format = 'AUTO'
if time_format is None or time_format == '':
    time_format = 'AUTO'
if timestamp_format is None or timestamp_format == '':
    timestamp_format = 'AUTO'
if record_delimiter == 'NONE' or record_delimiter == '':
    record_delimiter = None
if null_if == 'NONE' or null_if == '':
    null_if = None
if overwrite is None or overwrite == '':
    overwrite = 'TRUE'
if single is None or single == '':
    single = 'FALSE'
if header is None or header == '':
    header = 'FALSE'
if max_file_size is None or pd.isnull(max_file_size):
    max_file_size = 5368709120
if file_name is None or file_name == '':
    file_name = extract_name
if extract_type is None or extract_type == '':
    format_type = 'FILE'

print('||-----')
print(('||     extract_id: ' + str(extract_id)))
print(('||     extract_name = ' + str(extract_name)))
print(('||     extract_type = ' + str(extract_type)))
print(('||     batch_name: ' + str(batch_name)))
print('||-----')

# Check for extract_type  - Checking if table, should only be FILE
if extract_type.upper() != 'FILE':
    errorMSG = 'Extract Type of FILE required! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)


batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
if batchAttr.shape[0] == 0:
    errorMSG = 'No Active Records Found in BATCH! Exiting...'
    print(('|| ' + errorMSG))
    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
    exit(errorCode)

batch_id = batchAttr.batch_id[0]

#------------Print
print(('||     format_type = ' + str(format_type)))
print(('||     compression_str = ' + str(compression_str)))
print(('||     field_delimiter = ' + str(field_delimiter)))
print(('||     object_schema = ' + str(object_schema)))
print(('||     object_name = ' + str(object_name)))
print(('||     sql_query = ' + str(sql_query)))
print(('||     file_name_has_datetime_ind = ' + str(file_name_has_datetime_ind)))
print(('||     date_format = ' + str(date_format)))
print(('||     time_format = ' + str(time_format)))
print(('||     timestamp_format = ' + str(timestamp_format)))
print(('||     record_delimiter = ' + str(record_delimiter)))
print(('||     null_if = ' + str(null_if)))
print(('||     overwrite = ' + str(overwrite)))
print(('||     single = ' + str(single)))
print(('||     header = ' + str(header)))
print(('||     max_file_size = ' + str(max_file_size)))
print(('||     file_name = ' + str(file_name)))
print(('||     extract_name = ' + str(extract_name)))
print(('||     process_name = ' + str(process_name)))
print(('||     process_id = ' + str(process_id)))
print(('||     batch_id = ' + str(batch_id)))


#------------
print('|| 2. Build COPY INTO Location Command')
print('||-----')

if object_name == 'NONE':
  myFrom = '(' + sql_query + ')'
else:
  myFrom = object_schema + '.' + object_name


#set the filename if it needs date strings replaced
if file_name_has_datetime_ind == "Y":
    myDate = datetime.datetime.now()
    file_name = file_name.replace('YYYY', str(myDate.year))
    file_name = file_name.replace('YY', str(myDate.year))
    file_name = file_name.replace('MM', str('%02d' % myDate.month))
    file_name = file_name.replace('DD', str('%02d' % myDate.day))
    file_name = file_name.replace('HH', str('%02d' % myDate.hour))
    file_name = file_name.replace('SS', str('%02d' % myDate.second))
    file_name = file_name.replace('MI', str('%02d' % myDate.minute))

# if this is a single extract, adding file ext + gz to the filename
if ld.is_true(single):
    if not ld.is_empty(file_extension):
        file_name = file_name + '.' + file_extension
    if not ld.is_empty(compression_str):
        file_name = file_name + '.gz'

cmdLine1 = 'COPY INTO ' + location + '/' + file_name + ' FROM ' + myFrom + ' '
cmdLine2 = """ FILE_FORMAT = ( TYPE='CSV' COMPRESSION=""" + compression_str + ' '
cmdLine3 = ''
cmdLine4 = ''

if field_delimiter:
  cmdLine3 = cmdLine3 + """FIELD_DELIMITER='""" + field_delimiter + """' """

if record_delimiter:
  cmdLine3 = cmdLine3 + """RECORD_DELIMITER='""" + record_delimiter + """' """

if file_extension:
  cmdLine3 = cmdLine3 + """FILE_EXTENSION='""" + file_extension + """' """

if escape_character:
  if escape_character == 'NONE':
    cmdLine3 = cmdLine3 + 'ESCAPE=NONE '
  else:
    cmdLine3 = cmdLine3 + """ESCAPE='""" + escape_character + """' """

if escape_unenclosed_field:
  if escape_unenclosed_field == 'NONE':
    cmdLine3 = cmdLine3 + 'ESCAPE_UNENCLOSED_FIELD=NONE '
  else:
    cmdLine3 = cmdLine3 + """ESCAPE_UNENCLOSED_FIELD='""" + escape_unenclosed_field + """' """

if date_format:
  cmdLine3 = cmdLine3 + """date_format='""" + date_format + """' """

if time_format:
  cmdLine3 = cmdLine3 + """time_format='""" + time_format + """' """

if timestamp_format:
  cmdLine3 = cmdLine3 + """timestamp_format='""" + timestamp_format + """' """

if binary_format:
  cmdLine3 = cmdLine3 + """binary_format='""" + binary_format + """' """

if field_optionally_enclosed_by:
  cmdLine3 = cmdLine3 + """field_optionally_enclosed_by='""" + field_optionally_enclosed_by + """' """

if null_if:
  cmdLine3 = cmdLine3 + """null_if='""" + null_if + """' """
else:
  cmdLine3 = cmdLine3 + """null_if='' """

cmdLine3 = cmdLine3 + """EMPTY_FIELD_AS_NULL = FALSE """

cmdLine3 = cmdLine3 + """) """

if overwrite:
  cmdLine4 = cmdLine4 + 'overwrite=' + overwrite + " "

if single:
  cmdLine4 = cmdLine4 + 'single=' + single + " "

if max_file_size:
  cmdLine4 = cmdLine4 + 'max_file_size=' + str(max_file_size) + " "

if header:
  cmdLine4 = cmdLine4 + 'header=' + str(header) + " "

sqlQuery = cmdLine1 + cmdLine2 + cmdLine3 + cmdLine4

print('|| SQL Query: ' + str(sqlQuery))
print('||-----')

#------------
print('|| 3. Determine Record Count')
print('||-----')

record_count = ld.getRecordCount(LoadEngine=LoadEngine, sqlquery=myFrom)

#------------
print('|| 4. Insert Into EXTRACT_DATA_FILE')
print('||-----')
extract_file_id = ins.insert_extract_data_file(MetaEngine, extract_id, batch_id, file_name, 'REGISTERED', record_count)

#------------
print('|| 5. Execute Extract Statement')
print('||-----')

#Returns a string
result = ld.execLoadDBQuery(LoadEngine,sqlQuery)
print(('|| Result: ' + str(result)))
print('||-----')

#------------
print('|| 6. Create count file if needed')
print('||-----')

if count_file_extension is not None:
    try:
        destination = str(location) + '/' + str(file_name)

        bucket_name = destination.split("/")[2]
        print(('||     bucket_name: ' + str(bucket_name)))

        simple_filename = destination.split("/")[-1]
        print(('||     simple_filename: ' + str(simple_filename)))

        base_filename = simple_filename.split(".")[0]
        print(('||     base_filename: ' + str(base_filename)))

        count_filename = str(base_filename) + "." + count_file_extension.strip(".")
        print(('||     count_filename: ' + str(count_filename)))

        folders_n_filename = destination.replace("s3://" + str(bucket_name), "")
        folders = folders_n_filename.replace("/" + str(simple_filename), "").strip("/")
        print(('||     folders: ' + str(folders)))

        if folders is not None:
            blob_name = str(folders) + "/" + str(count_filename)
        else:
            blob_name = str(count_filename)

        print(('||     blob_name: ' + str(blob_name)))

        s3_client = boto3.client('s3')
        s3_client.put_object(Body=str(record_count), Bucket=bucket_name, Key=blob_name)

    except Exception as e:
        errorStr = 'ERROR (Create count file): ' + str(e)
        print(errorStr)
        raise

#------------
print('|| 7. Update EXTRACT_DATA_FILE')
print('||-----')
upd.update_extract_data_file(MetaEngine, extract_file_id, extract_id, batch_id, 'EXPORTED', record_count)

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print(('||     process_name: ' + str(process_name) ))
print(('||     process_log_id: ' + str(process_log_id)))
print(('||     record_count: ' + str(record_count)))
print('||-----')

process_status = completedStr
process_message = completedStr + ': ' + process_name + ' for Extract (' + extract_name + ')'

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine=MetaEngine, process_log_id=process_log_id, inserted_rows=record_count, status=process_status,
    status_message=process_message, batch_id=batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print(('|| Result: ' + str(updateCount)))

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN
