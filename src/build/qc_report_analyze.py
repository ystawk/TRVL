#   $Id: qc_report_analyze.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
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
import pandas as pd
import numpy as np
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
import datetime
import qcLookupUtil
import qcUpdateUtil
import qcInsertUtil

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


def calculate_deviation(field_cnt_old, field_cnt_new, analysis_type):
    try:
        if analysis_type == 'REPORT_NULL' or analysis_type =='REPORT_NEW' or analysis_type == 'REPORT_OLD':
            deviation = None
        elif analysis_type == 'REPORT_INCREASE' or analysis_type == 'REPORT_DECREASE':
            field_cnt_new = float(field_cnt_new)
            field_cnt_old = float(field_cnt_old)
            deviation =  (field_cnt_new - field_cnt_old) / field_cnt_old
    except ZeroDivisionError:
        deviation = float(0)
    except Exception as e:
        error_str = "ERROR: calculate_deviation:  " + str(e)
        print(error_str)
        raise
    return deviation


def calculate_result_status(deviation, threshold, report_result_id_old, report_result_id_new, field_val, analysis_type):
    try:
        if analysis_type == 'REPORT_NULL':
            return 'FAIL' if field_val == 'NULL' else 'PASS'
        elif analysis_type == 'REPORT_INCREASE':
            return 'FAIL' if deviation > threshold else 'PASS'
        elif analysis_type == 'REPORT_DECREASE':
            return 'FAIL' if deviation < threshold else 'PASS'
        elif analysis_type == 'REPORT_NEW':
            return 'FAIL' if report_result_id_old is None or np.isnan(report_result_id_old) else 'PASS'
        elif analysis_type == 'REPORT_OLD':
            return 'FAIL' if report_result_id_new is None or np.isnan(report_result_id_new) else 'PASS'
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

    db_engine_qc = getSqlQCConfig.getQCEngine()
    MetaEngine = getSqlConfig.getMetaEngine()

    ###############################################################################################  START MAIN
    print('||-------------qc_report_analyze.py--------------||')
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

    process_name = 'qc_report_analyze.py'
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

    print('||-----')
    print('|| 3. Get report_analysis: ')
    print('||-----')
    my_result = qcLookupUtil.get_report_analysis_analysis_type(db_engine_qc, package_name, client_id)
    my_result = my_result.where(pd.notnull(my_result), None)    # replace Nan with None

    if not my_result.empty:
        for row in my_result.iterrows():
            analysis_id = row[1]['analysis_id']
            analysis_type = row[1]['analysis_type'].upper()
            analysis_type_id = row[1]['analysis_type_id']
            client_report_id = row[1]['client_report_id']
            package_id = row[1]['package_id']
            report_id = row[1]['report_id']
            threshold = row[1]['threshold']
            start_time = datetime.datetime.now()
            start_time_fmt = start_time.strftime('%Y/%m/%d %H:%M:%S')
            print('||-----------------')
            print('|| 3.' + str(row[0]) + '.a Running report analysis number ' + str(row[0]))
            print('||-----------------')
            print("||    start_time is: " + str(start_time_fmt))
            print("||    analysis_id is: " + str(analysis_id))
            print("||    analysis_type is: " + str(analysis_type))
            print("||    analysis_type_id is: " + str(analysis_type_id))
            print("||    client_report_id is: " + str(client_report_id))
            print("||    package_id is: " + str(package_id))
            print("||    report_id is: " + str(report_id))
            print("||    threshold is: " + str(threshold))

            report_analysis_values = qcLookupUtil.get_report_analysis_values(db_engine_qc, analysis_type, client_report_id, batch_id)
            report_analysis_values = report_analysis_values.where(pd.notnull(report_analysis_values), None)  # replace Nan with None

            if not report_analysis_values.empty:
                for ra_row in report_analysis_values.iterrows():
                    report_result_id_old = ra_row[1]['report_result_id_old']
                    report_result_id_new = ra_row[1]['report_result_id_new']
                    field_val = ra_row[1]['field_val']
                    field_cnt_old = ra_row[1]['field_cnt_old']
                    field_cnt_new = ra_row[1]['field_cnt_new']

                    print('||-----')
                    print('||    3.' + str(row[0]) + '.' + str(ra_row[0]) + ' Working on report analysis value: ')
                    print("||    report_result_id_old is: " + str(report_result_id_old))
                    print("||    report_result_id_new is: " + str(report_result_id_new))
                    print("||    field_val is: " + str(field_val))
                    print("||    field count old is: " + str(field_cnt_old))
                    print("||    field count new is: " + str(field_cnt_new))

                    deviation = calculate_deviation(field_cnt_old, field_cnt_new, analysis_type)
                    result_status = calculate_result_status(deviation, threshold, report_result_id_old, report_result_id_new, field_val, analysis_type)
                    print("||    deviation new is: " + str(deviation))
                    print("||    result_status new is: " + str(result_status))

                    if qcLookupUtil.report_analysis_exists(db_engine_qc, analysis_type, analysis_id, field_val, batch_id, report_result_id_new):
                        print("||    Update existing report_analysis value:")
                        case_update_count = qcUpdateUtil.update_report_analysis(db_engine_qc=db_engine_qc,
                                                                                analysis_id=analysis_id,
                                                                                batch_id=batch_id, field_val=field_val,
                                                                                field_cnt_old=field_cnt_old,
                                                                                field_cnt_new=field_cnt_new,
                                                                                process_log_id=process_log_id,
                                                                                update_date=start_time_fmt, deviation=deviation,
                                                                                threshold=threshold,
                                                                                result_status=result_status,
                                                                                report_result_id_new=report_result_id_new,
                                                                                analysis_type=analysis_type)
                        update_count += case_update_count
                        print('||        Running udpate_count: ' + str(update_count))
                    else:
                        print("||    Insert new report_analysis value")
                        case_insert_count = qcInsertUtil.insert_report_analysis(db_engine_qc=db_engine_qc,
                                                                                analysis_id=analysis_id, batch_id=batch_id,
                                                                                field_val=field_val,
                                                                                field_cnt_old=field_cnt_old,
                                                                                field_cnt_new=field_cnt_new,
                                                                                process_log_id=process_log_id,
                                                                                update_date=start_time_fmt, deviation=deviation,
                                                                                threshold=threshold,
                                                                                result_status=result_status,
                                                                                report_result_id_new=report_result_id_new,
                                                                                report_result_id_old=report_result_id_old,
                                                                                analysis_type_id=analysis_type_id,
                                                                                client_id=client_id, package_id=package_id,
                                                                                report_id=report_id, the_date=start_time_fmt)

                        insert_count += case_insert_count
                        print('||        Running insert_count: ' + str(insert_count))
    else:
        print('||    No report analysis type found. Exiting!')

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

