#   $Id: qcLookupUtil.py 1378 2019-11-01 16:22:17Z PCLC0\ttran $
# qcLookupUtil.py
# Tam Tran

import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2

def get_test_cases(db_engine_qc, package_name, client_id):
    try:
        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)
        if package_name is None:
            print('package_name argument is required')
            exit(InvalidArgsCode)

        if package_name == '':
            sql_query = """
                SELECT   
                    ct.client_testcase_id,  
                    ct.testcase_id,   
                    ct.package_id, 
                    t.testcase_sql,    
                    t.compare_sql
                FROM  CLIENT_TESTCASE AS ct 
                JOIN  TESTCASE AS t 
                    ON ct.testcase_id = t.testcase_id 
                WHERE    t.active_flg = 1 
                AND ct.client_id = :client_id
                ORDER BY testcase_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id})
            return result_set
        else:
            sql_query = """
                            SELECT   
                                ct.client_testcase_id,  
                                --ct.client_id,  
                                ct.testcase_id,   
                                ct.package_id, 
                                --ct.db_name,    
                                t.testcase_sql,    
                                t.compare_sql
                            FROM  CLIENT_TESTCASE AS ct 
                            JOIN  TESTCASE AS t 
                                ON ct.testcase_id = t.testcase_id
                            JOIN PACKAGE AS p    
                            ON ct.package_id = p.package_id   
                            WHERE    t.active_flg = 1 
                            AND ct.client_id = :client_id
                            AND p.package_name = :package_name
                            ORDER BY testcase_name;
                        """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc,
                                     params={'client_id': client_id, 'package_name': package_name})
            return result_set
    except Exception as e:
        error_str = 'ERROR (get_test_cases): ' + str(e)
        print(error_str)
        raise


def get_testcase_analysis(db_engine_qc, package_name, client_id):
    try:

        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)
        if package_name is None:
            print('package_name argument is required')
            exit(InvalidArgsCode)

        if package_name == '':
            sql_query = """
                SELECT 
                    a.analysis_id,
                    a.analysis_type_id,
                    at.analysis_type,
                    a.client_testcase_id,
                    a.package_id,
                    t.testcase_id,
                    a.threshold 
                FROM     ANALYSIS AS a
                INNER JOIN ANALYSIS_TYPE AS at
                ON a.analysis_type_id = at.analysis_type_id
                INNER JOIN CLIENT_TESTCASE AS ct
                ON a.client_testcase_id = ct.client_testcase_id
                INNER JOIN TESTCASE AS t
                ON ct.testcase_id = t.testcase_id
                WHERE    
                    a.active_flg = 1 
                AND a.client_testcase_id IS NOT NULL
                AND ct.client_id = :client_id
                ORDER BY t.testcase_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id})
            return result_set
        else:
            sql_query = """
                SELECT 
                    a.analysis_id,
                    a.analysis_type_id,
                    at.analysis_type,
                    a.client_testcase_id,
                    a.package_id,
                    t.testcase_id,
                    a.threshold
                FROM     ANALYSIS AS a
                INNER JOIN ANALYSIS_TYPE AS at
                ON a.analysis_type_id = at.analysis_type_id
                INNER JOIN CLIENT_TESTCASE AS ct
                ON a.client_testcase_id = ct.client_testcase_id
                INNER JOIN TESTCASE AS t
                ON ct.testcase_id = t.testcase_id
                INNER JOIN PACKAGE AS p
                ON a.package_id = p.package_id
                WHERE    
                    a.active_flg = 1 
                AND a.client_testcase_id IS NOT NULL
                AND ct.client_id = :client_id
                AND p.package_name = :package_name
                ORDER BY t.testcase_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id, 'package_name': package_name})
            return result_set

    except Exception as e:
        error_str = 'ERROR (get_testcase_analysis): ' + str(e)
        print(error_str)
        raise


def get_report_analysis_analysis_type(db_engine_qc, package_name, client_id):
    try:

        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)
        if package_name is None:
            print('package_name argument is required')
            exit(InvalidArgsCode)

        if package_name == '':
            sql_query = """
                SELECT 
                    a.analysis_id,
                    a.analysis_type_id,
                    at.analysis_type,
                    a.client_report_id,
                    a.package_id,
                    r.report_id,
                    a.threshold as threshold
                FROM     ANALYSIS AS a
                INNER JOIN ANALYSIS_TYPE AS at
                ON a.analysis_type_id = at.analysis_type_id
                INNER JOIN CLIENT_REPORT AS cr
                ON a.client_report_id = cr.client_report_id
                INNER JOIN REPORT AS r
                ON cr.report_id = r.report_id
                
                WHERE    
                    a.active_flg = 1 
                AND a.client_report_id IS NOT NULL
                AND cr.client_id = :client_id
                ORDER BY r.report_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id})
            return result_set
        else:
            sql_query = """
                SELECT 
                    a.analysis_id,
                    a.analysis_type_id,
                    at.analysis_type,
                    a.client_report_id,
                    a.package_id,
                    r.report_id,
                    a.threshold as threshold
                FROM     ANALYSIS AS a
                INNER JOIN ANALYSIS_TYPE AS at
                ON a.analysis_type_id = at.analysis_type_id
                INNER JOIN CLIENT_report AS cr
                ON a.client_report_id = cr.client_report_id
                INNER JOIN report AS r
                ON cr.report_id = r.report_id
                INNER JOIN PACKAGE AS p
                ON a.package_id = p.package_id
                
                WHERE    
                    a.active_flg = 1 
                AND a.client_report_id IS NOT NULL
                AND cr.client_id = :client_id
                AND p.package_name = :package_name
                ORDER BY r.report_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id, 'package_name': package_name})
            return result_set

    except Exception as e:
        error_str = 'ERROR (get_report_analysis): ' + str(e)
        print(error_str)
        raise


def get_report_analysis_values(db_engine_qc, analysis_type, client_report_id, batch_id):
    try:

        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)

        if analysis_type == 'REPORT_NULL':
            sql_query = """
                SELECT 
                 NULL as report_result_id_old
                ,rr.report_result_id as report_result_id_new
                ,field_val as field_val
                ,NULL as field_cnt_old
                ,field_cnt as field_cnt_new
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                AND batch_id = :batch_id

            """

        elif analysis_type == 'REPORT_INCREASE' or analysis_type == 'REPORT_DECREASE':
            sql_query = """
                SELECT
                b.report_result_id AS report_result_id_old
                , a.report_result_id AS report_result_id_new
                , a.field_val
                , b.field_cnt AS field_cnt_old
                , a.field_cnt AS field_cnt_new
            FROM (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND batch_id = :batch_id
                ) AS a
            INNER JOIN (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND rr.batch_id = (
                        SELECT max(batch_id)
                        FROM dbo.REPORT_RESULT
                        WHERE batch_id < :batch_id
                            AND client_report_id = :client_report_id
                        )
                ) AS b
                ON COALESCE(a.field_val, '') = COALESCE(b.field_val, '')

            """

        elif analysis_type == 'REPORT_NEW':
            sql_query = """
                SELECT
                  b.report_result_id AS report_result_id_old
                , a.report_result_id AS report_result_id_new
                , a.field_val
                , b.field_cnt AS field_cnt_old
                , a.field_cnt AS field_cnt_new
            FROM (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND batch_id = :batch_id
                ) AS a
            LEFT JOIN (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND rr.batch_id = (
                        SELECT max(batch_id)
                        FROM dbo.REPORT_RESULT
                        WHERE batch_id < :batch_id
                            AND client_report_id = :client_report_id
                        )
                ) AS b
                ON COALESCE(a.field_val, '') = COALESCE(b.field_val, '')
            """

        elif analysis_type == 'REPORT_OLD':
            sql_query = """
                SELECT
                  b.report_result_id AS report_result_id_old
                , a.report_result_id AS report_result_id_new
                , b.field_val 
                , b.field_cnt AS field_cnt_old
                , a.field_cnt AS field_cnt_new
            FROM (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND batch_id = :batch_id
                ) AS a
            RIGHT JOIN (
                SELECT *
                FROM REPORT_RESULT rr
                WHERE client_report_id = :client_report_id
                    AND rr.batch_id = (
                        SELECT max(batch_id)
                        FROM dbo.REPORT_RESULT
                        WHERE batch_id < :batch_id
                            AND client_report_id = :client_report_id
                        )
                ) AS b
                ON COALESCE(a.field_val, '') = COALESCE(b.field_val, '')
            """

        else:
            error_str = 'ERROR (get_report_analysis_values): analysis_type must have valid values: REPORT_NULL, REPORT_INCREASE, REPORT_DECREASE, REPORT_OLD, REPORT_NEW'
            print(error_str)
            exit(errorCode)

        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_report_id': client_report_id, 'batch_id': batch_id})
        return result_set

    except Exception as e:
        error_str = 'ERROR (get_report_analysis_values): ' + str(e)
        print(error_str)
        raise


def get_report(db_engine_qc, package_name, client_id):
    try:

        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)
        if package_name is None:
            print('package_name argument is required')
            exit(InvalidArgsCode)

        if package_name == '':
            sql_query = """
                SELECT 
                     cr.client_report_id,
                     cr.client_id,
                     cr.report_id,
                     cr.package_id,
                     cr.db_name,
                     r.report_sql
                FROM  CLIENT_REPORT AS cr
                INNER JOIN  REPORT AS r
                ON cr.report_id = r.report_id  
                WHERE    r.active_flg = 1
                AND cr.client_id = :client_id
                ORDER BY report_name;  
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id})
            return result_set
        else:
            sql_query = """
                SELECT 
                     cr.client_report_id,
                     cr.client_id,
                     cr.report_id,
                     cr.package_id,
                     cr.db_name,
                     r.report_sql
                FROM  CLIENT_REPORT AS cr
                INNER JOIN  REPORT AS r
                ON cr.report_id = r.report_id
                INNER JOIN PACKAGE p ON cr.package_id = p.package_id  
                WHERE    r.active_flg = 1
                AND cr.client_id = :client_id
                AND p.package_name = :package_name
                ORDER BY report_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id, 'package_name': package_name})
            return result_set

    except Exception as e:
        error_str = 'ERROR (get_report): ' + str(e)
        print(error_str)
        raise


def testcase_result_exists(db_engine_qc, client_testcase_id, batch_id):
    try:
        sql_query = """
            SELECT count(*) as record_count 
            FROM TESTCASE_RESULT
            WHERE batch_id =:batch_id 
            AND client_testcase_id = :client_testcase_id
        """
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc,
                                 params={'batch_id': batch_id, 'client_testcase_id': client_testcase_id})
        result_set_count = result_set.record_count.values[0]
        if result_set_count == 0:
            return False
        else:
            return True
    except Exception as e:
        error_str = 'ERROR (testcase_result_exists): ' + str(e)
        print(error_str)
        raise


def testcase_analysis_exists(db_engine_qc, analysis_id, testcase_result_id):
    try:
        sql_query = """
            SELECT count(*) as record_count 
            FROM TESTCASE_ANALYSIS
            WHERE analysis_id =:analysis_id 
            AND testcase_result_id = :testcase_result_id
        """
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc,
                                params={'analysis_id': analysis_id, 'testcase_result_id': testcase_result_id})
        result_set_count = result_set.record_count.values[0]
        if result_set_count == 0:
            return False
        else:
            return True
    except Exception as e:
        error_str = 'ERROR (testcase_analysis_exists): ' + str(e)
        print(error_str)
        raise


def report_result_exists(db_engine_qc, client_report_id, field_val, batch_id):
    try:
        field_val = str(field_val)
        sql_query = """
            SELECT count(*) as record_count 
            FROM REPORT_RESULT
            WHERE batch_id =:batch_id 
            AND client_report_id = :client_report_id
            AND field_val = :field_val
        """
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc,
                                 params={'batch_id': batch_id, 'client_report_id': client_report_id, 'field_val': field_val})
        result_set_count = result_set.record_count.values[0]
        if result_set_count == 0:
            return False
        else:
            return True
    except Exception as e:
        error_str = 'ERROR (report_result_exists): ' + str(e)
        print(error_str)
        raise


def report_analysis_exists(db_engine_qc, analysis_type, analysis_id, field_val, batch_id, report_result_id_new):
    try:
        if analysis_type == 'REPORT_NULL':
            sql_query = """
                SELECT count(*) as record_count 
                FROM REPORT_ANALYSIS
                WHERE batch_id =:batch_id 
                AND report_result_id_new = :report_result_id_new
                AND analysis_id = :analysis_id
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc,
                                     params={'batch_id': batch_id, 'report_result_id_new': report_result_id_new, 'analysis_id': analysis_id})
            result_set_count = result_set.record_count.values[0]
        # all other analysis_type
        else:
            field_val = str(field_val)
            sql_query = """
                        SELECT count(*) as record_count 
                        FROM REPORT_ANALYSIS
                        WHERE batch_id =:batch_id 
                        AND field_val = :field_val
                        AND analysis_id = :analysis_id
                    """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc,
                                     params={'batch_id': batch_id, 'field_val': field_val, 'analysis_id': analysis_id})
            result_set_count = result_set.record_count.values[0]

        if result_set_count == 0:
            return False
        else:
            return True
    except Exception as e:
        error_str = 'ERROR (report_analysis_exists): ' + str(e)
        print(error_str)
        raise

