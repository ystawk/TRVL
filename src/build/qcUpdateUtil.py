#   $Id: qcUpdateUtil.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
# qcUpdateUtil.py
# Tam Tran

from sqlalchemy import text
import datetime
import pandas as pd

successCode = 0
errorCode = 1
InvalidArgsCode = 2


def update_testcase_result(db_engine_qc, client_testcase_id, batch_id, testcase_val, compare_val, process_log_id,
                           update_date):
    try:
        sql_query = 'UPDATE TESTCASE_RESULT '
        sql_query += 'SET testcase_val = :testcase_val ,'
        sql_query += ' compare_val = :compare_val ,'
        sql_query += ' process_log_id = :process_log_id ,'
        sql_query += ' update_dt = :update_dt'
        sql_query += ' WHERE client_testcase_id = :client_testcase_id'
        sql_query += ' AND batch_id = :batch_id;'
        sql_query = text(sql_query)

        result_object = db_engine_qc.execute(sql_query, testcase_val=testcase_val, compare_val=compare_val,
                                             process_log_id=process_log_id, update_dt=update_date, batch_id=batch_id,
                                             client_testcase_id=client_testcase_id)
        return_code = result_object.rowcount
        return return_code

    except Exception as e:
        error_str = 'ERROR: update_testcase_result - ' + str(e)
        return error_str


def update_testcase_result_elapse_time(db_engine_qc, client_testcase_id, batch_id, start_time_fmt):
    try:
        end_time = datetime.datetime.now()
        end_time_fmt = end_time.strftime('%Y/%m/%d %H:%M:%S')

        sql_query = """
            UPDATE TESTCASE_RESULT
            SET elapsed_time = CAST(EXTRACT(EPOCH from CAST(:end_time as timestamp) - CAST(:start_time as timestamp)) as int)
            WHERE batch_id =:batch_id 
            AND client_testcase_id = :client_testcase_id
        """
        sql_query = text(sql_query)
        db_engine_qc.execute(sql_query, start_time=start_time_fmt, end_time=end_time_fmt, batch_id=batch_id,
                             client_testcase_id=client_testcase_id)

        sql_query = """ SELECT CAST(EXTRACT(EPOCH from CAST(:end_time as timestamp) - CAST(:start_time as timestamp)) as int) as elapse_time"""
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc,
                                 params={'start_time': start_time_fmt, 'end_time': end_time_fmt})
        return result_set

    except Exception as e:
        error_str = 'ERROR: update_testcase_result_elapse_time - ' + str(e)
        return error_str


def update_testcase_analysis(db_engine_qc, analysis_id, batch_id, testcase_val, compare_val, process_log_id,
                             update_date, deviation, threshold, result_status, testcase_result_id):
    try:
        sql_query = 'UPDATE TESTCASE_ANALYSIS '
        sql_query += 'SET testcase_val = :testcase_val ,'
        sql_query += ' compare_val = :compare_val ,'
        sql_query += ' deviation = :deviation ,'
        sql_query += ' threshold = :threshold ,'
        sql_query += ' result_status = :result_status ,'
        sql_query += ' process_log_id = :process_log_id ,'
        sql_query += ' update_dt = :update_dt'
        sql_query += ' WHERE analysis_id = :analysis_id'
        sql_query += ' AND batch_id = :batch_id'
        sql_query += ' AND testcase_result_id = :testcase_result_id;'
        sql_query = text(sql_query)

        result_object = db_engine_qc.execute(sql_query, testcase_val=testcase_val, compare_val=compare_val,
                                             process_log_id=process_log_id, update_dt=update_date, batch_id=batch_id,
                                             analysis_id=analysis_id, deviation=deviation, threshold=threshold,
                                             result_status=result_status, testcase_result_id=testcase_result_id)
        return_code = result_object.rowcount
        return return_code

    except Exception as e:
        error_str = 'ERROR: update_testcase_analysis: ' + str(e)
        print(error_str)
        raise


