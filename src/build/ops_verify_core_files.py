# $Id: ops_verify_core_files.py 1369 2019-10-30 16:43:48Z PCLC0\ttran $
########################################################################
# Script: ops_verify_core_files.py
# Usage: python ops_verify_core_files.py
# Purpose: This script checks required files for an update using DATA_OBJECT's required_ind field.
# ---------------------------------------------------
#  Change History
#
#  Russell Clayton  02/05/2019   Initial Development
#  Russell Clayton  04/14/2019   Add excl_no_row_stage_file
########################################################################


#########################
# Third Party Libraries
#########################
import argparse

############################
# Team's Internal Libraries
############################
import getSqlConfig
import opsLookupUtil

###############################
# Global Variable Declarations
###############################
successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-batch_name', '--batch_name', help='Description', required=False)
parser.add_argument('-excl_no_row_staged_file', '--excl_no_row_staged_file', help='Enter Y or N', required=False)
args = parser.parse_args()
p_batch_name = args.batch_name
p_excl_no_row_staged_file = args.excl_no_row_staged_file
#Validate Required Fields
if p_batch_name is None:
    p_batch_name = 'daily_update'

if p_excl_no_row_staged_file is None:
    p_excl_no_row_staged_file = 'N'
elif p_excl_no_row_staged_file.upper() == 'Y':
    p_excl_no_row_staged_file = p_excl_no_row_staged_file.upper()
elif p_excl_no_row_staged_file.upper() == 'N':
    p_excl_no_row_staged_file = p_excl_no_row_staged_file.upper()
else:
    print('''ERROR: incorrect value passed for excl_zero_file_flg value({}).
Acceptable values include 'Y' and 'N'. Try Again''')
    exit(1)

MetaEngine = getSqlConfig.getMetaEngine()

###########################################  END ARGUMENT VALIDATION


print('||-------------ops_verify_core_files.py-------------||')

print('')
print('||-----')
print('|| 1. Get batch_id')
print('||-----')
v_batch_id = opsLookupUtil.getActiveBatchIdByBatchName(MetaEngine, p_batch_name)

#make sure batch_id is not null
if v_batch_id is None:
    print("No batch batch id found. v_batch_id cannot be null. Check the following query getActiveBatchIdByBatchName in opsLookupUtil.py.")
    exit(errorCode)

print('batch_id = {}'.format(v_batch_id))

print('')
print('||-----')
print('|| 2. Querying to ensure number of files is consistent with frequency.')
print('||-----')

resultSet = opsLookupUtil.get_required_file_count_and_freq_by_batch_id(MetaEngine, v_batch_id, p_excl_no_row_staged_file)
#################################################
# Check if resultSet is empty if so exit 0,
# otherwise print the problematic file and
# feed info and exit 1.
#################################################
nullTest = resultSet.empty
if nullTest == True:
    print('')
    print('There are no file counts inconsistent with feed frequency for any source.')
    print('')
    print('||-----')
    print('||-------------ENDING SUCCESSFULLY-------------||')
    print('||-----')
else:
    print('')
    print('The files of following feeds are still absent:')

    ##################################################
    # BEGIN OUTPUT RESULTS IN JIRA FRIENDLY FORMAT
    ##################################################
    header_df = resultSet.columns.get_values()
    data_list = resultSet.values.tolist()
    output_table = '||'

    output_table = output_table + '||'.join(map(str, header_df.tolist())) + '||\n'

    for rows in data_list:
        output_table = output_table + '|'
        output_table = output_table + '|'.join(map(str, rows))
        output_table = output_table + '|\n'

    print(output_table)

    ##################################################
    # END OUTPUT RESULTS IN JIRA FRIENDLY FORMAT
    ##################################################
    # print(resultSet.to_string(index=False))

    MetaEngine.dispose()
    print('')
    print('||-----')
    print('||-------------ENDING ABNORMALLY-------------||')
    print('||-----')
    exit(errorCode)

MetaEngine.dispose()

#eof