def get_error_severiy(db_engine_qc, package_name, batch_id, client_id):
    try:
        if db_engine_qc is None:
            print('db_engine_qc argument is required')
            exit(InvalidArgsCode)
        if package_name is None:
            print('package_name argument is required')
            exit(InvalidArgsCode)

        if package_name == '':
            sql_query = """
                SELECT  COUNT(*) as error_count
				FROM TESTCASE_ANALYSIS ta
				JOIN TESTCASE_RESULT tr
				  ON ta.testcase_result_id = tr.testcase_result_id
				JOIN CLIENT_TESTCASE ct
				  ON tr.client_testcase_id = ct.client_testcase_id
				WHERE ta.client_id = :client_id
				  AND ta.batch_id = :batch_id
				  AND ta.result_status = 'FAIL'
				  AND ct.priority = 100;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc, params={'client_id': client_id, 'batch_id': batch_id})
            error_count = result_set.error_count[0]
            error_severity = 99 if error_count > 0 else 0

        else:
            sql_query = """
                 SELECT  COUNT(*) as error_count
				FROM TESTCASE_ANALYSIS ta
				JOIN TESTCASE_RESULT tr
				  ON ta.testcase_result_id = tr.testcase_result_id
				JOIN CLIENT_TESTCASE ct
				  ON tr.client_testcase_id = ct.client_testcase_id
				JOIN PACKAGE p
				  ON ta.package_id = p.package_id
				WHERE ta.client_id = :client_id
				  AND ta.batch_id = :batch_id
				  AND ta.result_status = 'FAIL'
				  AND ct.priority = 100
                AND p.package_name = :package_name;
            """
            sql_query = text(sql_query)
            result_set = pd.read_sql(sql_query, db_engine_qc,
                                     params={'client_id': client_id, 'package_name': package_name,
                                             'batch_id': batch_id})
            error_count = result_set.error_count[0]
            error_severity = 15 if error_count > 0 else 0

        return error_severity
    except Exception as e:
        error_str = 'ERROR (get_error_severiy): ' + str(e)
        print(error_str)
        raise


def get_testcase_result_values(db_engine_qc, client_testcase_id, batch_id):
    try:
        sql_query = """
            SELECT testcase_val, compare_val, testcase_result_id
            FROM TESTCASE_RESULT
            WHERE batch_id =:batch_id 
            AND client_testcase_id = :client_testcase_id
        """
        sql_query = text(sql_query)
        result_set = pd.read_sql(sql_query, db_engine_qc, params={'batch_id': batch_id, 'client_testcase_id': client_testcase_id})
        return result_set

    except Exception as e:
        error_str = 'ERROR (get_testcase_result_values): ' + str(e)
        print(error_str)
        raise


def get_testcase_value(sql, col_name, db_engine):
    try:
        if sql is None:
            print('sql argument is required')
            exit(InvalidArgsCode)

        sql_query = text(sql)
        result_set = pd.read_sql(sql_query, db_engine)
        #result_set = bq.get_dataframe(sqlQuery=sql, dialect='standard')

        # validate result set/sql structure:
        if result_set.empty:
            print("WARNING (get_testcase_value) - " + sql + ": NO RECORD RETURNED")
            return None

        if col_name not in list(result_set.keys()):
            print("""ERROR: testcase_sql/compare_sql query must return a single value and have an alias of testcase_val/compare_val""")
            print("""tescase_sql example: SELECT COUNT(*) as testcase_val from (select customer_id, count(*) from CUSTOMER GROUP BY customer_id having count(*)> 1) a""")
            print("""compare_sql example: select 0 as compare_val""")
            exit(InvalidArgsCode)

        result_set_count = len(result_set.index)
        if result_set_count > 1:
            print("WARNING (get_testcase_value) - " + sql + ": MORE THAN ONE RECORD RETURNED (" + str(
                result_set_count) + ")\"")
            result_set = result_set.head(1)

        return str(result_set[col_name].values[0])

    except Exception as e:
        error_str = 'ERROR (get_testcase_value): ' + str(e)
        print(error_str)
        raise


