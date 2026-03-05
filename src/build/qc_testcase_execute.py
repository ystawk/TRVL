#   $Id: qc_testcase_execute.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
# testcase_execute.py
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
import getLoadConfig

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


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
    LoadEngine = getLoadConfig.LoadEngine

    ###############################################################################################  START MAIN
    print('||-------------qc_testcase_execute.py--------------||')
    print('||-----')
    print('||     client_id: ' + str(client_id))
    print('||     package_name: ' + str(package_name))
    print('||-----')
    print('|| 1. Look up batch_id:')
    print('||-----')
    print('||     batch_name: ' + str(batch_name))
    print('||-----')
    batch_id = lkp.getActiveBatchIdByBatchName(MetaEngine, batch_name)
    print('||     batch_id: ' + str(batch_id))

    process_name = 'qc_testcase_execute.py'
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
    print('|| 3. Get test cases:')
    print('||-----')
    myResult = qcLookupUtil.get_test_cases(QCEngine, package_name, client_id)
    if not myResult.empty:
        for row in myResult.iterrows():
            print('||-----------------')
            print('|| 3.' + str(row[0]) + '.a Running test case number ' + str(row[0]))
            print('||-----------------')
            client_testcase_id = row[1]['client_testcase_id']
            test_case_id = row[1]['testcase_id']
            package_id = row[1]['package_id']
            test_case_sql = row[1]['testcase_sql']
            compare_sql = row[1]['compare_sql']
            start_time = datetime.datetime.now()
            start_time_fmt = start_time.strftime('%Y/%m/%d %H:%M:%S')
            print("||    Client Testcase ID: " + str(client_testcase_id))
            print("||    Testcase ID: " + str(test_case_id))
            print("||    Package ID: " + str(package_id))
            print("||    Testcase SQL: " + str(test_case_sql))
            print("||    Compare SQL: " + str(compare_sql))
            print("||    Start_time: " + str(start_time_fmt))

            testcase_value = qcLookupUtil.get_testcase_value(test_case_sql, 'testcase_val', LoadEngine)
            print("||    testcase_value: " + str(testcase_value))

            compare_value = qcLookupUtil.get_testcase_value(compare_sql, 'compare_val', LoadEngine)
            print("||    compare_value: " + str(compare_value))

            if qcLookupUtil.testcase_result_exists(QCEngine, client_testcase_id, batch_id):
                print("||    Update existing test case: ")
                case_update_count = qcUpdateUtil.update_testcase_result(db_engine_qc=QCEngine, testcase_val=testcase_value, compare_val=compare_value,
                                                                        process_log_id=process_log_id, client_testcase_id=client_testcase_id, batch_id=batch_id,
                                                                        update_date=start_time_fmt)
                update_count += case_update_count
                print('||        Update count: ' + str(case_update_count))
                print('||        Running udpate_count: ' + str(update_count))

            else:
                print('||    Insert new test case result:')
                case_result_count = qcInsertUtil.insert_testcase_result(db_engine_qc=QCEngine, testcase_val=testcase_value, compare_val=compare_value,
                                                                        process_log_id=process_log_id, client_testcase_id=client_testcase_id, batch_id=batch_id,
                                                                        the_date=start_time_fmt, client_id=client_id, testcase_id=test_case_id,
                                                                        package_id=package_id)
                insert_count += case_result_count
                print('||        Insert count: ' + str(case_result_count))
                print('||        Running insert_count: ' + str(insert_count))

            print('||-----')
            print('|| 3.' + str(row[0]) + '.b Update elapse_time for test case number ' + str(row[0]))
            _ = qcUpdateUtil.update_testcase_result_elapse_time(QCEngine, client_testcase_id, batch_id, start_time_fmt)
            print('||-----')
            print('|| Elapse Time: ' + str(_['elapse_time'][0]) + ' seconds')
            print('||-----------------')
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



