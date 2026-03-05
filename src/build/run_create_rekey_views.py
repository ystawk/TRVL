# $Id: run_create_rekey_views.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
##################
# SVN Properties #
##################
# $Rev: 1418 $
# $Author: PCLC0\ttran $
# $Date: 2019-12-17 12:28:34 -0500 (Tue, 17 Dec 2019) $
##################
"""
    Name:
        run_create_rekey_views.py

    Objectives:
        Help you build VW_STG_[source_code] tables for ALL sources that need to be rekey

        For the rekey process, each VW_STG_[source_code], e.g. VW_STG_CUSTOMER, is built upon the general logic (check out stage_rekey view_type in OpsViewUtil for detailed source code)
            - If incremental file type (sub_category on source)
                a. Get data as UNION ALL of all stg.STG_[source_code]_NNNNNN tables whose file_id was loaded in previous batch
                b. filter out records that are NOT FOUND in MDB target table

            - If full_refresh file type (sub_category on source)
                a. Get data from 1 stage table stg.STG_[source_code]_MMMMMM with MMMMMM is the highest file_id (latest file)
                b. filter out records that are NOT FOUND in MDB target_table
    Args:
       schema_name (str, optional):  The schema name, probably should be set to stg

    Returns:
        Nothing returned.

    Raises:
       No exceptions raised.

    Problem:
        Contact Tam or Mike or Rich

    Rekey Process Flow:
        1. begin rekey batch with "cr_rekey_batch" batch_name
        2. Create all VW_STG_[source_code] views for rekey by run_create_rekey_views.py (multiple views)
            Uses:       stg.STG_[source_code]_NNNNNN tables + MDB tables - whose file_id was loaded in previous
            Generates:  VW_STG_[source_code] (multiples)
        3. Create STG_[source_code]_CDI_INPUT tables (Matillion) or Views (one-time view)
        4. Create VW_STG_REKEY_CDI_INPUT View for Rekey - UNION ALL of STG_[SOURCE_CODE]_CDI_INPUT - opsViewUtil with view_type cdi_input_rekey_tables, cr_rekey_batch batch_name
            uses/input:        STG_[source_code]_CDI_INPUT UNION ALL STG_[source_code]_CDI_INPUT UNION ALL STG_[source_code]_CDI_INPUT
            generates/output:  VW_STG_REKEY_CDI_INPUT
"""
###########################################  START HEADER
#Import needed Utilities
import argparse
from sys import exit

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
import getLoadConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsViewUtil as vw
import opsLoadUtil as ld

errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

#   Flag for sending ISN into Master Key Process
isn_flag = 'Y'

###########################################  END HEADER

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-schema_name','--schema_name', help='Description', required=False)
args = parser.parse_args()

schema_name = args.schema_name
batch_name = 'cr_rekey_batch'
view_type = 'stage_rekey'
num_no_rekey = 0
num_rekey = 0

#Validate Required Fields
if schema_name is None:
    schema_name = 'stg'


MetaEngine = getSqlConfig.MetaEngine
LoadEngine = getLoadConfig.LoadEngine

###########################################  END ARGUMENT VALIDATION



###############################################################################################  START MAIN

print('||-------------run_create_rekey_views.py--------------||')
print('||-----')

process_name = 'run_create_rekey_views.py'

source = lkp.getSourceListForFiles(MetaEngine)
if source.shape[0] == 0:
    print('||   There are no Source Records for Source Type = File')
else:
    for x, y in source.iterrows():
        if source.cr_rekey_flag[x] == 'Y':
            num_rekey = num_rekey + 1
            object_name = source.source_code[x]

            ###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
            print('|| 0. Begin Process Log')
            print('||-----')
            print('||     Process Name: ' + str(process_name))
            print('||-----')

            if process_name is None:
                print('|| Result: Failure')
                print('|| process_name argument is required - exiting')
                exit(InvalidArgsCode)

            process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

            print('||-----')
            if process_id:
                print('||     process_id: ' + str(process_id))

            if process_id is None or process_id == 'None':
                process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

            if process_id is None:
                print('||     process_id is not set')
                exit(errorCode)

            process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

            print('||     process_log_id: ' + str(process_log_id))
            print('||-----')

            ###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

            #Get attributes from Metadata needed for process
            print('|| 1. Get Attributes of the Source')
            print('||-----')

            #------------batch Attribs
            batchAttr = lkp.getActiveBatchRecordByBatchName(MetaEngine, batch_name)
            if batchAttr.shape[0] == 0:
                errorMSG = 'No Records Found in BATCH! Exiting...'
                print('|| ' + errorMSG)
                upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
                exit(errorCode)

            batch_id = batchAttr.batch_id[0]

            #------------source Attribs
            if object_name != '':
                sourceAttr = lkp.getSourceAttributesByName(MetaEngine, object_name)
                if sourceAttr.shape[0] == 0:
                    errorMSG = 'No Records Found in Source! Exiting...'
                    print('|| ' + errorMSG)
                    upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
                    exit(errorCode)

                stg_table = sourceAttr.stage_name[0]
                cr_flag = sourceAttr.cr_flag[0]
            else:
                stg_table = ''
                cr_flag = ''

            #------------Print
            print('||     object_name = ' + str(object_name))
            print('||     schema_name = ' + str(schema_name))
            print('||     batch_name = ' + str(batch_name))
            print('||     batch_id = ' + str(batch_id))
            print('||     view_type = ' + str(view_type))
            print('||     stg_table = ' + str(stg_table))
            print('||     cr_flag = ' + str(cr_flag))


            #Get attributes from Metadata needed for process
            print('|| 2. Get Create View Info')
            print('||-----')

            #Returns a dictionary
            sqlQuery = vw.getViewCreate(MetaEngine, batch_id, view_type, object_name, schema_name, stg_table, cr_flag, isn_flag)

            print('|| Result: ' + str(sqlQuery.strip()))
            print('||-----')

            # Get attributes from Metadata needed for process
            print('|| 3. Execute Create View Statement')
            print('||-----')
            result = ld.execLoadDBQuery(LoadEngine, sqlQuery.strip())

            print('|| Result: ' + str(result))
            print('||-----')


            ###########################################  START STANDARD END PROCESS LOG BLOCK
            print('|| 99. End Process Log')
            print('||-----')
            print('||     Process Name: ' + str(process_name))
            print('||     process_log_id: ' + str(process_log_id))
            print('||-----')

            process_status = completedStr
            process_message = completedStr + ': ' + process_name + ' for ' + object_name + ' on view_type=' + view_type

            #Returns a string
            updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
                None, None, None, None, None, None, None, process_status,
                process_message, batch_id)

            if updateCount != 1:
                print('|| Result: Failure')
                print('|| No process log was updated.')
                exit(errorCode)
            else:
                print('|| Result: ' + str(updateCount))

            ###########################################  END STANDARD END PROCESS LOG BLOCK

            print('||-----')
            print('||----------------SUCCESS----------------||')
            print('||-----')

            ###############################################################################################  END MAIN
        else:
            num_no_rekey = num_no_rekey + 1

print('|| Num Sources Rekey: ' + str(num_rekey))
print('|| Num Sources NO Rekey: ' + str(num_no_rekey))

print('||-------------')
print('||-------------run_create_rekey_views.py--------------||')
print('||-----END-----')
