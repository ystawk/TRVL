#   $Id: qcInsertUtil.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
# qcInsertUtil.py
# Tam Tran

from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2

def insert_testcase_result(db_engine_qc, client_testcase_id, batch_id, testcase_val, compare_val, process_log_id,
                           the_date, client_id, testcase_id, package_id):
    try:
        sql_query = """
          INSERT INTO TESTCASE_RESULT(client_testcase_id, client_id, testcase_id, package_id, testcase_val, compare_val, batch_id, process_log_id, create_dt , update_dt)
          VALUES( :client_testcase_id, :client_id, :testcase_id, :package_id, :testcase_val, :compare_val, :batch_id, :process_log_id, :create_dt, :update_dt)
        """
        sql_query = text(sql_query)
        result_object = db_engine_qc.execute(sql_query, client_testcase_id=client_testcase_id, client_id=client_id,
                                             testcase_id=testcase_id, package_id=package_id, testcase_val=testcase_val,
                                             compare_val=compare_val, batch_id=batch_id, process_log_id=process_log_id,
                                             create_dt=the_date, update_dt=the_date)

        return_code = result_object.rowcount
        return return_code

    except Exception as e:
        error_str = 'ERROR: insert_testcase_result: ' + str(e)
        print(error_str)
        raise


def insert_testcase_analysis(db_engine_qc, batch_id, testcase_val, compare_val, process_log_id, the_date, client_id, testcase_id,
                             package_id, analysis_id, analysis_type_id, deviation, threshold, result_status,
                             testcase_result_id):
    try:
        sql_query = """INSERT INTO TESTCASE_ANALYSIS(client_id, testcase_id, package_id,testcase_result_id, testcase_val, compare_val, batch_id,
                      process_log_id, create_dt , update_dt, analysis_id, analysis_type_id, deviation, threshold, result_status)
         VALUES( :client_id, :testcase_id, :package_id, :testcase_result_id, :testcase_val, :compare_val, :batch_id,
              :process_log_id, :create_dt, :update_dt, :analysis_id, :analysis_type_id, :deviation, :threshold, :result_status)
        """
        sql_query = text(sql_query)
        result_object = db_engine_qc.execute(sql_query, client_id=client_id, testcase_id=testcase_id, package_id=package_id,
                                            testcase_result_id=testcase_result_id, testcase_val=testcase_val,
                                            compare_val=compare_val, batch_id=batch_id, process_log_id=process_log_id,
                                            create_dt=the_date, update_dt=the_date, analysis_id=analysis_id,
                                            analysis_type_id=analysis_type_id, deviation=deviation, threshold=threshold,
                                            result_status=result_status)
        return_code = result_object.rowcount
        return return_code
    except Exception as e:
        error_str = 'ERROR: insert_testcase_analysis: ' + str(e)
        print(error_str)
        raise


def insert_report_result(db_engine_qc, client_report_id, batch_id, field_val, field_count, process_log_id, the_date,
                         client_id, report_id, package_id):
    try:
        sql_query = """
          INSERT INTO REPORT_RESULT(client_report_id, client_id, report_id, package_id, field_val, field_cnt, batch_id, process_log_id, create_dt , update_dt)
          VALUES( :client_report_id, :client_id, :report_id, :package_id, :field_val, :field_cnt, :batch_id, :process_log_id, :create_dt, :update_dt)
        """
        sql_query = text(sql_query)
        result_object = db_engine_qc.execute(sql_query, client_report_id=client_report_id, client_id=client_id,
                                             report_id=report_id, package_id=package_id, field_val=field_val,
                                             field_cnt=field_count, batch_id=batch_id, process_log_id=process_log_id,
                                             create_dt=the_date, update_dt=the_date)

        return_code = result_object.rowcount
        return return_code

    except Exception as e:
        error_str = 'ERROR: insert_report_result: ' + str(e)
        print(error_str)
        raise


def insert_report_analysis(db_engine_qc, analysis_id, batch_id, field_val, field_cnt_old, field_cnt_new, process_log_id,
                           update_date, deviation, threshold, result_status, report_result_id_new, report_result_id_old, analysis_type_id, client_id, package_id, report_id, the_date):
    try:
        sql_query = """INSERT INTO REPORT_ANALYSIS(analysis_id, analysis_type_id, client_id, package_id, report_id, report_result_id_old, report_result_id_new, field_val, field_cnt_old, field_cnt_new, threshold, deviation, result_status, batch_id, process_log_id, create_dt, update_dt)
                                          VALUES (:analysis_id, :analysis_type_id, :client_id, :package_id, :report_id, :report_result_id_old, :report_result_id_new, :field_val, :field_cnt_old, :field_cnt_new, :threshold, :deviation, :result_status, :batch_id, :process_log_id, :create_dt, :update_dt)
                """
        sql_query = text(sql_query)
        result_object = db_engine_qc.execute(sql_query, client_id=client_id, report_id=report_id,
                                             package_id=package_id, report_result_id_new=report_result_id_new,  report_result_id_old=report_result_id_old,
                                             field_val=field_val, field_cnt_old=field_cnt_old,  field_cnt_new=field_cnt_new, batch_id=batch_id,
                                             process_log_id=process_log_id, create_dt=the_date, update_dt=the_date,
                                             analysis_id=analysis_id, analysis_type_id=analysis_type_id,
                                             deviation=deviation, threshold=threshold, result_status=result_status)
        return_code = result_object.rowcount
        return return_code
    except Exception as e:
        error_str = 'ERROR: insert_report_analysis: ' + str(e)
        print(error_str)
        raise


# def insert_test(test_val, db_engine_qc):
#     try:
#         sql_query = """INSERT INTO tt_test(test_col)
#                           VALUES (:test_val)
#                 """
#         sql_query = text(sql_query)
#         result_object = db_engine_qc.execute(sql_query, test_val=test_val)
#         return_code = result_object.rowcount
#         return return_code
#     except Exception as e:
#         error_str = 'ERROR: insert_test: ' + str(e)
#         print error_str
#         raise
