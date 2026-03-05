#   $Id: qc_testcase_analyze.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
# testcase_analyze.py
# Tam Tran
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-06    Initial SF version
#  Y. Tawk   2022-01-30    Update variable name user to met_user
#------------------------------------------------------------------------------
import getSqlQCConfig
import getSqlConfig
import argparse
import datetime
import qcLookupUtil
import qcUpdateUtil
import qcInsertUtil
import opsInsertUtil as ins
import opsLookupUtil as lkp
import opsUpdateUtil as upd

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


def calculate_deviation(testcase_val, compare_val):
    try:
        if compare_val == 0:
            compare_val = 1

        deviation = testcase_val / compare_val

    except Exception as e:
        error_str = "ERROR: calculate_deviation:  " + str(e)
        print(error_str)
        raise
    return deviation


def calculate_result_status(deviation, threshold):
    try:
        deviation = float(deviation)
        threshold = float(threshold)
        return 'FAIL' if deviation > threshold else 'PASS'
    except Exception as e:
        error_str = "ERROR: calculate_result_status:  " + str(e)
        print(error_str)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-client_id', '--client_id', help='client_id', required=True)
    parser.add_argument('-package_name', '--package_name', help='package_name', required=False, default='')
    parser.add_argument('-batch_name', '--batch_name', help='batch_name', required=False, default='daily_update')

    args = parser.parse_args()
    client_id = args.client_id
    package_name = args.package_name
    batch_name = args.batch_name

    update_count = 0
    insert_count = 0
    dbUser = getSqlQCConfig.getEnv('meta_user')
    print("\nconnecting to database with user account: " + dbUser)
    QCEngine = getSqlQCConfig.getQCEngine()
    MetaEngine = getSqlConfig.getMetaEngine()

    ###############################################################################################  START MAIN
    print('||-------------qc_testcase_analyze.py--------------||')
    print('||-----')
    process_name = 'qc_testcase_analyze.py'
    print('||     client_id: ' + str(client_id))
    print('||     package_name: ' + str(package_name))
    print('||-----')
    print('|| 1. Look up batch_id:')
    print('||-----')
    print('||     batch_name: ' + str(batch_name))
    print('||-----')
    batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)
    print('||     batch_id: ' + str(batch_id))
    ###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
    print('||-----')
    print('|| 2. Begin Process Log')
    print('||-----')
    print('||     Process Name: ' + str(process_name))
    print('||-----')
    if process_name is None:
        print('|| Result: Failure')
        print('|| process_name argument is required - exiting')
        exit(InvalidArgsCode)
    process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)
    if process_id:
        print('||     process_id: ' + str(process_id))
    if process_id is None or process_id == 'None':
        process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)
    if process_id is None:
        print('||     process_id is not set')
        exit(errorCode)
    process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None,
                                          None, 'RUNNING', None, None)
    print('||     process_log_id: ' + str(process_log_id))
    ###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

    ###########################################  START TEST CASES
    print('||-----')
    print('|| 3. Get test case analysis:')
    print('||-----')
    my_result = qcLookupUtil.get_testcase_analysis(QCEngine, package_name, client_id)
    if not my_result.empty:
        for row in my_result.iterrows():
            print('||-----------------')
            print('|| 3.' + str(row[0]) + '.a Running test case analysis number ' + str(row[0]))
            print('||-----------------')
            analysis_id = row[1]['analysis_id']
            analysis_type = row[1]['analysis_type'].upper()
            analysis_type_id = row[1]['analysis_type_id']
            client_testcase_id = row[1]['client_testcase_id']
            package_id = row[1]['package_id']
            testcase_id = row[1]['testcase_id']
            threshold = row[1]['threshold']
            start_time = datetime.datetime.now()
            start_time_fmt = start_time.strftime('%Y/%m/%d %H:%M:%S')
            print("||    Start_time: " + str(start_time_fmt))
            print("||    analysis_id ID: " + str(analysis_id))
            print("||    analysis_type: " + str(analysis_type))
            print("||    analysis_type_id: " + str(analysis_type_id))
            print("||    client_testcase_id: " + str(client_testcase_id))
            print("||    package_id: " + str(package_id))
            print("||    testcase_id: " + str(testcase_id))
            print("||    threshold: " + str(threshold))

            if qcLookupUtil.testcase_result_exists(QCEngine, client_testcase_id, batch_id):
                testcase_result_values = qcLookupUtil.get_testcase_result_values(QCEngine, client_testcase_id, batch_id)
                testcase_value = float(testcase_result_values.testcase_val[0])
                compare_value = float(testcase_result_values.compare_val[0])
                testcase_result_id = str(testcase_result_values.testcase_result_id[0])
                deviation = calculate_deviation(testcase_value, compare_value)
                result_status = calculate_result_status(deviation, threshold)
                print("||    testcase_result_id: " + str(testcase_result_id))
                print("||    testcase_value: " + str(testcase_value))
                print("||    compare_value: " + str(compare_value))
                print("||    deviation: " + str(deviation))
                print("||    result_status: " + str(result_status))

                if qcLookupUtil.testcase_analysis_exists(QCEngine, analysis_id, testcase_result_id) and analysis_type == 'TESTCASE_DEVIATION':
                    print("||    Update existing testcase_analysis: ")
                    case_update_count = qcUpdateUtil.update_testcase_analysis(db_engine_qc=QCEngine,
                                                                              analysis_id=analysis_id, batch_id=batch_id,
                                                                              testcase_val=testcase_value,
                                                                              compare_val=compare_value,
                                                                              process_log_id=process_log_id,
                                                                              update_date=start_time_fmt,
                                                                              deviation=deviation, threshold=threshold,
                                                                              result_status=result_status,
                                                                              testcase_result_id=testcase_result_id)
                    update_count += case_update_count
                    print('||        Update count: ' + str(case_update_count))
                    print('||        Running udpate_count: ' + str(update_count))
                else:
                    print("||    Insert new testcase_analysis: ")
                    case_insert_count = qcInsertUtil.insert_testcase_analysis(QCEngine, batch_id,
                                                                              testcase_val=testcase_value,
                                                                              compare_val=compare_value,
                                                                              process_log_id=process_log_id,
                                                                              the_date=start_time_fmt, client_id=client_id,
                                                                              testcase_id=testcase_id,
                                                                              package_id=package_id,
                                                                              analysis_id=analysis_id,
                                                                              analysis_type_id=analysis_type_id,
                                                                              deviation=deviation, threshold=threshold,
                                                                              result_status=result_status,
                                                                              testcase_result_id=testcase_result_id)

                    insert_count += case_insert_count
                    print('||        Insert count: ' + str(case_insert_count))
                    print('||        Running insert_count: ' + str(insert_count))
            else:
                print("NO TESTCASE_DEVIATION testcase_result found for this client_testcase_id/batch_id")

        print('||-----------------')
        print('|| 4. Get error severity')
        print('||-----------------')
        error_severity = qcLookupUtil.get_error_severiy(QCEngine, package_name, batch_id, client_id)
        print("||    error_severity: " + str(error_severity))

        if error_severity != 0:
            errorMsg = 'A Priority 100 Test Case has Failed.  Hard Stop!'
            ###########################################  START STANDARD END PROCESS LOG BLOCK FOR FAILED PROCESS
            process_message = errorMsg
            process_status = 'COMPLETED'
            print('|| 99. End Process Log')
            print('||-----')
            print('||     Process Name: ' + str(process_name))
            print('||     process_log_id: ' + str(process_log_id))
            print('||     process_message: ' + str(process_message))
            print('||     process_status: ' + str(process_status))
            print('||-----')
            # Returns a string
            updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None, None, None, None,
                                               None, None, None, None, process_status, process_message, batch_id)
            ## EXIT
            exit(errorCode)
    else:
        print('||    No test case found. Exiting!')

    ###########################################  START STANDARD END PROCESS LOG BLOCK
    process_message = 'COMPLETED: ' + process_name
    process_status = 'COMPLETED'
    print('|| 99. End Process Log')
    print('||-----')
    print('||     Process Name: ' + str(process_name))
    print('||     process_log_id: ' + str(process_log_id))
    print('||     process_message: ' + str(process_message))
    print('||     process_status: ' + str(process_status))
    print('||-----')
    # Returns a string
    updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None, None, None, None,
                                       insert_count, update_count, None, None, process_status, process_message,
                                       batch_id)

    if updateCount != 1:
        print('|| Result: Failure')
        print('|| No process log was updated.')
        exit(errorCode)
    else:
        print('|| Result: ' + str(updateCount))

