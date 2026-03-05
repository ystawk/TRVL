#   $Id: qc_report_execute.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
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
from sqlalchemy import text
import pandas as pd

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

    QCEngine = getSqlQCConfig.getQCEngine()
    MetaEngine = getSqlConfig.getMetaEngine()
    LoadEngine = getLoadConfig.LoadEngine
    ###############################################################################################  START MAIN
    print('||-------------qc_report_execute.py--------------||')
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


    process_name = 'qc_report_execute.py'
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
    process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None,
                                          None, None, 'RUNNING', None, None)
    print('||     process_log_id: ' + str(process_log_id))
    ###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

    print('||-----')
    print('|| 3. Get reports')
    print('||-----')
    myResult = qcLookupUtil.get_report(QCEngine, package_name, client_id)

    if not myResult.empty:
        for row in myResult.iterrows():
            print('||-----------------')
            print('|| 3.' + str(row[0]) + '.a Running report number ' + str(row[0]))
            print('||-----------------')
            client_report_id = row[1]['client_report_id']
            report_id = row[1]['report_id']
            package_id = row[1]['package_id']
            report_sql = row[1]['report_sql']
            start_time = datetime.datetime.now()
            start_time_fmt = start_time.strftime('%Y/%m/%d %H:%M:%S')
            print("||    Client Report ID: " + str(client_report_id))
            print("||    Report ID: " + str(report_id))
            print("||    Package ID: " + str(package_id))
            print("||    Report SQL: " + str(report_sql))
            print("||    Start_time:" + str(start_time_fmt))
            print('||-----')
            # execute report_sql on target db
            report_sql_query = text(report_sql)
            report_result_set = pd.read_sql(report_sql_query, LoadEngine)

            # fill NULL in field_val with a string of NULL
            report_result_set.fillna(value='NULL', inplace=True)

            if not report_result_set.empty:
                # print report_result_set
                for report_result_row in report_result_set.iterrows():
                    field_val = report_result_row[1]['field_val']
                    field_count = report_result_row[1]['field_cnt']
                    print('||-----')
                    print('||    3.' + str(row[0]) + '.' + str(report_result_row[0]) + ' Working on report result: ')
                    print("||    field_val:" + str(field_val))
                    print("||    field_count:" + str(field_count))

                    if qcLookupUtil.report_result_exists(QCEngine, client_report_id, field_val, batch_id):
                        print('||    Update existing report result:')
                        case_update_count = qcUpdateUtil.update_report_result(db_engine_qc=QCEngine, field_val=field_val,
                                                                              field_count=field_count,
                                                                              process_log_id=process_log_id,
                                                                              client_report_id=client_report_id, batch_id=batch_id,
                                                                              update_date=start_time_fmt)

                        update_count += case_update_count
                        print('||        Update count: ' + str(case_update_count))
                        print('||        Running udpate_count: ' + str(update_count))

                    else:
                        print('||    Insert new report result:')
                        case_result_count = qcInsertUtil.insert_report_result(db_engine_qc=QCEngine, field_val=field_val,
                                                                              field_count=field_count,
                                                                              process_log_id=process_log_id,
                                                                              client_report_id=client_report_id, batch_id=batch_id,
                                                                              the_date=start_time_fmt, client_id=client_id,
                                                                              report_id=report_id, package_id=package_id)
                        insert_count += case_result_count
                        print('||        Insert count: ' + str(case_result_count))
                        print('||        Running insert_count: ' + str(insert_count))

            print('||-----')
            print('|| 3.' + str(row[0]) + '.b Update elapse_time for report number ' + str(row[0]))
            _ = qcUpdateUtil.update_report_result_elapse_time(QCEngine, client_report_id, batch_id, start_time_fmt)
            print('||-----')
            print('|| Elapse Time: ' + str(_['elapse_time'][0]) + ' seconds')
            print('||-----------------')
    else:
        print('||    No report found. Exiting!')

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
    updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None, None, None,
                                       None, insert_count, update_count, None, None, process_status,
                                       process_message, batch_id)

    if updateCount != 1:
        print('|| Result: Failure')
        print('|| No process log was updated.')
        exit(errorCode)
    else:
        print('|| Result: ' + str(updateCount))