def update_report_analysis(db_engine_qc, analysis_id, batch_id, field_val, field_cnt_old, field_cnt_new, process_log_id,
                           update_date, deviation, threshold, result_status, report_result_id_new, analysis_type):
    try:
        if analysis_type == 'REPORT_NULL':
            sql_query = 'UPDATE REPORT_ANALYSIS '
            sql_query += 'SET field_val = :field_val ,'
            sql_query += ' field_cnt_old = :field_cnt_old ,'
            sql_query += ' field_cnt_new = :field_cnt_new ,'
            sql_query += ' threshold = :threshold ,'
            sql_query += ' deviation = :deviation ,'
            sql_query += ' result_status = :result_status ,'
            sql_query += ' process_log_id = :process_log_id ,'
            sql_query += ' update_dt = :update_dt'
            sql_query += ' WHERE analysis_id = :analysis_id'
            sql_query += ' AND batch_id = :batch_id'
            sql_query += ' AND report_result_id_new = :report_result_id_new;'
            sql_query = text(sql_query)

            result_object = db_engine_qc.execute(sql_query, field_val=field_val, field_cnt_old=field_cnt_old,
                                                 field_cnt_new=field_cnt_new, process_log_id=process_log_id,
                                                 update_dt=update_date, batch_id=batch_id, analysis_id=analysis_id,
                                                 deviation=deviation, threshold=threshold, result_status=result_status,
                                                 report_result_id_new=report_result_id_new)
            return_code = result_object.rowcount
            return return_code

        # all other analysis_type
        else:
            sql_query = 'UPDATE REPORT_ANALYSIS '
            sql_query += 'SET field_val = :field_val ,'
            sql_query += ' field_cnt_old = :field_cnt_old ,'
            sql_query += ' field_cnt_new = :field_cnt_new ,'
            sql_query += ' threshold = :threshold ,'
            sql_query += ' deviation = :deviation ,'
            sql_query += ' result_status = :result_status ,'
            sql_query += ' process_log_id = :process_log_id ,'
            sql_query += ' update_dt = :update_dt'
            sql_query += ' WHERE analysis_id = :analysis_id'
            sql_query += ' AND batch_id = :batch_id'
            sql_query += ' AND field_val = :field_val;'
            sql_query = text(sql_query)

            result_object = db_engine_qc.execute(sql_query, field_val=field_val, field_cnt_old=field_cnt_old,
                                                 field_cnt_new=field_cnt_new, process_log_id=process_log_id,
                                                 update_dt=update_date, batch_id=batch_id, analysis_id=analysis_id,
                                                 deviation=deviation, threshold=threshold, result_status=result_status)
            return_code = result_object.rowcount
            return return_code

    except Exception as e:
        error_str = 'ERROR: update_report_analysis: ' + str(e)
        print(error_str)
        raise


def update_report_result(db_engine_qc, client_report_id, batch_id, field_val, field_count, process_log_id, update_date):
    try:
        field_val = str(field_val)
        sql_query = 'UPDATE REPORT_RESULT '
        sql_query += 'SET field_cnt = :field_count ,'
        sql_query += ' process_log_id = :process_log_id ,'
        sql_query += ' update_dt = :update_dt'
        sql_query += ' WHERE client_report_id = :client_report_id'
        sql_query += ' AND field_val = :field_val'
        sql_query += ' AND batch_id = :batch_id;'
        sql_query = text(sql_query)

        result_object = db_engine_qc.execute(sql_query, field_val=field_val, field_count=field_count,
                                             process_log_id=process_log_id, update_dt=update_date, batch_id=batch_id,
                                             client_report_id=client_report_id)
        return_code = int(result_object.rowcount)
        return return_code

    except Exception as e:
        error_str = 'ERROR: update_report_result - ' + str(e)
        return error_str


def update_report_result_elapse_time(db_engine_qc, client_report_id, batch_id, start_time_fmt):
    try:
        end_time = datetime.datetime.now()
        end_time_fmt = end_time.strftime('%Y/%m/%d %H:%M:%S')

        sql_query = """
            UPDATE REPORT_RESULT
            SET elapsed_time = CAST(EXTRACT(EPOCH from CAST(:end_time as timestamp) - CAST(:start_time as timestamp)) as int)
            WHERE batch_id =:batch_id 
            AND client_report_id = :client_report_id
        """
        sql_query = text(sql_query)
        db_engine_qc.execute(sql_query, start_time=start_time_fmt, end_time=end_time_fmt, batch_id=batch_id,
                             client_report_id=client_report_id)

        sql_query = """ SELECT CAST(EXTRACT(EPOCH from CAST(:end_time as timestamp) - CAST(:start_time as timestamp)) as int) as elapse_time"""
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc, params={'start_time': start_time_fmt, 'end_time': end_time_fmt})
        return result_set

    except Exception as e:
        error_str = 'ERROR: update_report_result_elapse_time - ' + str(e)
        return error_str
